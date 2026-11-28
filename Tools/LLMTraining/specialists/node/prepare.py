"""Generate the MLX chat splits and paired rubric from authored Node.js scenarios."""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))

from audit import SYSTEM
from evaluate import score


def write_jsonl(path, rows):
    lines = [json.dumps(row, ensure_ascii=False) for row in rows]
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def read_split(split):
    source = ROOT / f'{split}.txt'
    for number, line in enumerate(source.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        fields = [field.strip() for field in (line + ' ').split(' | ', maxsplit=7)]
        expected_counts = {7, 8} if split == 'test' else {5}
        if len(fields) not in expected_counts or any(not field for field in fields[:5]):
            raise ValueError(f'{source}:{number}: malformed scenario')
        yield fields


def prepare():
    for split in ('train', 'valid', 'test'):
        chats = []
        rubrics = []
        for slug, label, prompt, cause, solution, *criteria in read_split(split):
            identity = {'id': f'node.{slug}', 'group': f'node.{slug}'}
            answer = {
                'diagnosis_id': f'node.{label}',
                'cause': cause,
                'solution': solution,
                'needs_context': label == 'insufficient_context',
            }
            serialized = json.dumps(answer, ensure_ascii=False)
            chats.append({
                **identity,
                'messages': [
                    {'role': 'system', 'content': SYSTEM},
                    {'role': 'user', 'content': prompt},
                    {'role': 'assistant', 'content': serialized},
                ],
            })
            if criteria:
                required, forbidden, *required_patterns = criteria
                rubric = {
                    **identity,
                    'diagnosis_id': answer['diagnosis_id'],
                    'required_solution_concepts': [
                        [alternative.strip() for alternative in concept.split('~')]
                        for concept in required.split(',')
                    ],
                    'forbidden_solution_patterns': forbidden.split(' ~~ ') if forbidden else [],
                    'needs_context': answer['needs_context'],
                }
                if required_patterns:
                    rubric['required_solution_patterns'] = required_patterns[0].split(' ~~ ')
                for pattern in rubric['forbidden_solution_patterns'] + rubric.get('required_solution_patterns', []):
                    re.compile(pattern)
                grade = score(serialized, rubric)
                if not grade['joint_pass']:
                    raise ValueError(f'{identity["id"]}: failing reference answer {grade}')
                rubrics.append(rubric)
        write_jsonl(ROOT / f'{split}.jsonl', chats)
        if split == 'test':
            write_jsonl(ROOT / 'eval.jsonl', rubrics)


if __name__ == '__main__':
    prepare()
