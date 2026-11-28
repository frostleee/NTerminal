"""Serialize local QLoRA jobs; never launches other specialists or executes advice."""
import argparse,fcntl,json,os,subprocess,sys,time
from pathlib import Path
from audit import audit,DOMAINS
from evaluate import load_rows,taxonomy_prompt
ROOT=Path(__file__).resolve().parents[2]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('domain',choices=DOMAINS);parser.add_argument('--iters',type=int,default=160);parser.add_argument('--learning-rate',type=float,default=0.0001);parser.add_argument('--name',default='pilot');parser.add_argument('--model-lock',type=Path,default=ROOT/'Tools/LLMTraining/model-lock.json');args=parser.parse_args()
    integrity=audit(args.domain)
    model_lock=json.loads(args.model_lock.read_text())
    directory=ROOT/'.llm-artifacts'/args.domain/args.name; directory.mkdir(parents=True,exist_ok=True)
    source=ROOT/'Tools/LLMTraining/specialists'/args.domain
    prepared=directory/'data';prepared.mkdir(exist_ok=True)
    vocabulary=taxonomy_prompt(load_rows(source/'train.jsonl'))
    for split in ['train','valid']:
        rows=load_rows(source/(split+'.jsonl'))
        for row in rows: row['messages'][0]['content']+=vocabulary
        (prepared/(split+'.jsonl')).write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows))
    lock=ROOT/'.llm-artifacts/gpu-training.lock'
    with lock.open('w') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        config={'model':str(ROOT/model_lock['local_directory']),'train':True,'data':str(prepared),'adapter_path':str(directory),
                'fine_tune_type':'lora','num_layers':8,'batch_size':1,'iters':args.iters,'learning_rate':args.learning_rate,
                'val_batches':4,'steps_per_report':10,'steps_per_eval':40,'save_every':40,'max_seq_length':768,'mask_prompt':True,
                'grad_checkpoint':True,'seed':42,'report_to':None,'trust_remote_code':False,'lora_parameters':{'rank':8,'dropout':0.0,'scale':16.0}}
        config_path=directory/'run.json';config_path.write_text(json.dumps(config,indent=2)+'\n')
        manifest={'domain':args.domain,'name':args.name,'status':'running','dataset':integrity,'model_lock':model_lock,'config':config,'start_time':time.time()}
        manifest_path=directory/'manifest.json';manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
        with (directory/'training.log').open('w') as log:
            result=subprocess.run([sys.executable,'-m','mlx_lm','lora','--config',str(config_path)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'HF_HUB_OFFLINE':'1','TOKENIZERS_PARALLELISM':'false'})
        manifest.update(status='completed' if result.returncode==0 else 'failed',returncode=result.returncode,seconds=time.time()-manifest['start_time'])
        manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
        print(json.dumps({'domain':args.domain,'status':manifest['status'],'seconds':manifest['seconds'],'directory':str(directory)},indent=2))
        raise SystemExit(result.returncode)
if __name__=='__main__':main()
