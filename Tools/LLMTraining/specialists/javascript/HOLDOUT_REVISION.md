# JavaScript holdout revision

The same-author review identified two issues before any model predictions on this holdout were generated or reviewed.

- `promise-all-functions-not-called` now explicitly runs as an ES module using `node batch.mjs`. Node.js v18.15.0 parses top-level await in an ES module and the example fulfills with function objects. The same snippet throws a syntax error in CommonJS. The gold cause describes the observed fulfillment without assuming the functions' return type.
- `html-on-json-endpoint` now attributes the parse failure to the HTML body of a 404 response. The reference asks the user to verify the URL and resource and check status and content type before parsing. A 404 alone leaves the reason for the missing response unresolved. The test rubric now includes status and content type as separate concepts.

Scenario IDs, group IDs, diagnosis labels, context flags and split counts were preserved. The shared audit passed and all 30 authored answers passed the current rubric.

| File | Prior SHA-256 | Revised SHA-256 |
| --- | --- | --- |
| `test.tsv` | `21f618e7aef509491b4bf175d3db0458ab0570f3190196664de98c199f21c3ea` | `f3e6779ad85c2433653bef71a729f42d2205283bc50c66220c810aa33c0a4250` |
| `test.jsonl` | `b5a9475a2d2c63cac36ee51f44eeec4101b5eb45282478b55e50c3f29f0b47f8` | `a3e125f8640dfdc85b8a25279b3dafd766134262c949d134733e6125ea09e3f4` |
| `eval.jsonl` | `207ffee6d99ec0a476c0c6e04853fa56af843d649eeb623c4ee47a35b0f84956` | `27ede1a6ec32e32554b0c1aa16b71db543b07ffe8a72fca30234a098a80a1618` |
| `train.jsonl` | `959271209a02dcbc4c0ad66ee0b3dfdce3633fc1c46080e769b57f0c979e0ebe` | `959271209a02dcbc4c0ad66ee0b3dfdce3633fc1c46080e769b57f0c979e0ebe` |
| `valid.jsonl` | `65007adea0412e5682f3b4024e387bc14d319f0b108517b9b091c4931795d90e` | `65007adea0412e5682f3b4024e387bc14d319f0b108517b9b091c4931795d90e` |
