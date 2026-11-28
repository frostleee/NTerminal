# JavaScript terminal error specialist

| Split | Scenarios | Per diagnosis |
| --- | ---: | ---: |
| Training | 60 | 4 |
| Validation | 15 | 1 |
| Test | 30 | 2 |

The 105 scenarios cover 15 diagnoses across syntax, lexical scope and the temporal dead zone, nullish and non-callable values, collection methods, asynchronous flow, JSON parsing, numeric limits, recursion, browser globals, and incomplete diagnostics. The examples distinguish application source errors from package installation and module-loader failures. The occasional Node.js command identifies the runtime that produced the language error.

The original synthetic examples and fixtures are dedicated under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). The corpus uses invented code, names, and application logs with conventional JavaScript exception wording. Each scenario group occurs in one split. Held-out scenarios vary the failure mechanism, diagnostic evidence, or appropriate repair within a label.

## Reproduce

Run from the repository root.

```sh
python3 Tools/LLMTraining/specialists/javascript/prepare.py
python3 Tools/LLMTraining/audit.py javascript
node --test Tools/LLMTraining/specialists/javascript/verify_fixtures.mjs
```

The TSV source records contain a diagnosis label, scenario group, diagnostic excerpt, cause, and solution. Test records also carry groups of acceptable solution phrases. The preparer preserves source order and emits the chat records and test rubric. The separate offline fixtures check the V8 parser's handling of optional chaining after `new`, a detached `Map` method, and unstarted jobs passed to `Promise.all`. They run authored snippets with Node.js v18.15.0 and require no dependencies or network access.

## Evaluation limits

Exception wording varies by engine and version. Each test diagnosis has two examples, which leaves many production failure modes outside the sample. The rubric matches literal phrases and forbidden patterns, so valid paraphrases may miss and faulty advice may contain all the expected words. The three fixture results apply to their authored repairs. With 30 successes out of 30, the 95% Wilson lower bound is 88.6%.

## References

- Language grammar, lexical declarations, built-in objects, and error exceptions. [ECMAScript language specification](https://tc39.es/ecma262/)
- Global objects and runtime-specific APIs available in the fixture runtime. [Node.js v18.15.0 global objects](https://nodejs.org/download/release/v18.15.0/docs/api/globals.html)
- Document interfaces and the browser DOM. [WHATWG DOM standard](https://dom.spec.whatwg.org/)
