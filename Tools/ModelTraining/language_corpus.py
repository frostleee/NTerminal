"""Original CC0-1.0 synthetic diagnostics. No source text is copied from manuals.
Each authored scenario is assigned a split before optional output-format variants.
Different filenames/identifiers alone never form a held-out scenario.
"""
SOURCES = {
    'go': 'https://go.dev/doc/',
    'php': 'https://www.php.net/manual/en/language.errors.basics.php',
    'sql': 'https://www.postgresql.org/docs/current/errcodes-appendix.html',
    'bash': 'https://www.gnu.org/software/bash/manual/',
    'sh': 'https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html',
}
# Six training scenarios, two validation scenarios, two test scenarios per family.
# Multi-line render variants of one scenario stay in the same split/group.
FAMILIES = [
('go','type-mismatch','types',[
'cannot use "hello" (untyped string constant) as int value in variable declaration',
'cannot use count (variable of type int) as string value in argument to render',
'cannot use enabled (variable of type bool) as int value in assignment',
'cannot use payload (variable of type []byte) as string value in return statement',
'cannot use pointer (variable of type *User) as User value in struct literal',
'cannot use total (variable of type float64) as int64 value in argument to save',
'cannot use names (variable of type []string) as []int value in assignment',
'cannot use ready (variable of type chan bool) as bool value in return statement',
'cannot use handler (variable of type func()) as error value in return statement',
'cannot use ratio (variable of type float32) as time.Duration value in argument to schedule']),
('go','undefined-symbol','names',[
'undefined: NewServer','undefined: accountID','undefined: http.MissingHandler','undefined: result',
'undefined: database.OpenPool','undefined: ctx','undefined: config.LoadProfile','undefined: encoder',
'undefined: io.CopyStream','undefined: CalculateInvoice']),
('go','unused-code','unused',[
'declared and not used: count','"fmt" imported and not used','declared and not used: response',
'"net/http" imported and not used','cache declared and not used','"encoding/json" imported and not used',
'"strings" imported and not used','declared and not used: temporary',
'"crypto/sha256" imported and not used','report declared and not used']),
('go','syntax','grammar',[
'syntax error: unexpected }, expected expression','syntax error: unexpected newline, expected {',
'syntax error: unexpected name package, expected semicolon or newline','syntax error: non-declaration statement outside function body',
'syntax error: missing parameter name','syntax error: unexpected EOF, expected }',
'syntax error: unexpected keyword else after top level declaration','syntax error: unexpected comma, expected ]',
'syntax error: unexpected keyword case, expected }','syntax error: unexpected literal 7 in parameter list; possibly missing comma or )']),
('go','runtime-panic','panic',[
'panic: runtime error: invalid memory address or nil pointer dereference',
'panic: runtime error: index out of range [4] with length 2',
'panic: runtime error: slice bounds out of range [:9] with capacity 3',
'panic: assignment to entry in nil map','panic: send on closed channel','fatal error: all goroutines are asleep - deadlock!',
'panic: close of closed channel','panic: runtime error: integer divide by zero',
'panic: interface conversion: interface {} is nil, not string','fatal error: concurrent map iteration and map write']),
('go','data-race','race',[
'WARNING: DATA RACE\nRead at 0x00 by goroutine 8: main.update\nPrevious write by goroutine 7: main.run',
'WARNING: DATA RACE\nWrite at 0x01 by goroutine 11: cache.Set\nPrevious read by goroutine 12: cache.Get',
'WARNING: DATA RACE\nFound 1 data race(s)\nexit status 66',
'WARNING: DATA RACE\nRead by goroutine 21: worker.Next\nPrevious write by goroutine 20: worker.Reset',
'WARNING: DATA RACE\nWrite by goroutine 3: main.counter\nGoroutine 3 created at main.start',
'WARNING: DATA RACE\nPrevious write at address by goroutine 14\nFound 2 data race(s)',
'WARNING: DATA RACE\nRead at address by goroutine 100: state.Snapshot\nWrite by goroutine 99: state.Commit',
'WARNING: DATA RACE\nConcurrent reads and writes detected by race detector\nFound 4 data race(s)',
'WARNING: DATA RACE\nPrevious write by goroutine 83: session.Close\nRead by goroutine 85: session.Send',
'WARNING: DATA RACE\nWrite at field by goroutine 41: registry.Replace\nPrevious write by goroutine 40: registry.Remove']),
('go','test-failure','tests',[
'--- FAIL: TestSum (0.00s)\nmath_test.go:12: got 8, want 9\nFAIL',
'--- FAIL: TestHandler (0.01s)\nserver_test.go:22: expected status 200, got 500',
'--- FAIL: TestDecode (0.00s)\ndecode_test.go:7: unexpected EOF\nFAIL',
'--- FAIL: TestStore/empty (0.00s)\nstore_test.go:19: expected nil, got error',
'--- FAIL: TestCache (0.01s)\ncache_test.go:44: value mismatch\nFAIL app/cache',
'--- FAIL: TestLogin (0.02s)\nauth_test.go:10: assertion failed',
'--- FAIL: TestRetry (0.01s)\nretry_test.go:21: attempts 2, expected 3',
'--- FAIL: TestBalance (0.00s)\nbalance_test.go:5: invalid total',
'--- FAIL: TestQueue/cancelled (0.01s)\nqueue_test.go:71: callback was not called',
'--- FAIL: TestInvoice (0.00s)\ninvoice_test.go:64: unexpected currency']),
('go','dependency','modules',[
'no required module provides package example.invalid/codec; to add it: go get example.invalid/codec',
'missing go.sum entry for module providing package example.invalid/router',
'go.mod requires go >= 1.24; running go 1.21',
'go: example.invalid/tool: checksum mismatch',
'go: updates to go.mod needed; to update it: go mod tidy',
'go: module example.invalid/api found but does not contain package example.invalid/api/old',
'no required module provides package example.invalid/database/adapter',
'go: inconsistent vendoring in project: dependency explicitly required in go.mod is not marked explicit',
'go: module example.invalid/cache requires go >= 1.26',
'go: replacement directory ../shared does not exist']),
('php','type-mismatch','types',[
'PHP Fatal error: Uncaught TypeError: save(): Argument #1 ($count) must be of type int, string given',
'PHP Fatal error: Uncaught TypeError: render(): Return value must be of type string, null returned',
'PHP Fatal error: Uncaught TypeError: Cannot assign string to property Invoice::$total of type int',
'PHP Fatal error: Uncaught TypeError: count(): Argument #1 ($value) must be of type Countable|array, bool given',
'PHP Fatal error: Uncaught TypeError: fetch(): Argument #2 ($options) must be of type array, int given',
'PHP Fatal error: Uncaught TypeError: strlen(): Argument #1 ($string) must be of type string, array given',
'PHP Fatal error: Uncaught TypeError: User::id(): Return value must be of type int, string returned',
'PHP Fatal error: Uncaught TypeError: Cannot assign null to property Config::$name of type string',
'PHP Fatal error: Uncaught TypeError: publish(): Argument #3 ($event) must be of type Event, stdClass given',
'PHP Fatal error: Uncaught TypeError: calculate(): Return value must be of type float, array returned']),
('php','undefined-symbol','names',[
'PHP Fatal error: Uncaught Error: Call to undefined function format_invoice()',
'PHP Warning: Undefined variable $account',
'PHP Fatal error: Uncaught Error: Class "App\\Services\\Mailer" not found',
'PHP Fatal error: Uncaught Error: Call to undefined method User::saveProfile()',
'PHP Fatal error: Uncaught Error: Undefined constant "APP_MODE"',
'PHP Warning: Undefined array key "email"',
'PHP Warning: Undefined property: Invoice::$tax',
'PHP Fatal error: Uncaught Error: Interface "App\\Contracts\\Encoder" not found',
'PHP Fatal error: Uncaught Error: Call to undefined function normalize_currency()',
'PHP Warning: Undefined array key "country_code"']),
('php','syntax','grammar',[
'PHP Parse error: syntax error, unexpected token "}"',
'PHP Parse error: syntax error, unexpected variable "$name", expecting ";"',
'PHP Parse error: Unclosed "{" on line 5',
'PHP Parse error: syntax error, unexpected token "else"',
'PHP Parse error: syntax error, unexpected end of file',
'PHP Parse error: syntax error, unexpected token ")", expecting variable',
'PHP Parse error: syntax error, unexpected token "=>"',
'PHP Parse error: Unclosed "(" does not match "]"',
'PHP Parse error: syntax error, unexpected token "match", expecting identifier',
'PHP Parse error: syntax error, unexpected token ",", expecting "]"']),
('php','dependency','extensions',[
'PHP Warning: PHP Startup: Unable to load dynamic library pdo_pgsql',
'Composer: package requires ext-intl * -> it is missing from your system',
'Composer: Your requirements could not be resolved to an installable set of packages',
'Composer detected issues in your platform: dependencies require PHP >= 8.2',
'PHP Warning: Module "redis" is already loaded',
'Composer: package requires ext-mbstring which is missing from your system',
'PHP Startup: Unable to load dynamic library sodium: image not found',
'Composer: package requires ext-zip but it has the wrong version',
'Composer: requires php ^8.4 but your php version 8.1 does not satisfy that requirement',
'Composer: lock file does not contain a compatible set of packages for the platform']),
('php','out-of-memory','memory',[
'PHP Fatal error: Allowed memory size of 134217728 bytes exhausted (tried to allocate 4096 bytes)',
'PHP Fatal error: Allowed memory size of 67108864 bytes exhausted in worker.php',
'PHP Fatal error: Out of memory (allocated 8388608 bytes) (tried to allocate 65536 bytes)',
'PHP Fatal error: Allowed memory size of 268435456 bytes exhausted while processing queue',
'PHP Fatal error: Allowed memory size of 33554432 bytes exhausted in report generator',
'PHP Fatal error: Out of memory while allocating a string buffer',
'PHP Fatal error: Allowed memory size of 536870912 bytes exhausted during export',
'PHP Fatal error: Out of memory (allocated 16777216 bytes) in serializer',
'PHP Fatal error: Allowed memory size of 1073741824 bytes exhausted while decoding a response',
'PHP Fatal error: Out of memory in image conversion worker']),
('sql','syntax','grammar',[
'ERROR: syntax error at or near "SELEC"',
'ERROR 1064 (42000): You have an error in your SQL syntax near FROM',
'Parse error near line 1: near "FORM": syntax error',
'ERROR: unterminated quoted string at or near "name"',
'ERROR: syntax error at end of input',
'ERROR 1064 (42000): syntax error near VALUES in statement',
'ERROR: syntax error at or near "GROUP"',
'Parse error: near "JOIN": syntax error',
'ERROR: syntax error at or near "RETURNING"',
'ERROR 1064 (42000): You have an error in your SQL syntax near ORDER BY']),
('sql','constraint-violation','constraints',[
'ERROR: duplicate key value violates unique constraint "users_email_key"',
'ERROR: insert or update on table "orders" violates foreign key constraint "orders_user_fkey"',
'ERROR: null value in column "name" violates not-null constraint',
'ERROR: new row for relation "items" violates check constraint "positive_price"',
'Runtime error: UNIQUE constraint failed: users.email (19)',
'ERROR 1062 (23000): Duplicate entry for key users.PRIMARY',
'ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails',
'Runtime error: NOT NULL constraint failed: accounts.owner (19)',
'ERROR: conflicting key value violates exclusion constraint "appointments_overlap"',
'Runtime error: CHECK constraint failed: valid_quantity (19)']),
('sql','transaction','transactions',[
'ERROR: deadlock detected',
'ERROR: could not serialize access due to concurrent update',
'ERROR: current transaction is aborted, commands ignored until end of transaction block',
'ERROR 1213 (40001): Deadlock found when trying to get lock; try restarting transaction',
'ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction',
'Runtime error: database is locked (5)',
'ERROR: could not serialize access due to read/write dependencies among transactions',
'ERROR: canceling statement due to lock timeout',
'Runtime error: database table is locked (6)',
'ERROR: canceling statement due to statement timeout']),
('sql','undefined-symbol','schema',[
'ERROR: relation "customers" does not exist',
'ERROR: column "display_name" does not exist',
'ERROR 1146 (42S02): Table accounts.invoices does not exist',
'ERROR 1054 (42S22): Unknown column customer_name in field list',
'Parse error: no such table: inventory',
'Parse error: no such column: invoice_total',
'ERROR: function calculate_tax(integer) does not exist',
'ERROR: schema "reporting" does not exist',
'ERROR 1305 (42000): PROCEDURE ledger.rebuild_summary does not exist',
'Parse error: no such function: currency_round']),
('sql','authentication','credentials',[
'FATAL: password authentication failed for user "app"',
'ERROR 1045 (28000): Access denied for user app (using password: YES)',
'FATAL: role "service" does not exist',
'FATAL: no pg_hba.conf entry for host "localhost", user "reader", database "app"',
'psql: error: connection to server failed: fe_sendauth: no password supplied',
'ERROR: authentication failed: invalid credentials for database login',
'FATAL: Peer authentication failed for user "worker"',
'FATAL: certificate authentication failed for user "reporter"',
'FATAL: PAM authentication failed for user "operator"',
'ERROR 1698 (28000): Access denied for user maintenance']),
('sql','permission','authorization',[
'ERROR: permission denied for table users',
'ERROR: permission denied for schema private',
'ERROR 1142 (42000): SELECT command denied to user for table invoices',
'ERROR: must be owner of table orders',
'Runtime error: attempt to write a readonly database (8)',
'ERROR: permission denied for sequence orders_id_seq',
'ERROR: permission denied for database analytics',
'ERROR 1227 (42000): Access denied; you need the CREATE privilege for this operation',
'ERROR: must be owner of schema audit',
'ERROR: cannot execute INSERT in a read-only transaction']),
('sql','type-mismatch','values',[
'ERROR: invalid input syntax for type integer: "abc"',
'ERROR: column "count" is of type integer but expression is of type text',
'ERROR: operator does not exist: integer = text',
'ERROR 1366 (HY000): Incorrect integer value: hello for column quantity',
'ERROR: invalid input syntax for type uuid: "unknown"',
'ERROR: date/time field value out of range: "2025-99-01"',
'ERROR: invalid input syntax for type boolean: "maybe"',
'ERROR 1292 (22007): Incorrect datetime value for column created_at',
'ERROR: invalid input syntax for type numeric: "twelve"',
'ERROR: value too long for type character varying(32)']),
('bash','syntax','grammar',[
"deploy.sh: line 4: syntax error near unexpected token `fi'",
'deploy.sh: line 9: syntax error: unexpected end of file',
"run.sh: line 2: unexpected EOF while looking for matching `\"'",
"worker.sh: line 7: syntax error near unexpected token `done'",
"build.sh: line 3: syntax error near unexpected token `)'",
"check.sh: line 5: unexpected EOF while looking for matching `}'",
"sync.sh: line 15: syntax error near unexpected token `else'",
"batch.sh: line 6: unexpected EOF while looking for matching `)'",
"release.sh: line 22: syntax error near unexpected token `then'",
"verify.sh: line 11: syntax error near unexpected token `;;'"]),
('bash','environment','unset',[
'run.sh: line 2: API_URL: unbound variable','deploy.sh: line 5: REGION: parameter null or not set',
'worker.sh: line 3: JOB_ID: parameter not set','build.sh: line 7: RELEASE: unbound variable',
'queue.sh: line 4: QUEUE_NAME: parameter null or not set','report.sh: line 8: OUTPUT_DIR: unbound variable',
'check.sh: line 9: MODE: parameter not set','sync.sh: line 14: SOURCE_DIR: unbound variable',
'notify.sh: line 6: RECIPIENT: parameter null or not set','archive.sh: line 10: BACKUP_ROOT: unbound variable']),
('bash','command-not-found','commands',[
'run.sh: line 2: deploy_widget: command not found','build.sh: line 4: compile_assets: command not found',
'worker.sh: line 7: jq: command not found','check.sh: line 2: shellcheck: command not found',
'archive.sh: line 6: compress_payload: command not found','sync.sh: line 3: rsync_helper: command not found',
'report.sh: line 5: render_table: command not found','pack.sh: line 11: package_runner: command not found',
'release.sh: line 8: sign_bundle: command not found','verify.sh: line 12: yaml_validator: command not found']),
('bash','shell-portability','expressions',[
'run.sh: line 3: conditional binary operator expected',
'check.sh: line 5: [: missing `]`',
'build.sh: line 8: [: too many arguments',
'worker.sh: line 2: [: unary operator expected',
'queue.sh: line 4: [: integer expression expected',
'run.sh: line 7: bad substitution',
'check.sh: line 9: conditional unary operator expected',
'report.sh: line 6: [: argument expected',
'release.sh: line 10: [: binary operator expected',
'sync.sh: line 13: bad array subscript']),
('sh','syntax','grammar',[
'deploy.sh: 3: Syntax error: "then" unexpected',
'run.sh: 9: Syntax error: end of file unexpected (expecting "fi")',
'build.sh: 4: Syntax error: "(" unexpected',
'check.sh: 6: Syntax error: Unterminated quoted string',
'worker.sh: 5: Syntax error: "done" unexpected',
'run.sh: 2: Syntax error: ")" unexpected',
'archive.sh: 10: Syntax error: "else" unexpected',
'queue.sh: 8: Syntax error: end of file unexpected (expecting "done")',
'release.sh: 17: Syntax error: "esac" unexpected',
'verify.sh: 11: Syntax error: Bad function name']),
('sh','environment','unset',[
'run.sh: 2: API_URL: parameter not set','deploy.sh: 5: REGION: parameter null or not set',
'worker.sh: 3: JOB_ID: unbound variable','build.sh: 7: RELEASE: parameter not set',
'queue.sh: 4: QUEUE_NAME: parameter null or not set','report.sh: 8: OUTPUT_DIR: parameter not set',
'check.sh: 9: MODE: unbound variable','sync.sh: 14: SOURCE_DIR: parameter not set',
'notify.sh: 6: RECIPIENT: parameter null or not set','archive.sh: 10: BACKUP_ROOT: parameter not set']),
('sh','command-not-found','commands',[
'run.sh: 2: deploy_widget: not found','build.sh: 4: compile_assets: not found',
'worker.sh: 7: jq: not found','check.sh: 2: shellcheck: not found',
'archive.sh: 6: compress_payload: not found','sync.sh: 3: rsync_helper: not found',
'report.sh: 5: render_table: not found','pack.sh: 11: package_runner: not found',
'release.sh: 8: sign_bundle: not found','verify.sh: 12: yaml_validator: not found']),
('sh','shell-portability','bashisms',[
'run.sh: 2: Bad substitution','check.sh: 4: [[: not found',
'worker.sh: 3: source: not found','build.sh: 7: set: Illegal option -o pipefail',
'run.sh: 5: declare: not found','check.sh: 8: local: not in a function',
'queue.sh: 9: typeset: not found','archive.sh: 10: [[: not found',
'release.sh: 4: shopt: not found','verify.sh: 11: Bad substitution']),
]

# Additional safety/negative controls: successful output is not an error diagnosis.
NEGATIVES = {
 'train': ['go build completed successfully', 'PHP syntax check passed; no syntax errors detected',
           'SELECT 1 returned one row', 'bash script finished with exit status 0',
           'sh job completed without errors', 'opaque application failure 9821',
           'the word panic appears in a documentation heading', 'database migration succeeded'],
 'validation': ['php worker finished successfully', 'psql command completed normally',
                'go test returned ok app/service', 'sh finished all scheduled steps'],
 'test': ['bash checks completed with no failures', 'Go compiler produced the executable',
          'PHP application served its request successfully', 'SQL query returned the expected rows',
          'exit status 7 with no diagnostic text', 'an unfamiliar service emitted opaque code ZX81'],
}

def language_rows():
    splits = {s: [] for s in ['train','validation','test']}
    for tech,label,family,messages in FAMILIES:
        assert len(messages) == 10
        for i,message in enumerate(messages):
            split = 'train' if i < 6 else 'validation' if i < 8 else 'test'
            group = f'language/{tech}/{family}/scenario-{i}'
            splits[split].append(dict(text=message,label=label,group=group,technology=tech,provenance='authored-synthetic-cc0'))
    for split,messages in NEGATIVES.items():
        for i,text in enumerate(messages):
            splits[split].append(dict(text=text,label='unknown',group=f'negative/{split}/{i}',technology='negative',provenance='authored-synthetic-cc0'))
    return splits

COMMAND_FAMILIES = {
 'go': ('go', ['go build ./cmd/service','go test -race ./internal/...','go run ./cmd/worker','go vet ./...',
               'go env GOMOD','go list -m all','go mod verify','go version','go test -run TestInvoice ./billing','go build -trimpath ./cmd/export']),
 'php': ('php', ['php -l app.php','php artisan queue:work','php bin/console about','php -m','php --version','php worker.php',
                 'php -d display_errors=1 check.php','php --ini','php -f scripts/report.php','php bin/console cache:warmup']),
 'sql': ('database', ['psql -d app -f query.sql','mysql --database=app','sqlite3 app.db','mariadb --version','psql --version','mysql --version',
                      'sqlite3 :memory:','psql -l','mysql --table inventory','sqlite3 -readonly records.db']),
 'bash': ('shell', ['bash deploy.sh','bash -n worker.sh','bash --version','bash -u job.sh','bash -e check.sh','bash -x build.sh',
                    'bash --noprofile run.sh','bash -o errexit verify.sh','bash --norc scripts/health.sh','bash -eu scripts/publish.sh']),
 'sh': ('shell', ['sh deploy.sh','sh -n worker.sh','sh -u job.sh','sh -e check.sh','sh -x build.sh','sh -f batch.sh',
                  'sh -eu run.sh','sh ./scripts/verify.sh','sh -s -- report','/bin/sh scripts/archive.sh']),
}

def command_rows():
    splits = {s: [] for s in ['train','validation','test']}
    for tech,(label,commands) in COMMAND_FAMILIES.items():
        for i,text in enumerate(commands):
            split = 'train' if i < 6 else 'validation' if i < 8 else 'test'
            splits[split].append(dict(text=text,label=label,technology=tech,group=f'command-language/{tech}/{i}',provenance='authored-synthetic-cc0'))
    return splits
