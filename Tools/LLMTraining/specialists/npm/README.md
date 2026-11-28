# npm terminal error specialist

| Split | Scenarios | Per diagnosis |
| --- | ---: | ---: |
| Training | 60 | 4 |
| Validation | 15 | 1 |
| Test | 30 | 2 |

The 105 scenarios cover 15 diagnosis labels. They include peer resolution conflicts, stale and missing lockfiles, unsupported Node or npm versions, missing scripts and script executables, permission errors, registry authentication, DNS and TLS failures, integrity mismatches, unavailable versions, node-gyp prerequisites, invalid manifests, and output that requires more context. Several prompts include misleading lifecycle output or adjacent diagnostic facts that help distinguish similar errors.

The original synthetic examples and offline fixtures are dedicated under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). The examples use invented packages, hosts, and logs with conventional npm diagnostic wording. Scenario groups are unique to each split. Held-out cases vary the failure mechanism, evidence, or appropriate repair within each diagnosis label.

## Reproduce

Run these checks from the repository root.

```sh
python3 Tools/LLMTraining/specialists/npm/prepare.py
python3 Tools/LLMTraining/audit.py npm
python3 Tools/LLMTraining/specialists/npm/verify_fixtures.py
```

The source `.psv` files specify each command, diagnostic excerpt, diagnosis, and reference response. The test source also records groups of acceptable solution phrases. The preparation script preserves source order and emits MLX chat records plus the paired test rubric. It does not run the example commands.

The fixture verifier checks a malformed manifest, a missing lockfile, and a manifest change that makes the lockfile stale. Each case exercises the failure and a known repair using npm offline in a temporary directory. The inputs are local and contain no lifecycle scripts. Verified with Node v18.15.0 and npm 9.5.0.

## Evaluation limits

The supplied test set measures performance on authored examples. It has few cases per diagnosis and does not represent the distribution of production logs or npm versions. The solution scorer uses literal phrase alternatives and prohibited patterns as proxies for correctness. It can miss valid paraphrases or accept flawed advice that contains the expected words. The three offline checks verify their authored repairs only. Even 30 successes out of 30 yield a 95% Wilson lower bound of 88.6%.

## References

- Clean-install lockfile requirements and flags that affect dependency resolution. [npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/)
- Manifest fields for engines, dependency ranges, and peer dependencies. [package.json](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/)
- npm script selection and local executable resolution. [npm run](https://docs.npmjs.com/cli/v11/commands/npm-run/)
- Registry-specific credential settings. [npmrc](https://docs.npmjs.com/cli/v11/configuring-npm/npmrc/)
- Configuration options for TLS trust and registry resolution. [npm config](https://docs.npmjs.com/cli/v11/using-npm/config/)
- Cache integrity and verification. [npm cache](https://docs.npmjs.com/cli/v11/commands/npm-cache/)
- User-writable installation prefixes. [npm EACCES guidance](https://docs.npmjs.com/resolving-eacces-permissions-errors-when-installing-packages-globally/)
- Native build toolchain requirements and Python compatibility. [node-gyp installation](https://github.com/nodejs/node-gyp#installation)
