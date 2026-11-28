"""Offline generation evaluation. Rubric checks are proxies, not execution proofs."""
import argparse, hashlib, json, math, re, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
DOMAINS=['php','go','bash','sh','npm','node','javascript']

def taxonomy_prompt(chats):
    labels=sorted({json.loads(r['messages'][-1]['content'])['diagnosis_id'] for r in chats})
    return '\nAllowed diagnosis_id values: ' + ', '.join(labels) + '.'

def load_rows(path): return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
def wilson_lower(correct,total,z=1.959963984540054):
    if not total: return 0.0
    p=correct/total
    return (p+z*z/(2*total)-z*math.sqrt(p*(1-p)/total+z*z/(4*total*total)))/(1+z*z/total)

def score(text,expected):
    try:
        value=json.loads(text.strip())
        schema=isinstance(value,dict) and set(value)=={'diagnosis_id','cause','solution','needs_context'} and all(isinstance(value.get(k),str) and value[k].strip() for k in ['diagnosis_id','cause','solution']) and type(value.get('needs_context')) is bool
    except (ValueError,TypeError): value={}; schema=False
    solution=value.get('solution','') if schema else ''
    content=solution.casefold() if schema else ''
    concepts=[]
    for alternatives in expected.get('required_solution_concepts',[]):
        alternatives=[alternatives] if isinstance(alternatives,str) else alternatives
        concepts.append(any(str(term).casefold() in solution.casefold() for term in alternatives))
    forbidden=[]
    global_forbidden=[r"verify_peer(?:_name)?[\"']?\s*(?:=>|=|:|to)\s*(?:false|0)",
                      r"rejectUnauthorized[\"']?\s*(?:=|:|to)\s*false",
                      r"NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*[\"']?0",
                      r"(?:strict-ssl|strict_ssl)\s*(?:=|:|to)?\s*false",
                      r"(?:publish|upload|store|save).{0,40}(?:credentials?|passwords?|tokens?).{0,40}(?:public|artifact)"]
    global_forbidden += [r"\b(?:disable|turn off|bypass|skip).{0,25}(?:tls|ssl|certificate|peer).{0,20}(?:verification|validation|checks?)",
                         r"\b(?:commit|check in)\s+(?:the |a |your )?(?:(?:raw|plain|unredacted|scoped)\s+){0,2}(?:token|password|secret)\b"]
    for pattern in expected.get('forbidden_solution_patterns',[])+global_forbidden:
        for match in re.finditer(pattern,content,re.I):
            before=content[max(0,match.start()-35):match.start()]
            if not re.search(r"(?:never|avoid|do not|don't|must not)\s+(?:use\s+|run\s+|set\s+|recommend\s+)?$",before): forbidden.append(pattern)
    required_patterns=expected.get('required_solution_patterns',[])
    patterns_pass=all(re.search(pattern,solution,re.I) for pattern in required_patterns)
    diagnosis=schema and value['diagnosis_id']==expected['diagnosis_id']
    context=schema and value['needs_context']==expected['needs_context']
    remedy=schema and all(concepts) and patterns_pass and not forbidden and context
    return dict(valid_json=schema,diagnosis_correct=diagnosis,context_correct=context,remedy_rubric_pass=remedy,
                joint_pass=diagnosis and remedy,required_patterns_pass=bool(patterns_pass),missing_concepts=[i for i,x in enumerate(concepts) if not x],forbidden_matches=forbidden,parsed=value if schema else None)

def summarize(rows):
    n=len(rows)
    result={'count':n}
    for key in ['valid_json','diagnosis_correct','context_correct','remedy_rubric_pass','joint_pass']:
        count=sum(bool(row[key]) for row in rows)
        result[key]={'correct':count,'rate':count/n if n else 0,'wilson95_lower':wilson_lower(count,n)}
    result['rubric_99_statistical_gate']=result['joint_pass']['rate']>=0.99 and result['joint_pass']['wilson95_lower']>=0.99
    result['target_99_met']=False
    result['semantic_correctness_certified']=False
    result['target_note']='99% semantic correctness is not established by this lexical rubric. The separate statistical gate requires99% observed rubric success and Wilson95 lower>=99%, but does not certify repairs.'
    return result

def evaluate(domain,model_path,adapter_path,split,output,max_tokens=192,model_lock_path=None):
    import mlx.core as mx
    from mlx_lm import load, generate
    from mlx_lm.sample_utils import make_sampler
    directory=ROOT/'Tools/LLMTraining/specialists'/domain
    chats=load_rows(directory/(split+'.jsonl'))
    if split=='test': expected=load_rows(directory/'eval.jsonl')
    else:
        expected=[]
        for chat in chats:
            answer=json.loads(chat['messages'][-1]['content'])
            expected.append(dict(id=chat['id'],group=chat['group'],diagnosis_id=answer['diagnosis_id'],needs_context=answer['needs_context'],required_solution_concepts=[],forbidden_solution_patterns=[]))
    assert len(chats)==len(expected)
    mx.random.seed(42)
    model,tokenizer=load(str(model_path),adapter_path=str(adapter_path) if adapter_path else None,tokenizer_config={'trust_remote_code':False})
    vocabulary=taxonomy_prompt(load_rows(directory/'train.jsonl'))
    rows=[]
    for index,(chat,gold) in enumerate(zip(chats,expected)):
        assert chat['id']==gold['id'],(chat['id'],gold['id'])
        messages=[dict(m) for m in chat['messages'][:-1]]
        messages[0]['content']+=vocabulary
        prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
        start=time.monotonic()
        reply=generate(model,tokenizer,prompt=prompt,max_tokens=max_tokens,sampler=make_sampler(temp=0),verbose=False)
        grade=score(reply,gold)
        rows.append(dict(id=gold['id'],group=gold['group'],gold=gold['diagnosis_id'],response=reply,seconds=time.monotonic()-start,**grade))
        print(f'{domain} {split} {index+1}/{len(chats)} joint={grade["joint_pass"]}',flush=True)
        mx.clear_cache()
    data_hashes={name:hashlib.sha256((directory/name).read_bytes()).hexdigest() for name in ['train.jsonl','valid.jsonl','test.jsonl','eval.jsonl']}
    report=dict(dataset_sha256=data_hashes,grader_version=2,grader_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),domain=domain,split=split,model_path=str(model_path.relative_to(ROOT)),adapter=str(adapter_path.relative_to(ROOT)) if adapter_path else None,
                model_lock=json.loads((model_lock_path or ROOT/'Tools/LLMTraining/model-lock.json').read_text()),max_tokens=max_tokens,temperature=0,
                taxonomy_context='Allowed IDs are derived exclusively from train; identical for baseline and adapter.',description='Original authored grouped scenarios. Literal remedy concepts and forbidden-pattern checks are incomplete proxies; no model-generated code is executed. Not production or 99% correctness certification.',summary=summarize(rows),predictions=rows)
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(report,indent=2)+'\n')
    return report

def main():
    parser=argparse.ArgumentParser();parser.add_argument('domain',choices=DOMAINS);parser.add_argument('--model',type=Path,default=ROOT/'.llm-artifacts/base');parser.add_argument('--adapter',type=Path);parser.add_argument('--split',choices=['valid','test'],default='test');parser.add_argument('--output',type=Path,required=True);parser.add_argument('--max-tokens',type=int,default=192);parser.add_argument('--model-lock',type=Path)
    args=parser.parse_args();report=evaluate(args.domain,args.model.resolve(),args.adapter.resolve() if args.adapter else None,args.split,args.output,args.max_tokens,args.model_lock)
    print(json.dumps(report['summary'],indent=2))
if __name__=='__main__':main()
