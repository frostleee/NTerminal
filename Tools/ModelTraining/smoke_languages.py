"""Real diagnostic/card integration fixtures, separate from held-out model metrics.
Runs only the small authored programs below. PHP uses an existing local Docker image.
"""
import argparse, json, os, shutil, subprocess, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).parent

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--php-image',default='php:8.4-cli'); args=parser.parse_args()
    executable=ROOT/'dist/neural'
    if not executable.exists(): raise SystemExit('Build with bash Tools/build-cli.sh release first.')
    environment={k:v for k,v in os.environ.items() if k not in ['BASH_ENV','ENV','NT_SESSION','NT_NONCE','NEURAL_SMOKE_MISSING']}
    environment.update(GOTOOLCHAIN='local',GO111MODULE='off',GOPROXY='off',GOSUMDB='off')
    rows=[]
    with tempfile.TemporaryDirectory(prefix='neural-language-smoke-',dir='/private/tmp') as temporary:
        directory=Path(temporary)
        def check(name,command,actual,title,detail=None):
            result=subprocess.run(actual,capture_output=True,text=True,env=environment,timeout=60)
            assert result.returncode != 0,(name,result.stdout,result.stderr)
            output=result.stdout+result.stderr
            card=subprocess.run([str(executable),'inspect','--command',command,'--exit-code',str(min(255,result.returncode)),'--color','never'],input=output,capture_output=True,text=True,timeout=30,check=True).stdout
            assert title in card,(name,output,card)
            if detail: assert detail in card,(name,card)
            rows.append(dict(name=name,command=command,title=title,passed=True,output=output.replace(str(directory),'<fixture>')))
            print('PASS',name,flush=True)
        go=shutil.which('go')
        if go:
            file=directory/'main.go'
            file.write_text('package main\nfunc main() { var count int = "hello"; println(count) }\n')
            check('Go type mismatch','go run main.go',[go,'run',str(file)],'Go type error','expected int, got string')
            file.write_text('package main\nfunc main() { println(missingInvoice) }\n')
            check('Go unknown name','go run main.go',[go,'run',str(file)],'Go type error','missingInvoice')
            file.write_text('package main\nfunc main() { var count int }\n')
            check('Go unused variable','go run main.go',[go,'run',str(file)],'Go unused declaration','count')
        for shell,label in [('/bin/bash','bash'),('/bin/sh','sh')]:
            file=directory/'run.sh'; file.write_text('set -u\nprintf "%s" "$NEURAL_SMOKE_MISSING"\n')
            check(label+' required variable',label+' run.sh',[shell,str(file)],'Bash required variable unset' if label=='bash' else 'POSIX sh required variable unset','NEURAL_SMOKE_MISSING')
            file.write_text('if true; then\nprintf "ok"\n')
            check(label+' syntax',label+' -n run.sh',[shell,'-n',str(file)],'Bash syntax error' if label=='bash' else 'POSIX sh syntax error')
        sqlite=shutil.which('sqlite3')
        if sqlite:
            check('SQLite missing table','sqlite3 :memory:',[sqlite,':memory:','SELECT * FROM absent_table;'],'SQL table or relation missing','absent_table')
            check('SQLite unique constraint','sqlite3 :memory:',[sqlite,':memory:',"CREATE TABLE sample(code TEXT UNIQUE); INSERT INTO sample VALUES('x'); INSERT INTO sample VALUES('x');"],'SQL unique constraint violation','sample.code')
            check('SQLite syntax','sqlite3 :memory:',[sqlite,':memory:','SELEC 1;'],'SQL syntax error')
        php=shutil.which('php')
        runner=[php] if php else ['docker','run','--rm','--network','none',args.php_image,'php']
        if php or subprocess.run(['docker','image','inspect',args.php_image],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
            check('PHP argument type','php worker.php',runner+['-r','declare(strict_types=1); function save(int $count) {} save("hello");'],'PHP type mismatch','expected int, got string')
            check('PHP undefined function','php worker.php',runner+['-r','missing_invoice_formatter();'],'PHP undefined function','missing_invoice_formatter')
            check('PHP syntax','php -l worker.php',runner+['-r','if (true) { echo "x";'],'PHP syntax failure','Unclosed')
        else:
            rows.append(dict(name='PHP runtime fixtures',passed=None,reason='No PHP CLI or existing local PHP Docker image.'))
    report=dict(description='Known authored integration fixtures executed with real tools; not unseen model-accuracy evidence.',modelVersion=json.loads((ROOT/'Sources/NeuralCore/Resources/Models/metadata.json').read_text())['modelVersion'],fixtures=rows)
    (HERE/'runtime-evaluation.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__': main()
