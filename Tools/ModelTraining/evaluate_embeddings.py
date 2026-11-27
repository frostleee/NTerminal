"""Small independent query/relevance fixture report; not production retrieval quality."""
import json
from pathlib import Path
import numpy as np
from train_classifier import vector
HERE=Path(__file__).parent
OUT=HERE.parents[1]/'Sources/NeuralCore/Resources/Models'
m=json.loads((OUT/'metadata.json').read_text()); vocab={t:i for i,t in enumerate(m['vocabulary'])}; idf=np.array(m['idf'],dtype=np.float32)
W=np.load(HERE/'weights.npz')['embedding_W']
commands=['docker compose up','git diff --stat','lsof -nP -iTCP:5432 -sTCP:LISTEN','go test ./...','du -sh .','kubectl get events','python3 app.py','npm install']
fixtures=[('docker containers',0),('uncommitted git changes',1),('list processes listening on TCP',2),('run go tests',3),('disk usage folder',4),('kubernetes events',5),('install a package dependency',7),('покажи docker контейнеры',0)]
def embed(text):
    e=W@vector(text,vocab,idf); return e/max(np.linalg.norm(e),1e-9)
D=np.stack([embed(s) for s in commands])
rows=[]
for query,relevant in fixtures:
    scores=D@embed(query); ranked=np.argsort(-scores)
    rank=int(np.where(ranked==relevant)[0][0])+1
    rows.append(dict(query=query,expected=commands[relevant],top=commands[int(ranked[0])],rank=rank))
report=dict(description='8 authored queries against 8 candidate commands. Independent of classifier held-out sets; small illustrative fixture, not production validation.',top1=sum(r['rank']==1 for r in rows)/len(rows),mrr=sum(1/r['rank'] for r in rows)/len(rows),queries=rows)
(HERE/'embedding-evaluation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
