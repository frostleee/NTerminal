"""Audited serial seven-specialist experiment; checkpoint selection never uses test."""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
from audit import audit
from evaluate import DOMAINS
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).parent
STATUS=HERE/'RUN_STATUS.json'

def write_status(value):
    tmp=STATUS.with_suffix('.tmp');tmp.write_text(json.dumps(value,indent=2)+'\n');os.replace(tmp,STATUS)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--domains',nargs='+',choices=DOMAINS,default=DOMAINS);parser.add_argument('--iters',type=int,default=160);parser.add_argument('--resume',action='store_true');parser.add_argument('--train-only',action='store_true');parser.add_argument('--evaluate-only',action='store_true');args=parser.parse_args()
    assert not (args.train_only and args.evaluate_only)
    reports=HERE/'reports';reports.mkdir(exist_ok=True)
    state={'status':'running','model_lock':'Tools/LLMTraining/model-lock-1.5b.json','target':0.99,'domains':{d:{'status':'queued'} for d in args.domains},'note':'Experimental local LLM. A 99% point score alone is not proof; all outputs require evaluation.'}
    for domain in args.domains:state['domains'][domain]['data']=audit(domain)
    write_status(state)
    for domain in args.domains:
        job=ROOT/'.llm-artifacts'/domain/'qlora-1.5b-taxonomy'
        try:
            state['domains'][domain]['status']='training';write_status(state)
            print('TRAIN',domain,flush=True)
            manifest_path=job/'manifest.json'
            reusable=False
            if manifest_path.exists():
                previous=json.loads(manifest_path.read_text())
                current=state['domains'][domain]['data']
                reusable=previous['status']=='completed' and previous['model_lock']['revision']==json.loads((HERE/'model-lock-1.5b.json').read_text())['revision'] and previous['config']['iters']==args.iters and all(previous['dataset']['sha256'][name]==current['sha256'][name] for name in ['train.jsonl','valid.jsonl'])
            if args.evaluate_only: assert reusable, 'No reusable trained adapter for '+domain
            if (args.resume or args.evaluate_only) and reusable:
                print('REUSE frozen train/valid',domain,flush=True)
            else:
                subprocess.run([sys.executable,str(HERE/'train.py'),domain,'--iters',str(args.iters),'--learning-rate','0.00002','--name','qlora-1.5b-taxonomy','--model-lock',str(HERE/'model-lock-1.5b.json')],cwd=ROOT,check=True)
            clean=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',(job/'training.log').read_text())
            values=[(float(loss),int(step)) for step,loss in re.findall(r'^\s*(\d+)\s+val\s+([0-9.]+)',clean,re.M) if int(step)>=40]
            assert values, 'No validation checkpoint measurements'
            loss,step=min(values)
            selected=ROOT/'.llm-artifacts'/domain/'selected-1.5b';selected.mkdir(exist_ok=True)
            shutil.copy2(job/'adapter_config.json',selected/'adapter_config.json')
            shutil.copy2(job/f'{step:07}_adapters.safetensors',selected/'adapters.safetensors')
            selection={'step':step,'validation_loss':loss,'criterion':'Lowest logged validation NLL, fixed4validation batches; no test selection.',
                       'adapter':str(selected.relative_to(ROOT)),'sha256':hashlib.sha256((selected/'adapters.safetensors').read_bytes()).hexdigest()}
            state['domains'][domain].update(status='trained',selection=selection);write_status(state)
        except Exception as error:
            state['domains'][domain].update(status='failed',error=str(error));write_status(state);raise
    if args.train_only:
        state['status']='trained';write_status(state);print('ALL TRAINED; test generation deferred',flush=True);return
    # All training/checkpoint decisions are frozen before any test generation.
    for domain in args.domains:
        selected=ROOT/'.llm-artifacts'/domain/'selected-1.5b'
        state['domains'][domain]['status']='evaluating';write_status(state)
        for split in ['valid','test']:
            for mode in ['baseline','adapted']:
                output=reports/f'{domain}.1.5b.{mode}.{split}.json'
                command=[sys.executable,str(HERE/'evaluate.py'),domain,'--model',str(ROOT/'.llm-artifacts/base-coder1.5b'),'--model-lock',str(HERE/'model-lock-1.5b.json'),'--split',split,'--output',str(output)]
                if mode=='adapted':command+=['--adapter',str(selected)]
                log=ROOT/'.llm-artifacts'/domain/f'{mode}.{split}.log'
                print('EVALUATE',domain,split,mode,flush=True)
                with log.open('w') as handle:subprocess.run(command,cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT,check=True,env={**os.environ,'HF_HUB_OFFLINE':'1','TOKENIZERS_PARALLELISM':'false'})
                result=json.loads(output.read_text())
                state['domains'][domain][mode+'_'+split]=result['summary'];write_status(state)
        assert state['domains'][domain]['data']==audit(domain),'Frozen dataset changed during experiment'
        state['domains'][domain]['status']='completed';write_status(state)
    state['status']='completed';write_status(state)
    print('ALL COMPLETED',flush=True)
if __name__=='__main__':main()
