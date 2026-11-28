"""Pin/download an MLX model into an ignored local directory, without remote code."""
import argparse,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def main():
    from huggingface_hub import HfApi,snapshot_download
    parser=argparse.ArgumentParser();parser.add_argument('--repo',default='mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit');parser.add_argument('--directory',type=Path,default=ROOT/'.llm-artifacts/base-coder1.5b');parser.add_argument('--lock',type=Path,default=ROOT/'Tools/LLMTraining/model-lock-1.5b.json');args=parser.parse_args()
    assert shutil.disk_usage(ROOT).free>2*1024**3,'Less than 2GiB free; do not download.'
    info=HfApi().model_info(args.repo)
    root=args.directory.resolve();root.parent.mkdir(parents=True,exist_ok=True)
    snapshot_download(args.repo,revision=info.sha,local_dir=root,allow_patterns=['*.json','*.safetensors','tokenizer.model','LICENSE','README.md'],max_workers=2)
    files={}
    for file in root.iterdir():
        if not file.is_file():continue
        digest=hashlib.sha256()
        with file.open('rb') as handle:
            for chunk in iter(lambda:handle.read(1024*1024),b''):digest.update(chunk)
        files[file.name]={'sha256':digest.hexdigest(),'bytes':file.stat().st_size}
    result={'repository':args.repo,'revision':info.sha,'license':'Apache-2.0','local_directory':str(root.relative_to(ROOT)),'files':files}
    args.lock.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'revision':info.sha,'bytes':sum(v['bytes'] for v in files.values())}))
if __name__=='__main__':main()
