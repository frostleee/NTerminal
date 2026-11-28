# Bash specialist

`corpus.tsv` contains 105 original English Bash scenarios. Run `python3 prepare.py`
from this directory to regenerate the four JSONL files.

| Split | Chat rows | Distinct scenario groups |
|---|---:|---:|
| Training | 60 | 60 |
| Validation | 15 | 15 |
| Test | 30 | 30 |
| Test rubric | 30 | One per test row |

Fifteen diagnosis labels cover grammar, quoting, required inputs, conditional and
arithmetic operations, expansion, Bash version differences, command lookup,
permissions, redirection, paths, process scope, exit statuses, interpreter
selection and insufficient evidence. Every label has four training scenarios,
one validation scenario and two test scenarios.

Each user message contains a synthetic invocation and diagnostic transcript.
The assistant emits an English JSON object with a diagnosis, cause, proposed
correction and an indication of whether more context is required. The evaluation
rubric requires the expected diagnosis and context flag and one phrase from each
listed concept. Forbidden patterns screen for a few high-impact unsafe suggestions.
Phrase matching can miss valid synonyms or accept an otherwise incorrect answer.
Review causes and solutions on their merits before treating passes as correct.

Examples represent distinct failure mechanisms or materially different contexts.
The generator checks unique scenario IDs, normalized diagnostic strings and
training support for the validation and test labels. The normalization removes
script filenames and reported line numbers. It does not establish that every
semantic pattern in the authored fixtures is independent of related training
examples. The same author wrote the corpus and rubric. The synthetic examples
therefore measure performance against this set. They cannot establish 99%
accuracy on novel, real Bash failures. Even 30 correct answers out of 30 leaves
a 95% Wilson lower bound of about 88.6% for independent draws.

Run `python3 check_fixtures.py` to reproduce three failures and confirm their
fixes on local `/bin/bash`. These fixtures check an unset variable, an octal
interpretation of a decimal string and a `let` expression that returns a
failure status under errexit. The corpus also labels the corresponding compound
arithmetic command with Bash 5.2, where errexit applies to that form. The runner starts Bash with a minimal environment
inside a temporary directory and runs only the authored fragments. Verified
with macOS Bash 3.2.57. These checks validate the reference remedies.

Diagnostics and recommendations are original, synthetic examples. Mechanisms
were checked against the [GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html),
especially [conditional constructs](https://www.gnu.org/software/bash/manual/html_node/Conditional-Constructs.html),
[shell arithmetic](https://www.gnu.org/software/bash/manual/html_node/Shell-Arithmetic.html)
and [the set builtin](https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html).
