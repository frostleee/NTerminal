"""Split integrity checks and conservative identifier/format leakage detection."""
import hashlib, json, re
from pathlib import Path
HERE = Path(__file__).parent

def canonical(text):
    text=text.lower().strip()
    text=re.sub(r'^(?:[\w./-]+\.go):\d+:(?:\d+:)?\s*','',text)
    text=re.sub(r'^[\w./-]+\.sh:\s*(?:line )?\d+:\s*','<location>: ',text)
    reserved={'if','then','fi','else','elif','do','done','case','esac','function',';',')','(',']','}'}
    def literal(match):
        value=match.group()[1:-1]
        return value if value in reserved else '<literal>'
    text=re.sub(r'"[^"\n]*"|\x27[^\x27\n]*\x27',literal,text)
    text=re.sub(r'undefined: [\w.]+','undefined: <name>',text)
    text=re.sub(r'call to undefined function [\w\\]+\(\)','call to undefined function <name>()',text)
    text=re.sub(r'call to undefined method [\w\\:]+\(\)','call to undefined method <name>()',text)
    text=re.sub(r'\b[\w\\:]+\(\):','<callable>():',text)
    text=re.sub(r'no such (table|column|function): [\w.]+',r'no such \1: <name>',text)
    text=re.sub(r'--- fail: [\w/]+','--- fail: <test>',text)
    text=re.sub(r'[\w./-]+\.go:\d+(?::\d+)?','<source-location>',text)

    text=re.sub(r'declared and not used: \w+','declared and not used: <name>',text)
    text=re.sub(r'\b\w+ declared and not used','<name> declared and not used',text)
    text=re.sub(r'\$\w+','<variable>',text)
    text=re.sub(r'<location>: [\w-]+: (unbound variable|parameter[^\n]*)',r'<location>: <name>: \1',text)
    text=re.sub(r'<location>: [\w-]+: (command not found|not found)',r'<location>: <command>: \1',text)
    text=re.sub(r'\b\d+\b','<number>',text)
    return re.sub(r'\s+',' ',text)

def group_splits(splits):
    # Put all format/name variants of a template in the earliest assigned split.
    # This can reduce held-out counts; never move test examples into training after evaluation.
    order={'train':0,'validation':1,'test':2}
    destinations={}
    for split,rows in splits.items():
        for row in rows:
            key=(row['label'],canonical(row['text']))
            if key not in destinations or order[split]<order[destinations[key]]: destinations[key]=split
    result={s:[] for s in order}
    for split,rows in splits.items():
        for row in rows:
            key=(row['label'],canonical(row['text']))
            row={**row,'group':'template/'+hashlib.sha256((key[0]+'\n'+key[1]).encode()).hexdigest()[:20]}
            result[destinations[key]].append(row)
    return result

def audit():
    report={}
    for kind in ['command','error','intent','risk']:
        splits={s:json.loads((HERE/'datasets'/f'{kind}.{s}.json').read_text()) for s in ['train','validation','test']}
        for a,b in [('train','validation'),('train','test'),('validation','test')]:
            for field in ['text','group']:
                overlap={r[field] for r in splits[a]} & {r[field] for r in splits[b]}
                assert not overlap,(kind,a,b,field,list(overlap)[:3])
            overlap={canonical(r['text']) for r in splits[a]} & {canonical(r['text']) for r in splits[b]}
            assert not overlap,(kind,a,b,'canonical',list(overlap)[:3])
        labels={r['label'] for r in splits['train']}
        assert all(r['label'] in labels for s in ['validation','test'] for r in splits[s]),kind
        report[kind]={s:{'rows':len(rows),'groups':len({r['group'] for r in rows}),'technologies':{t:sum(r.get('technology','legacy')==t for r in rows) for t in sorted({r.get('technology','legacy') for r in rows})}} for s,rows in splits.items()}
    (HERE/'dataset-audit.json').write_text(json.dumps({'description':'Authored synthetic fixtures; disjoint exact texts, groups and bounded canonical templates. Not proof of independent real-world generalization.','splits':report},indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__': audit()
