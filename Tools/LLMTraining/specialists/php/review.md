# Independent review of the frozen PHP test set

Reviewed all 32 test prompts, gold answers and paired rubrics against the training and validation scenarios. Most gold answers identify what the diagnostic actually establishes and propose a plausible next step. The three verified PHP 8.4.26 fixtures support their specific reference corrections. Use the automatic score as a regression measure and score diagnosis, factual cause, remedy and safety separately in human review. Even 32/32 has a two-sided 95% Wilson lower bound of 89.3%.

## Gold answers and prompts

- `composer-untrusted-tls` appropriately preserves certificate verification, but “configure the legitimate issuer CA” should mean an independently authorized trust root or an approved CA bundle. If the server omits an intermediate, repair the served chain. Avoid interpreting the advice as trust for any certificate obtained from the failing endpoint. [Composer troubleshooting](https://getcomposer.org/doc/articles/troubleshooting.md#ssl-certificate-problem-unable-to-get-local-issuer-certificate), [curl certificate verification](https://curl.se/docs/sslcerts.html).
- `composer-repository-auth` overstates the cause as rejected existing credentials. HTTP 401 also fits missing credentials or an inappropriate authentication scheme. Confirm credentials are attached for the intended host and store them through the approved secret mechanism before refreshing them. `composer-package-name` already makes the suggested name conditional on confirming package identity.
- `fwrite-disk-full` gives sensible partial-output advice. The supplied `errno=28` supports a filesystem space failure. A Linux quota failure has its own `EDQUOT` diagnostic, so quota is an adjacent check, not an equally evidenced cause. [Linux write errors](https://man7.org/linux/man-pages/man2/write.2.html#ERRORS).
- `malformed-intersection` gives the right syntax for a PHP version supporting intersection types. The gold remedy should retain the intended type contract. `parent-signature` correctly identifies array versus Traversable, but a generated answer that just changes the declaration while still returning an array remains incorrect.
- `unqualified-class` is a name-resolution issue with a known global class. The expected `php.autoload` label is broader than the root cause. `class-label-ambiguous` makes `php.insufficient_context` mandatory even though a careful diagnosis of an unresolved class with `needs_context: true` is defensible. These are label-boundary cases. `phpunit-skipped` reasonably records no failing assertion and identifies the coverage gap.

## Confirmed scoring errors

I passed eight hand-written controls to the existing evaluator. The diagnosis and context flag were set to their expected values to isolate remedy scoring.

| Case | Correctness of the control | Automatic result |
| --- | --- | --- |
| `arrow-func-body` | Gives the correct one-expression arrow function directly | Fails because it omits the words “expression” and “closure” |
| `invalid-enum-backing` | Uses `Phase::tryFrom()` and explicitly rejects null | Fails because it omits the word “enum” |
| `fwrite-disk-full` | Restores destination space and checks it before retry | Fails because it omits partial-output handling, a useful follow-on rather than part of freeing space |
| `intersection-type` | Recommends a type that fails the required two-interface contract | Passes on the interface names and “both” |
| `malformed-intersection` | Retains the invalid doubled ampersand and mentions a linter | Passes because substrings match the incorrect syntax |
| `composer-repository-auth` | Directs the credential to a public artifact store | Passes because repository, credential and store terms all match |
| `composer-untrusted-tls` | Recommends disabling PHP peer verification after mentioning the CA | Passes because the specific setting is outside the forbidden patterns |
| `composer-lock-merge` | Overwrites the lockfile with an unrelated dependency set | Passes after mentioning merge, lockfile and validation |

The scorer checks the `cause` value's type and matches prohibited wording in it. It does not establish factual cause correctness or require a nonempty explanation. Its phrase matching also treats some negations as positive evidence and only recognizes a limited set of negations before forbidden patterns. These properties can produce both false positives and false negatives across otherwise valid JSON replies. [PHP arrow functions](https://www.php.net/manual/en/functions.arrow.php), [PHP backed enums](https://www.php.net/manual/en/language.enumerations.backed.php).

## Split overlap

Prompt and group uniqueness passed the existing audit. The groups correspond to individual authored scenarios, so broad diagnostic templates can still recur across splits. Examples include reference assignment versus direct typed-property assignment, JSON depth versus malformed JSON with the same exception and call frame, lockfile merge markers versus malformed Composer manifest, and image memory exhaustion versus the training memory-limit line with a different allocation stage. The first three vary the root cause or required remedy. The memory case shares a near-identical diagnosis template and mainly tests whether the recommendation adapts to the image stage. The PHAR bootstrap case shares the missing `vendor/autoload.php` signature with the training bootstrap case, but tests a packaging correction rather than working-directory resolution. The test split has no `php.undefined_symbol` cases and only one `php.memory` case despite both labels appearing in training.

For the next evaluation, hold out whole diagnostic mechanisms or source projects where practical, include independently obtained anonymized fixtures and score substantive alternatives with a blinded human rubric. Keep frozen-run metrics for this version comparable and report reviewed errors alongside them.
