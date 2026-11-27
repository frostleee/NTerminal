"""Reproducible L2 softmax classifiers + corpus-trained LSA embedding. Seed 42."""
import json, re, hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).parent
OUT=ROOT/'Sources/NeuralCore/Resources/Models'
KINDS=['command','error','intent','risk']
def tokens(s): return re.findall(r'[\w-]+',s.lower(),flags=re.UNICODE)[:4096]
def read(kind,split): return json.loads((HERE/'datasets'/f'{kind}.{split}.json').read_text())
def vector(s,vocab,idf):
    x=np.zeros(len(vocab),dtype=np.float32)
    for t in tokens(s):
        if t in vocab: x[vocab[t]]+=1
    x=np.minimum(x,1)*idf
    n=np.linalg.norm(x)
    return x/max(n,1e-12)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    train=[r for k in KINDS for r in read(k,'train')]
    kb=json.loads((ROOT/'Sources/NeuralCore/Resources/knowledge.json').read_text())
    corpus=[r['text'] for r in train]+[e['title']+' '+e['explanation']+' '+' '.join(e['patterns']) for e in kb]
    words=sorted({t for s in corpus for t in tokens(s)})
    vocab={t:i for i,t in enumerate(words)}
    df=np.zeros(len(words),dtype=np.float32)
    for s in corpus:
        for t in set(tokens(s)): df[vocab[t]]+=1
    idf=(np.log((1+len(corpus))/(1+df))+1).astype(np.float32)
    metadata={'vocabulary':words,'idf':idf.tolist(),'embeddingDimension':64,'models':{},'corpus':'authored synthetic fixtures; not production validation','seed':42}
    arrays={}; reports={}
    metadata['training']={'epochs':2400,'learningRate':2.0,'l2':0.0001,'classBalanced':True,'thresholdTargetAcceptedAccuracy':0.9}
    metadata['trainingFingerprint']=hashlib.sha256(json.dumps(train+kb,sort_keys=True).encode()).hexdigest()
    for kind in KINDS:
        rows=read(kind,'train'); labels=sorted({r['label'] for r in rows})
        X=np.stack([vector(r['text'],vocab,idf) for r in rows]); y=np.array([labels.index(r['label']) for r in rows])
        W=np.zeros((len(labels),len(words)),dtype=np.float32); b=np.zeros(len(labels),dtype=np.float32)
        counts=np.bincount(y,minlength=len(labels))
        sample_weight=(len(y)/(len(labels)*counts[y])).astype(np.float32)
        for epoch in range(2400):
            z=X@W.T+b; z-=z.max(1,keepdims=True)
            p=np.exp(z); p/=p.sum(1,keepdims=True); p[np.arange(len(y)),y]-=1
            p*=sample_weight[:,None]
            W-=np.float32(2.0)*(p.T@X/len(y)+0.0001*W)
            b-=np.float32(2.0)*p.mean(0)
        # Select abstention threshold on validation only; never tune on test.
        def metrics(split,threshold):
            rows=read(kind,split); x=np.stack([vector(r['text'],vocab,idf) for r in rows]); z=x@W.T+b; z-=z.max(1,keepdims=True); p=np.exp(z); p/=p.sum(1,keepdims=True)
            pred=p.argmax(1); conf=p.max(1); gold=np.array([labels.index(r['label']) for r in rows]); accepted=(conf>=threshold)&(pred!=labels.index('unknown'))
            return dict(count=len(rows),accuracy=float((pred==gold).mean()),coverage=float(accepted.mean()),acceptedAccuracy=float((pred[accepted]==gold[accepted]).mean()) if accepted.any() else None, predictions=[dict(text=r['text'],gold=r['label'],predicted=labels[int(i)] if c>=threshold else 'unknown',confidence=float(c)) for r,i,c in zip(rows,pred,conf)])
        candidates=[0.25,0.35,0.45,0.55,0.65,0.75,0.85]
        # Favor coverage among thresholds with >= 90% accepted validation accuracy.
        viable=[t for t in candidates if (metrics('validation',t)['acceptedAccuracy'] or 0)>=0.9]
        threshold=min(viable) if viable else 0.85
        metadata['models'][kind]={'labels':labels,'threshold':threshold,'dimension':len(words)}
        arrays[kind+'_W']=W; arrays[kind+'_b']=b
        reports[kind]={'validation':metrics('validation',threshold),'threshold':threshold,'trainingCount':len(rows)}
    # LSA on grouped training concepts joins bilingual synonyms without test sentences.
    groups=[]
    for kind in KINDS:
        rows=read(kind,'train')
        for label in sorted({r['label'] for r in rows}):
            groups.append(' '.join(r['text'] for r in rows if r['label']==label))
    groups += [e['title']+' '+e['explanation']+' '+' '.join(e['patterns'])+' '+' '.join(e['diagnostics']) for e in kb]
    X=np.stack([vector(s,vocab,idf) for s in groups])
    _,_,V=np.linalg.svd(X,full_matrices=False)
    projection=V[:64].astype(np.float32)
    # Stable sign convention across BLAS implementations.
    for row in projection:
        if row[np.abs(row).argmax()]<0: row*=-1
    arrays['embedding_W']=projection
    metadata['modelVersion']=hashlib.sha256(json.dumps(metadata,sort_keys=True).encode()+b''.join(arrays[k].tobytes() for k in sorted(arrays))).hexdigest()[:16]
    (OUT/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False))
    np.savez(HERE/'weights.npz',**arrays)
    (HERE/'evaluation.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
    print(json.dumps({k:{s:{m:v for m,v in reports[k][s].items() if m!='predictions'} for s in ['validation']} for k in KINDS},indent=2))
if __name__=='__main__': main()
