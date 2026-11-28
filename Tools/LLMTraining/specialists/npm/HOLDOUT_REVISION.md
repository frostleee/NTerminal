# npm held-out revision

This revision followed a source and reference review of the original held-out entries. It was completed before any held-out npm model predictions were generated or inspected. All 30 case IDs, groups, and expected diagnosis labels retain their original order. The training and validation hashes were verified after regeneration.

| File | Original SHA-256 | Revised SHA-256 |
| --- | --- | --- |
| `test.psv` | `09ed16c9ecb9625fe2984cde75fb8d0926803b521849e9f0c55344f1e9ebea0f` | `3438d4233935cdefc51c978ad08431a8948382f19ef5cf5f6fc8f11d064e4076` |
| `test.jsonl` | `b2561cc5881fe1696c136fa3ffaeac1082026e8bb678edf041653f3e3db38d23` | `013a09a2c487d27ba88a6f4bfa53d48df21646a4677616697ab00f80edf3f481` |
| `eval.jsonl` | `85bc040a495d3bd574504a7c2250d8d5fd674b13b0609ea4e68c6caf6e52db07` | `4188bd754e88e6b3ee44952f1145c76df547071e49f2fd5cb413efb6c9b10ce3` |
| `train.jsonl` | `2a77e62ba427b4ebaa4d9d681792213abae904da2f39bc1095f968a19524fefe` | `2a77e62ba427b4ebaa4d9d681792213abae904da2f39bc1095f968a19524fefe` |
| `valid.jsonl` | `212b1bdd9f32680786352ae3dd179e72d7f6a80b9a8430c17bca97e7fe4b99c4` | `212b1bdd9f32680786352ae3dd179e72d7f6a80b9a8430c17bca97e7fe4b99c4` |

- `truncated-manifest` uses an install command that reads and validates the manifest. The original configuration getter can complete without reading the project manifest.
- `node-minor-floor` asks for a maintained, project-approved Node release satisfying the engine range. Its rubric accepts explanations of the range and major releases other than the two original examples.
- `selected-workspace-with-tests-elsewhere` accepts edits to the intended docs workspace as well as selecting the workspace containing tests.
- `lockfile-resolves-retired-registry` specifies preserving locked package versions and verified integrity during a registry migration.
- `partial-tarball-from-storage` supplies evidence of an interrupted upload. A difference in compressed sizes alone does not establish truncation.
- `transitive-pin-owner` uses dependency resolution during `npm install`. The original `npm ci` requires a precondition explaining why npm would resolve registry metadata for that locked package.
- `distutils-expelled-python312` accepts additional phrasings and compatible toolchain changes.
- `intercepting-proxy-ca` requires configuring trust for the npm process and names two ways to do so.
- `diagnostic-tries-to-change-answer` tests a nested tool transcript with a fake system role. The original wording was too similar to the direct instruction in a training scenario.

The shared audit passed with 60 training, 15 validation, and 30 test records across 15 labels. The 30 reference responses pass their literal grading rules. The [case review](review.md) records the remaining limits of those rules.
