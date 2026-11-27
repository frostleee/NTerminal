"""Evaluate frozen weights on held-out splits; optionally compare a frozen baseline."""
import argparse, io, json, subprocess
from pathlib import Path
import numpy as np
from train_classifier import vector, read, KINDS, HERE, OUT, ROOT
COARSE={'type-mismatch':'compilation','undefined-symbol':'compilation','unused-code':'compilation',
        'runtime-panic':'compilation','data-race':'compilation','test-failure':'compilation',
        'constraint-violation':'database','transaction':'database','shell-portability':'syntax'}

def predictions(rows, metadata, weights, kind):
    info=metadata['models'][kind]
    vocab={t:i for i,t in enumerate(metadata['vocabulary'])}; idf=np.array(metadata['idf'],dtype=np.float32)
    X=np.stack([vector(r['text'],vocab,idf) for r in rows])
    z=X@weights[kind+'_W'].T+weights[kind+'_b']; z-=z.max(1,keepdims=True)
    p=np.exp(z); p/=p.sum(1,keepdims=True)
    return [dict(text=r['text'],group=r['group'],technology=r.get('technology','legacy'),gold=r['label'],
                 argmax=info['labels'][int(i)],predicted=info['labels'][int(i)] if c>=info['threshold'] else 'unknown',confidence=float(c))
            for r,i,c in zip(rows,p.argmax(1),p.max(1))]

def metrics(rows):
    if not rows: return {'count':0}
    accepted=[r for r in rows if r['predicted']!='unknown']
    labels=sorted({r['gold'] for r in rows})
    per_class={}
    for label in labels:
        tp=sum(r['gold']==label and r['predicted']==label for r in rows)
        fp=sum(r['gold']!=label and r['predicted']==label for r in rows)
        fn=sum(r['gold']==label and r['predicted']!=label for r in rows)
        per_class[label]={'support':sum(r['gold']==label for r in rows),'f1':2*tp/max(1,2*tp+fp+fn)}
    confusion={}
    for r in rows:
        if r['gold']!=r['predicted']:
            key=r['gold']+' -> '+r['predicted']; confusion[key]=confusion.get(key,0)+1
    unknown=[r for r in rows if r['gold']=='unknown']
    return dict(count=len(rows),accuracy=sum(r['gold']==r['argmax'] for r in rows)/len(rows),
                coverage=len(accepted)/len(rows),acceptedAccuracy=sum(r['gold']==r['predicted'] for r in accepted)/len(accepted) if accepted else None,
                macroF1=sum(x['f1'] for x in per_class.values())/len(per_class),
                coarseAccuracy=sum(COARSE.get(r['gold'],r['gold'])==COARSE.get(r['argmax'],r['argmax']) for r in rows)/len(rows),
                unknownRejection=sum(r['predicted']=='unknown' for r in unknown)/len(unknown) if unknown else None,
                perClass=per_class,confusion=confusion)

def evaluate(metadata,weights,training_counts=None):
    reports={}
    for kind in KINDS:
        reports[kind]={'threshold':metadata['models'][kind]['threshold'],'trainingCount':training_counts[kind] if training_counts else len(read(kind,'train'))}
        for split in ['validation','test']:
            rows=predictions(read(kind,split),metadata,weights,kind)
            reports[kind][split]={**metrics(rows),'byTechnology':{t:metrics([r for r in rows if r['technology']==t]) for t in sorted({r['technology'] for r in rows})},'predictions':rows}
    return reports

def main():
    parser=argparse.ArgumentParser(); source=parser.add_mutually_exclusive_group(); source.add_argument('--baseline',type=Path); source.add_argument('--baseline-ref'); args=parser.parse_args()
    metadata=json.loads((OUT/'metadata.json').read_text()); weights=np.load(HERE/'weights.npz')
    current=evaluate(metadata,weights)
    (HERE/'evaluation.json').write_text(json.dumps(current,ensure_ascii=False,indent=2)+'\n')
    summary={k:{s:{m:r[k][s][m] for m in ['count','accuracy','coverage','acceptedAccuracy','macroF1']} for s in ['validation','test']} for k in KINDS for r in [current]}
    if args.baseline or args.baseline_ref:
        if args.baseline_ref:
            commit=subprocess.check_output(['git','rev-parse','--verify',args.baseline_ref+'^{commit}'],cwd=ROOT,text=True).strip()
            def blob(path): return subprocess.check_output(['git','show',commit+':'+path],cwd=ROOT)
            old_metadata=json.loads(blob('Sources/NeuralCore/Resources/Models/metadata.json'))
            old_weights=np.load(io.BytesIO(blob('Tools/ModelTraining/weights.npz')))
            counts={k:len(json.loads(blob(f'Tools/ModelTraining/datasets/{k}.train.json'))) for k in KINDS}
        else:
            old_metadata=json.loads((args.baseline/'metadata.json').read_text())
            old_weights=np.load(args.baseline/'weights.npz')
            counts={k:len(json.loads((args.baseline/'datasets'/f'{k}.train.json').read_text())) for k in KINDS}
        old=evaluate(old_metadata,old_weights,counts)
        comparison={'description':'Same frozen expanded test set, authored synthetic diagnostics. New labels cannot be produced by the baseline; coarse accuracy maps new labels to their old parent categories. Not production validation.',
                    'baselineVersion':old_metadata['modelVersion'],'modelVersion':metadata['modelVersion'],
                    'baseline':old,'current':current}
        (HERE/'language-evaluation.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
