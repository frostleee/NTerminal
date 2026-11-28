# Node.js runtime specialist

The corpus has 60 training, 15 validation, and 30 held-out test scenarios across 15 diagnosis labels. It covers module formats, runtime module resolution, package entry points, loaders, TCP and Unix sockets, DNS, filesystem paths and permissions, V8 memory, native addons, environment configuration, asynchronous errors, process signals, and requests for missing context.

The scenarios, reference answers, rubric, and fixture code are original synthetic material released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Package and service names are fictional. The examples target runtime failures and use version and deployment details when those affect the correction.

Rebuild and verify from the repository root with Python 3 and a local `node` executable.

```sh
python3 Tools/LLMTraining/specialists/node/prepare.py
python3 Tools/LLMTraining/audit.py node
python3 Tools/LLMTraining/specialists/node/fixtures/verify.py
```

The three text files are canonical. Each scenario has a unique group. For test rows, commas separate required concepts, tildes separate accepted wordings within a concept, and the final fields contain forbidden and optional required regular expressions. Separate multiple regexes within a field with two tildes. The generator validates every reference answer with the common evaluator before emitting the paired test rubric. The fixtures verify the authored remedies for `mjs-from-input-script`, `subpath-suffix-contract`, and `invalid-file-url-encoding` with reviewed local code and no external dependencies. They were run on Node.js 18.15.0.

Literal rubric checks can miss synonymous remedies and can pass answers that use the expected terms incorrectly. The examples share diagnosis labels across splits and offer limited coverage of each platform and version. A 30-row synthetic test cannot establish 99% accuracy on real terminal failures. Review model output independently before accepting its corrections.

## References

- Module modes, native resolution, loaders, and package maps. [Node.js ECMAScript modules](https://nodejs.org/api/esm.html) · [Node.js packages](https://nodejs.org/api/packages.html)
- System error codes, sockets, DNS, and filesystem operations. [Node.js errors](https://nodejs.org/api/errors.html) · [Net](https://nodejs.org/api/net.html) · [DNS](https://nodejs.org/api/dns.html) · [File system](https://nodejs.org/api/fs.html)
- Runtime options, process signals, child events, and native addons. [Node.js CLI](https://nodejs.org/api/cli.html) · [Process](https://nodejs.org/api/process.html) · [Child process](https://nodejs.org/api/child_process.html) · [C++ addons](https://nodejs.org/api/addons.html)
