# Node.js holdout revision

This revision preceded held-out generation and used only authored examples and hand-written scorer probes. The 30 test prompts, IDs, groups, labels, and context flags are unchanged. The 60 training and 15 validation examples are byte-for-byte identical.

| File | Previous SHA-256 | Revised SHA-256 |
| --- | --- | --- |
| train.jsonl | 0959044b6eef3d95ee0f31f61e1112355b327c9df93978486c623a6d61069aea | Same |
| valid.jsonl | 482dc3b861cddb1975d828f29984f77ce5b33a279acb7617e73150089d07fcbf | Same |
| test.jsonl | 20ec3e0f1d13e92804fb9c6542182aff4d3b3ab88fbb0b6a2ffb00bf968c7b18 | e311907bfb88d5c7450c1ae6f72ec9d969bc0ab9b22f2f56e2ee42d84b1b31a0 |
| eval.jsonl | c41e0ff32054c0712f2a9a439b15d9530f4736b279f8b5bb404d475f18b26cb1 | 81b4244b50dc0d688346372002f43622424d8a842f5c90e542540fdf42bb5114 |

| Case | Changed row | Rationale |
| --- | --- | --- |
| subpath-suffix-contract | Rubric | Require the exact public specifier. A valid correction can name the old specifier while giving the replacement. |
| tsx-precompile | Rubric | Reject explicit advice against using the built entry. |
| wildcard-listener-conflict | Rubric | Block broad bind suggestions and force kills. Allow diagnostic descriptions of the existing wildcard listener. |
| obsolete-socket-file | Rubric | Require service stoppage and relaunch. Block recursive or wholesale runtime-directory removal. |
| denied-config-read | Rubric | Block world-readable permission changes. |
| directory-rename-acl | Rubric | Accept group ACL and symbolic group write terms. Block broad write permissions. |
| invalid-file-url-encoding | Answer, rubric | Identify the asset URL explicitly and reject direct use of its encoded pathname. |
| wrong-node-on-path | Answer, rubric | Specify manager reload and a service start or restart. |
| late-child-exit-handler | Answer, rubric | Prefer close and handle spawn errors. Reject explicit advice to skip the exit status check. |
| lost-promise-from-timer | Rubric | Require per-refresh handling and reject an exclusively external handler. |
| explicit-sigkill-event | Answer | Present the target as an inference and verify it in the job-manager logs. |
| ambiguous-bind-denial | Answer, rubric | Request the missing Node version and omit secrets from the requested diagnostics. |

The rebuilt corpus passed the audit, all 30 references passed scoring, and all 12 hand-written probes produced the expected scores. Three fixture pairs passed in Node.js 18.15.0. See [the full case review](review.md).
