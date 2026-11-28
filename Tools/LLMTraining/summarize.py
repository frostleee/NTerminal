"""Summarize the frozen experiment without equating lexical checks with safe repairs."""
import hashlib,json,re
from pathlib import Path
from evaluate import DOMAINS,summarize
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).parent

def extracted_diagnosis(row):
    text=row['response'].strip()
    if text.startswith('```'):
        text=re.sub(r'^```(?:json)?\s*','',text,flags=re.I)
        text=re.sub(r'\s*```$','',text)
    try:return json.loads(text).get('diagnosis_id')
    except (ValueError,AttributeError):return None

def main():
    state=json.loads((HERE/'RUN_STATUS.json').read_text())
    assert state['status']=='completed','Experiment still in progress'
    combined=[];table=[];result={}
    for domain in DOMAINS:
        base=json.loads((HERE/'reports'/f'{domain}.1.5b.baseline.test.json').read_text())
        adapted=json.loads((HERE/'reports'/f'{domain}.1.5b.adapted.test.json').read_text())
        assert base['dataset_sha256']==adapted['dataset_sha256']
        assert base['grader_sha256']==adapted['grader_sha256']
        assert base['model_lock']['revision']==adapted['model_lock']['revision']
        a=adapted['summary'];b=base['summary'];n=a['count']
        base_unfenced=sum(extracted_diagnosis(row)==row['gold'] for row in base['predictions'])/n
        adapted_unfenced=sum(extracted_diagnosis(row)==row['gold'] for row in adapted['predictions'])/n
        result[domain]={'count':n,'baseline_strict':b,'adapted_strict':a,'baseline_fence_tolerant_diagnosis':base_unfenced,
                        'adapted_fence_tolerant_diagnosis':adapted_unfenced,'selection':state['domains'][domain]['selection'],
                        'review':f'specialists/{domain}/review.md','model_review':f'specialists/{domain}/MODEL_REVIEW.md' if (HERE/'specialists'/domain/'MODEL_REVIEW.md').exists() else None}
        combined+=adapted['predictions']
        table.append(f"| {domain} | {n} | {a['valid_json']['rate']:.1%} | {a['diagnosis_correct']['rate']:.1%} | {a['joint_pass']['rate']:.1%} | {a['diagnosis_correct']['wilson95_lower']:.1%} |")
    report={'status':'experiment_completed_target_not_met','target_scope':'Known-catalog correct diagnosis plus safe applicable advice; not arbitrary source patching.',
            'semantic_99_proven':False,'target_99_met':False,'reason':'Models fail held-out cases and lexical rubric is not a semantic correctness certificate. Small authored sets do not establish real-world99%.',
            'model_lock':json.loads((HERE/'model-lock-1.5b.json').read_text()),'domains':result,'aggregate_strict':summarize(combined)}
    review_summary=json.loads((HERE/'reviews-summary.json').read_text()) if (HERE/'reviews-summary.json').exists() else None
    report['qualitative_review']=review_summary
    (HERE/'RESULTS.json').write_text(json.dumps(report,indent=2)+'\n')
    rows='\n'.join(table)
    tolerant_rows='\n'.join(f"| {d} | {v['baseline_fence_tolerant_diagnosis']:.1%} | {v['adapted_fence_tolerant_diagnosis']:.1%} |" for d,v in result.items())
    review_rows='\n'.join(f"| {d} | {v['actionable']} | {v['partial']} | {v['wrong_inapplicable_or_unsafe']} |" for d,v in review_summary['domains'].items()) if review_summary else 'Pending'
    text=f'''# Local LLM experiment — target not met

Seven specialist agents prepared and reviewed PHP, Go, Bash, POSIX sh, npm, Node.js
and JavaScript data. Seven QLoRA adapters were trained locally on Apple M1 Pro,
16GiB memory, using the pinned Qwen2.5-Coder-1.5B-Instruct MLX4-bit base. This is
actual generative model training, separate from the shipped Core ML classifiers.

**99% correct diagnosis plus safe applicable advice was not achieved or proved.**
The user clarified a known-catalog target, not arbitrary source-code patching.
Current adapters are experimental and are not promoted into the terminal runtime.

## Frozen test results

| Specialist | Test cases | Strict JSON/schema | Exact diagnosis ID | Joint lexical proxy | Diagnosis Wilson95 lower |
|---|---:|---:|---:|---:|---:|
{rows}

Strict diagnosis requires the contract's JSON object and exact catalog ID. The
baseline often wraps JSON in Markdown fences, so its strict zeros must not be
read as zero understanding. RESULTS.json includes an explicitly **post-hoc,
fence-tolerant exact-ID diagnostic** for both baseline and adapter to make that
format confound visible. It changes no primary score or checkpoint decision.

The joint column only checks exact ID, context flag, required words/patterns and
detected unsafe wording. It is **not the percentage of actually correct fixes**.
Specialist reviews demonstrated wrong advice passing and correct paraphrases
failing. Factual cause semantics are not automatically verified. Raw outputs,
missing terms and forbidden matches are in reports/*.test.json.

## Format-tolerant exploratory comparison

This post-hoc diagnostic removes only an outer Markdown JSON fence; it does not
repair labels or use semantic interpretation. It is not the pre-registered strict
score. Bash degrades in this comparison, so fine-tuning is not uniformly better.

| Specialist | Base exact ID after fence removal | Adapter exact ID after fence removal |
|---|---:|---:|
{tolerant_rows}

## Specialist reading of generated answers

All214adapted replies were read by their corpus authors in a separate, model-assisted,
unblinded pass. This is a provisional qualitative review, not an independent human
benchmark and not a percentage of correct joint diagnoses/repairs. No generated
advice was executed. Actionable advice can still use a wrong catalog ID.

| Specialist | Actionable | Partial/generic | Wrong/inapplicable/unsafe |
|---|---:|---:|---:|
{review_rows}

The reviewers found, among other failures, advice to disable PHP TLS verification,
misuse of private Go module routing, invalid shell permission changes and an ARM64
add-on proposed for an x64 Node runtime. Several lexical passes were semantically
wrong; some useful paraphrases were rejected. See specialists/*/MODEL_REVIEW.md and
reviews-summary.json for individual judgments and their limits.

## Protocol and supervision

- 433 training,107validation and214test original authored synthetic scenarios.
- All evaluated IDs have training support; exact prompts and group IDs are disjoint.
  Mechanism families can still be related across splits, so these are regression
  fixtures rather than independent production projects.
- A 0.5B pilot and a preliminary 1.5B run motivated the main experiment using
  validation only. Main training:160updates,LR2e-5,rank8,eightlayers,batch1,
  sequence768,promptmasking,checkpointing,seed42,offline,oneGPUjob at a time.
- Each adapter checkpoint was selected by lowest logged NLL on four validation
  batches. All seven selections were frozen before test generation.
- Before test generation, a separate **same-author** review found factual exam
  defects. Authorized corrections in Bash/sh/npm/Node/JavaScript are documented
  with hashes in specialists/*/HOLDOUT_REVISION.md. Train/valid stayed byte-identical,
  so completed weights were reused. No correction used model test outputs.
- The scorer rejects malformed/empty fields and several unsafe TLS/credential
  suggestions; it still cannot prove safety or semantic correctness. Version and
  SHA-256 identify the exact grader in every final report.
- Authors' reference fixtures are vetted code, not generated advice. All seven
  specialist fixture sets were checked separately; no generated suggestion was run.
- No new release, GitHub publication or current runtime/model replacement is part
  of this research run. Local weights and logs are in ignored .llm-artifacts/.

## Interpretation and next requirements

On just30cases, a perfect score has Wilson95lower88.6%; on32it is89.3% even under
an IID assumption. The current synthetic family structure is weaker evidence.
The statistical proxy gate is therefore separate from semantic certification;
`target_99_met` remains false. Larger models or more updates alone cannot repair
an inadequate benchmark.

For the clarified catalog goal, next acceptance work needs independently authored
real diagnostics, reviewed safe catalog advice, explicit out-of-catalog abstention,
and blinded substantive scoring. Track precision **and coverage**, including
incorrect diagnoses, unsupported causes, unsafe advice and generic non-solutions.
A safe catalog/retrieval gate is a better candidate for that acceptance stage than
promoting the current unrestricted generated remedies. Further tuning must use
validation and a fresh final holdout rather than chasing these test scores.

See [reproduction](README.md), [machine-readable results](RESULTS.json),
[progress/config provenance](RUN_STATUS.json) and each specialist's review files.
'''
    (HERE/'EXPERIMENT_REPORT.md').write_text(text)
    print(json.dumps({d:r['adapted_strict']['diagnosis_correct']['rate'] for d,r in result.items()},indent=2))
if __name__=='__main__':main()
