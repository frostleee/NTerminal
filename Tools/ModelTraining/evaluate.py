"""Print held-out reports; regenerate with train_classifier.py after dataset changes."""
import json
from pathlib import Path
r=json.loads((Path(__file__).parent/'evaluation.json').read_text())
for model,report in r.items():
    for split in ['validation','test']:
        print(model,split,{k:v for k,v in report[split].items() if k!='predictions'})
