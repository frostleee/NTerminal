# PHP diagnostic corpus

The frozen PHP corpus contains 66 training examples, 16 validation examples and 32 test examples. Training covers 12 diagnosis IDs, and every diagnosis ID in validation and test has training support. The 32 evaluation rubrics follow the test order and use the same IDs and groups.

`train.psv`, `valid.psv` and `test.psv` are original synthetic scenarios. They cover type and signature errors, parsing, name resolution, autoloading, extensions, Composer, runtime exceptions, memory, files, configuration, successful output and ambiguous failures. `prepare.py` renders the four JSONL files using the Python standard library.

```sh
python3 Tools/LLMTraining/specialists/php/prepare.py
```

Each chat row has a stable `id` and `group` and a `messages` array with system, user and assistant turns. The user turn contains a command and diagnostic text. The English assistant turn is a JSON object containing `diagnosis_id`, `cause`, `solution` and `needs_context`. Each test rubric specifies the expected diagnosis and context flag, groups of alternative solution terms and prohibited answer patterns. The generator verifies group and prompt uniqueness, including a path/line normalization check, and checks that each reference solution passes its own rubric.

The splits contain separate scenario groups, with shared high-level diagnosis classes. This is a synthetic regression benchmark with limited coverage of actual deployments, PHP versions and independently collected failures. The automatic rubric checks terms and flags. Advice still needs semantic review to verify whether it would solve the problem. The corpus provides no evidence of 99% real-world accuracy.

The three authored broken/fixed pairs in `fixtures/` cover intersection types, arrow function syntax and invalid enum values. PHP 8.4.26 CLI started successfully in the existing `php:8.4-cli` image with networking disabled. The specialist initially encountered a Docker socket permission restriction. The coordinator reran `verify_fixtures.py` with the required local Docker access: all three broken/fixed pairs passed on PHP 8.4.26, with network disabled and the container filesystem read-only.

PHP and Composer manuals informed the examples. The corpus uses authored diagnostics for fictional projects and excludes user logs. [PHP TypeError](https://www.php.net/manual/en/class.typeerror.php), [PHP type declarations](https://www.php.net/manual/en/language.types.declarations.php), [PHP ParseError](https://www.php.net/manual/en/class.parseerror.php), [PHP configuration](https://www.php.net/manual/en/configuration.file.php), [Composer autoloading](https://getcomposer.org/doc/04-schema.md#autoload), [Composer platform checks](https://getcomposer.org/doc/03-cli.md#check-platform-reqs).
