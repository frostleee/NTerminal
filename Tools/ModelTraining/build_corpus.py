"""Authored synthetic fixtures, CC0-1.0. No collected terminal/user data."""
import json
from language_corpus import language_rows, command_rows
from dataset_audit import group_splits
from language_knowledge import extend_knowledge
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
# Rows are individually specified failure modes, not permutations of a template.
GROUPS = {
'git': ('https://git-scm.com/docs', [
('git-conflict','Merge conflict','CONFLICT (content): Merge conflict','Overlapping changes need a manual merge.','git status','Resolve the conflict in an editor, stage only reviewed files, then continue the merge.'),
('authentication','SSH key rejected','Permission denied (publickey)','The server rejected the offered SSH identity.','git remote -v','Check the remote account and registered public key; never paste a private key.'),
('authentication','HTTPS authentication failed','Authentication failed for','The HTTPS credentials are invalid or expired.','git remote -v','Refresh credentials through the approved credential helper.'),
('file-not-found','Outside a repository','not a git repository','The current directory has no Git repository ancestor.','pwd','Navigate to the intended checkout.'),
('dependency','Push rejected','non-fast-forward','The upstream branch contains commits missing locally.','git status','Fetch and review upstream changes before deciding how to integrate them.'),
('git-conflict','Unmerged index','you need to resolve your current index first','An earlier merge or rebase is unfinished.','git status','Resolve pending conflicts or explicitly abort the in-progress operation.'),
('git-conflict','Local changes would be overwritten','local changes would be overwritten','The working tree contains changes that switching would overwrite.','git diff','Commit or deliberately stash reviewed changes first.'),
('file-not-found','Unknown Git revision','unknown revision or path','The revision or path does not exist locally.','git log -5 --oneline','Check spelling and available branches.'),
('permission','Git lock unavailable','Unable to create|index.lock','Git cannot obtain its index lock.','git status','Check running Git processes and permissions before removing any stale lock.'),
('authentication','Commit identity missing','unable to auto-detect email address','No commit identity is configured.','git config --get user.email','Set an appropriate repository-local identity.'),
('dependency','No upstream branch','has no upstream branch','The local branch has no tracking branch.','git branch -vv','Select the intended upstream explicitly.'),
('connection-refused','Git remote unreachable','unable to access','The remote is unavailable or the network is misconfigured.','git remote -v','Check the remote URL, VPN and service status.'),
('permission','Dubious ownership','detected dubious ownership','Git distrusts the repository owner.','ls -ld .','Verify ownership before adding a specific safe.directory exception.'),
('git-conflict','Rebase in progress','rebase-merge directory','A previous rebase is still active.','git status','Finish or explicitly abort the previous rebase.'),
('file-not-found','Pathspec did not match','pathspec|did not match any file','The requested file or branch does not match tracked state.','git ls-files','Check exact capitalization and spelling.')]),
'docker': ('https://docs.docker.com/reference/cli/docker/', [
('port-in-use','Container port conflict','port is already allocated|Bind for|address already in use','A published host port is occupied.','docker ps','Inspect the listener and choose a free host port in Compose configuration.'),
('connection-refused','Docker daemon unavailable','Cannot connect to the Docker daemon','The container daemon is stopped or the selected context is unavailable.','docker context ls','Start the selected runtime or switch to the intended context.'),
('permission','Docker socket permission','permission denied while trying to connect','The current user cannot access the runtime socket.','docker context ls','Check runtime installation and socket ownership; avoid chmod 777.'),
('file-not-found','Compose file missing','no configuration file provided','Compose cannot find a configuration file here.','pwd','Run from the project root or supply the known Compose file path.'),
('dependency','Docker image missing','pull access denied|manifest unknown','The image reference is absent or private.','docker images','Verify the image tag, registry and account access.'),
('out-of-memory','Container killed','OOMKilled|exited with code 137','The container may have exceeded its memory allocation.','docker stats --no-stream','Inspect memory limits and application memory usage.'),
('dependency','Docker build context file absent','failed to calculate checksum|COPY failed','A COPY source is missing from the build context.','ls -la','Review the build context and .dockerignore.'),
('network-dns','Registry DNS failure','lookup registry|no such host','The registry hostname cannot be resolved.','docker info','Check DNS and proxy settings for the runtime.'),
('dependency','Container name occupied','container name|is already in use','A container already uses this name.','docker ps -a','Inspect the existing container before deciding to rename or remove it.'),
('dependency','Unsupported image architecture','no matching manifest','The image has no matching platform variant.','docker version','Choose an arm64 image or explicitly review emulation requirements.'),
('permission','Bind mount denied','Mounts denied|is not shared from the host','The runtime cannot access the bind mount directory.','docker context show','Allow only the required project directory in runtime sharing settings.'),
('compilation','Docker build command failed','failed to solve|did not complete successfully','A build stage exited unsuccessfully.','docker version','Inspect the first failing build command and reproduce it in the project environment.'),
('dependency','No space in Docker runtime','no space left on device','The runtime disk or host disk is full.','docker system df','Review disk use; remove only explicitly selected unused data.'),
('authentication','Registry authentication required','unauthorized: authentication required','The registry requires valid credentials.','docker context show','Authenticate interactively to the intended registry.'),
('dependency','Compose service missing','no such service','The service name is absent from this Compose project.','docker compose config --services','Use a service listed in the active configuration.')]),
'kubernetes': ('https://kubernetes.io/docs/reference/kubectl/', [
('connection-refused','Cluster connection refused','connection to the server|was refused','The API server endpoint is unavailable.','kubectl config current-context','Check the intended cluster and VPN.'),
('authentication','Cluster credentials expired','You must be logged in|Unauthorized','The API rejected the current credentials.','kubectl config current-context','Refresh credentials through the cluster provider.'),
('permission','Kubernetes RBAC denied','Forbidden|cannot list resource','The identity lacks the requested permission.','kubectl auth can-i get pods','Ask for a narrowly scoped role in the intended namespace.'),
('dependency','Image pull failure','ImagePullBackOff|ErrImagePull','A pod cannot retrieve its container image.','kubectl get pods','Inspect pod events and verify image reference and pull credentials.'),
('compilation','Crash loop','CrashLoopBackOff','A container repeatedly exits after startup.','kubectl get pods','Read logs for the selected pod, including the previous container instance.'),
('dependency','Pod cannot be scheduled','FailedScheduling|Pending','No node currently satisfies the pod requirements.','kubectl get events --sort-by=.lastTimestamp','Review resource requests, node selectors and capacity.'),
('file-not-found','Cluster resource absent','NotFound|not found','The object is absent from the selected namespace.','kubectl get namespaces','Verify the context, namespace and object name.'),
('syntax','Invalid Kubernetes manifest','error validating|unknown field','The manifest does not match the resource schema.','kubectl version --client','Validate field names and supported API versions.'),
('out-of-memory','Pod memory limit exceeded','OOMKilled','A container exceeded its cgroup memory limit.','kubectl get pods','Review memory usage and resource limits for the affected pod.'),
('dependency','Volume claim pending','FailedMount|unbound immediate PersistentVolumeClaims','A pod cannot obtain its storage.','kubectl get pvc','Review storage class, claim size and volume events.'),
('network-dns','Service name unresolved','Could not resolve host|NXDOMAIN','The in-cluster service hostname cannot be resolved.','kubectl get services','Check namespace-qualified names and cluster DNS health.'),
('port-in-use','Port-forward bind failed','unable to listen on any of the requested ports','The local forwarding port is occupied.','lsof -nP -iTCP -sTCP:LISTEN','Choose an available local forwarding port.')]),
'node': ('https://docs.npmjs.com/', [
('dependency','Peer dependency conflict','ERESOLVE|unable to resolve dependency tree','Package versions have incompatible peer requirements.','{pm} --version','Review peer version ranges and update compatible versions together.'),
('file-not-found','Node module missing','Cannot find module|ERR_MODULE_NOT_FOUND','The referenced module is missing or cannot be resolved.','{pm} --version','Check package.json, lockfile and the selected package manager.'),
('compilation','TypeScript compile failure','TS2322|TS2307|error TS','TypeScript rejected source types or imports.','node --version','Fix the first compiler diagnostic and verify tsconfig.'),
('port-in-use','Node listen address occupied','EADDRINUSE','Another process is listening on the requested address.','lsof -nP -iTCP -sTCP:LISTEN','Inspect the owning process before changing the application port.'),
('permission','Package cache permission','EACCES','The package manager cannot write its cache or target directory.','{pm} --version','Use a user-owned installation and inspect directory ownership.'),
('network-dns','npm registry resolution failure','EAI_AGAIN|ENOTFOUND','The registry hostname cannot be resolved.','{pm} config get registry','Check configured registry, DNS and corporate proxy.'),
('syntax','JavaScript syntax failure','SyntaxError:|Unexpected token','The runtime cannot parse this JavaScript.','node --version','Check the reported line and required runtime version.'),
('out-of-memory','Node heap exhausted','JavaScript heap out of memory|Reached heap limit','The Node process exceeded its heap budget.','node --version','Profile allocations before increasing the heap limit.'),
('dependency','Unsupported Node engine','EBADENGINE|Unsupported engine','A package requires a different Node version.','node --version','Use the project-specified runtime version.'),
('file-not-found','Missing package script','Missing script:|ERR_PNPM_NO_SCRIPT','The requested script is absent from package.json.','{pm} run','Select a listed script or define the intended one.'),
('dependency','Lockfile out of date','ERR_PNPM_OUTDATED_LOCKFILE|npm ci can only install','The manifest and lockfile disagree.','git diff','Update the lockfile with the project package manager and review the diff.'),
('compilation','Native Node addon failed','node-gyp|gyp ERR!','A native addon could not compile.','xcode-select -p','Check the addon support matrix, Python and Xcode command line tools.'),
('authentication','npm registry token rejected','E401|E403','The registry denied authentication or package access.','{pm} config get registry','Renew credentials interactively without pasting tokens into commands.'),
('dependency','Package integrity mismatch','EINTEGRITY','Downloaded content differs from the lockfile integrity.','{pm} config get registry','Verify the registry and lockfile provenance before retrying.')]),
'python': ('https://docs.python.org/3/', [
('file-not-found','Python module missing','ModuleNotFoundError|No module named','The active interpreter cannot import the dependency.','python3 -m pip --version','Use the project virtual environment and declared requirements.'),
('dependency','Python version conflict','Requires-Python|requires a different Python','A dependency does not support this Python version.','python3 --version','Select a supported interpreter for this project.'),
('dependency','pip resolver conflict','ResolutionImpossible|conflicting dependencies','Declared dependency constraints are incompatible.','python3 -m pip check','Review and reconcile the conflicting version ranges.'),
('syntax','Python syntax failure','SyntaxError|IndentationError','The interpreter cannot parse the source.','python3 --version','Fix the indicated syntax or indentation.'),
('permission','Externally managed Python','externally-managed-environment','The system Python is managed by another package manager.','python3 -m pip --version','Create a project virtual environment instead of overriding system protection.'),
('compilation','Wheel build failed','Failed building wheel|Could not build wheels','A source dependency failed to compile.','xcode-select -p','Check compiler availability and wheel support for Python and arm64.'),
('file-not-found','Virtual environment missing','activate: no such file|bad interpreter','The virtual environment was moved, deleted or belongs to another interpreter.','pwd','Recreate the environment from declared project requirements.'),
('permission','Python file access denied','PermissionError','The process cannot access the requested path.','id','Inspect ownership and macOS privacy access for the specific directory.'),
('out-of-memory','Python memory exhausted','MemoryError','The process failed to allocate memory.','vm_stat','Reduce input size or stream processing before increasing resources.'),
('compilation','Python import API mismatch','ImportError: cannot import name','Installed package APIs differ from the code expectations.','python3 -m pip check','Compare the installed dependency versions against project constraints.'),
('connection-refused','Python requests connection failed','ConnectionError|Max retries exceeded','The destination endpoint is unavailable.','lsof -nP -iTCP -sTCP:LISTEN','Confirm service host, port and network reachability.'),
('environment','Python environment variable missing','KeyError:|environment variable','A required setting is absent.','pwd','Consult project documentation; never display all environment variables.')]),
'go': ('https://go.dev/doc/', [
('dependency','Go module missing','no required module provides package','The imported package is absent from the module graph.','go env GOMOD','Check the module root and declared dependency.'),
('dependency','Go checksum mismatch','checksum mismatch|missing go.sum entry','Downloaded module content or checksums do not match.','git diff -- go.mod go.sum','Verify module provenance before updating checksums.'),
('compilation','Go type error','cannot use|undefined:','The compiler found a type error or unknown symbol.','go version','Fix the first compiler diagnostic in the current module.'),
('syntax','Go syntax error','syntax error:|expected declaration','The Go source is syntactically invalid.','go version','Fix the reported source location before rebuilding.'),
('dependency','Go toolchain too old','requires go >=|go.mod requires','The module requires a newer Go toolchain.','go version','Install the project-required supported Go version.'),
('network-dns','Go proxy unreachable','proxy.golang.org|no such host','The module proxy is unreachable.','go env GOPROXY','Check DNS, proxy configuration and private module settings.'),
('dependency','Go module root absent','go.mod file not found','The current directory is outside a Go module.','pwd','Navigate to the module root.'),
('compilation','Go test failure','--- FAIL:|FAIL\t','A Go test assertion or setup failed.','go version','Inspect the first failing test and its fixture requirements.'),
('authentication','Private Go module access','terminal prompts disabled|could not read Username','Git cannot authenticate a private dependency fetch.','go env GOPRIVATE','Configure approved Git authentication and private module patterns.'),
('compilation','CGO compiler missing','C compiler|cgo:','The C toolchain is missing or incompatible.','xcode-select -p','Install/select the intended Xcode tools for this architecture.')]),
'rust': ('https://doc.rust-lang.org/cargo/', [
('compilation','Rust borrow checker error','E0502|E0499|cannot borrow','The borrow rules disallow these overlapping accesses.','rustc --version','Review the lifetime and ownership of the referenced values.'),
('compilation','Rust unresolved symbol','E0432|E0433|unresolved import','An import or crate name is not resolved.','cargo --version','Check module declarations, features and Cargo.toml.'),
('dependency','Cargo version selection failed','failed to select a version','Crate constraints cannot be satisfied together.','cargo --version','Review dependency versions and feature constraints.'),
('compilation','Rust linker failed','linking with|linker|ld:','A native library or linker invocation failed.','xcode-select -p','Inspect the first missing native symbol or library.'),
('compilation','Rust mismatched types','E0308|mismatched types','An expression has a different type than expected.','rustc --version','Resolve the indicated expected and found types.'),
('file-not-found','Cargo manifest missing','could not find Cargo.toml','The directory is outside a Cargo project.','pwd','Run Cargo from the intended project root.'),
('dependency','Rust toolchain unsupported','rustc is not supported|requires rustc','The crate needs a different compiler version.','rustc --version','Select the project toolchain and supported minimum Rust version.'),
('network-dns','Cargo registry unreachable','failed to download|Could not resolve host','Cargo cannot reach its registry.','cargo --version','Check registry availability, DNS and proxy configuration.'),
('compilation','Rust test panic','test result: FAILED|panicked at','A test or application panicked.','rustc --version','Inspect the panic location and reproduce with the relevant test.'),
('permission','Cargo cache lock','Blocking waiting for file lock','Another Cargo process is using shared state.','ps -ax','Wait for the owning process; do not delete active lock files.')]),
'system': ('https://support.apple.com/guide/terminal/welcome/mac', [
('permission','Executable access denied','permission denied','The user lacks permission to access a path or execute a file.','ls -ld .','Inspect ownership and the exact required permission; avoid broad recursive chmod.'),
('command-not-found','Command unavailable','command not found','The executable is absent from PATH or not installed.','which zsh','Verify the command spelling and install through a trusted package manager.'),
('file-not-found','Path missing','No such file or directory','A path does not exist in the current environment.','pwd','Verify the path and current directory.'),
('port-in-use','Listener port occupied','Address already in use|EADDRINUSE','A process already owns this listening address.','lsof -nP -iTCP -sTCP:LISTEN','Inspect the process; choose another port or stop it explicitly.'),
('connection-refused','Service connection refused','Connection refused','No service accepts connections at the specified endpoint.','lsof -nP -iTCP -sTCP:LISTEN','Verify the service is started and listening on the intended interface.'),
('network-dns','DNS resolution failed','Could not resolve host|Name or service not known|nodename nor servname','The hostname could not be resolved.','scutil --dns','Check hostname spelling, DNS servers and VPN configuration.'),
('out-of-memory','Process memory pressure','Cannot allocate memory|out of memory','The process or system cannot satisfy memory allocation.','vm_stat','Review active workloads and reduce memory consumption.'),
('dependency','Host disk full','No space left on device','The destination filesystem has no free capacity.','df -h','Review large files and remove only confirmed disposable data.'),
('environment','Required setting missing','variable is not set|Missing environment variable','A required environment setting was not supplied.','pwd','Use project documentation to identify the required variable without printing secrets.'),
('syntax','Shell syntax error','parse error|syntax error near','The shell cannot parse the command.','which zsh','Review quoting and shell-specific syntax.'),
('permission','macOS privacy access denied','Operation not permitted','macOS privacy controls or filesystem flags blocked this operation.','id','Grant only required directory access after verifying the executable.'),
('database','Database unavailable','could not connect to server|ECONNREFUSED|database connection','The configured database endpoint is unavailable.','lsof -nP -iTCP -sTCP:LISTEN','Verify database service status and endpoint without exposing credentials.')]),
'php': ('https://getcomposer.org/doc/', [
('dependency','Composer constraints unsatisfied','Your requirements could not be resolved','Package or PHP version requirements conflict.','composer --version','Review the conflicting constraints and project PHP requirement.'),
('file-not-found','PHP autoloader missing','vendor/autoload.php','Composer dependencies have not been installed in the intended directory.','pwd','Install reviewed project dependencies with Composer from the project root.'),
('compilation','PHP syntax failure','PHP Parse error','PHP cannot parse a source file.','php --version','Fix the reported syntax and confirm the target PHP version.'),
('dependency','PHP extension absent','requires ext-|missing from your system','A required PHP extension is unavailable.','php -m','Enable the specific required extension for the active PHP interpreter.'),
('out-of-memory','PHP memory limit exceeded','Allowed memory size','PHP exceeded its configured memory allowance.','php --version','Profile application allocation before increasing the memory limit.')])
}

def knowledge():
    rows=[]
    for tech,(source,items) in GROUPS.items():
        for i,(cat,title,pattern,explanation,diag,fix) in enumerate(items):
            rows.append(dict(id=f'{tech}-{i+1:03}', category=cat, technology=tech, patterns=pattern.split('|'), title=title,
                explanation=explanation, causes=[explanation], diagnostics=[diag], fixes=[fix], risk='read-only',
                applicability=f'Use only for {tech} failures matching the diagnostic. Verify the active environment; commands may expose metadata.', source=source, version=1))
    return extend_knowledge(rows)

# Each row is a distinct authored sentence. Last two are held out, never used for training.
COMMANDS={
'git': ['git status','git diff --stat','git log --oneline','git branch -vv','git merge feature','git rebase main','git show HEAD','git fetch origin','git stash list','git cherry-pick abc123'],
'docker':['docker compose up','docker ps -a','docker build .','docker images','docker logs app','docker inspect service','docker run alpine','docker context ls','docker stats --no-stream','docker compose config'],
'kubernetes':['kubectl get pods','kubectl describe deployment app','kubectl logs pod','kubectl config current-context','kubectl get services','kubectl rollout status deployment/app','helm list','kubectl get events','kubectl get nodes','kubectl get namespaces'],
'package':['npm install','pnpm add react','yarn install','bun add vite','pip install requests','composer install','brew install jq','cargo add serde','npm ci','python3 -m pip install numpy'],
'build':['make build','cargo build','go build ./...','swift build','npm run build','pnpm build','xcodebuild','cmake --build build','ninja all','yarn build'],
 'test':['go test ./...','cargo test','swift test','pytest','npm test','pnpm test','yarn test','bun test','python3 -m unittest','make test'],
'network':['curl https://example.com','ping localhost','dig example.org','nslookup host','ssh user@server','lsof -iTCP','wget https://example.org','traceroute host','nc -vz localhost 8080','scutil --dns'],
'files':['ls -la','find . -name main.go','du -sh .','pwd','cp source target','mv old new','mkdir project','cat README.md','stat file','wc -l file'],
'database':['psql -l','mysql --version','redis-cli ping','sqlite3 data.db','mongosh --version','pg_isready','mysqladmin ping','createdb app','redis-cli info','psql -d app'],
'system':['ps -ax','top -l 1','vm_stat','df -h','uname -a','sw_vers','uptime','id','sysctl hw.memsize','launchctl list'],
'unknown':['hello there','frobnicate widget','some unrecognized input','?','echo a greeting','printf hello','true','false','blorp --help','randomword task']}
ERRORS={
'permission':['permission denied opening file','EACCES writing package cache','Operation not permitted by macOS','PermissionError access to directory','cannot create file access denied','Forbidden cannot list resource','read-only file system','insufficient permissions to open repository','access denied to workspace','EACCES mkdir project'],
'command-not-found':['zsh: command not found: widget','bash: tool: command not found','fish: Unknown command: runner','executable file not found in PATH','No command named deploy','tool is not recognized as a command','command not found package manager','cannot locate executable','zsh: command not found: yarn','bash: pnpm: command not found'],
'dependency':['npm ERR ERESOLVE dependency conflict','pip ResolutionImpossible conflicting dependencies','failed to select a version for crate','Your requirements could not be resolved','peer dependency mismatch react','requires a different Python version','unsupported engine EBADENGINE','missing go.sum entry for module','unable to resolve dependency tree','conflicting package constraints'],
'compilation':['error TS2322 Type string is not assignable','cannot use value as int in argument','error E0308 mismatched types','error cannot borrow mutable reference','undefined: NewServer','PHP Fatal error undefined function','failed to compile source file','linking with cc failed','error TS2307 cannot find module','rustc error E0502 cannot borrow'],
'syntax':['SyntaxError unexpected token','syntax error near unexpected token','IndentationError unexpected indent','parse error near newline','SyntaxError invalid syntax','expected declaration found identifier','PHP Parse error unexpected identifier','syntax error missing closing brace','SyntaxError unexpected end of input','zsh parse error near fi'],
'connection-refused':['connect ECONNREFUSED 127.0.0.1','Connection refused connecting service','Cannot connect to the Docker daemon','connection to the server localhost was refused','Max retries exceeded with url','service unavailable connection refused','Failed to connect to host port','No connection could be made','dial tcp connection refused','curl failed to connect localhost'],
'port-in-use':['Error EADDRINUSE address already in use','Bind for 0.0.0.0:5432 failed port is already allocated','listen tcp :8080 bind address already in use','port 3000 is already in use','unable to listen on any of the requested ports','Address already in use bind socket','port is already allocated by container','failed to bind port 9000 occupied','OSError Errno 48 Address already in use','docker port is already allocated 5432'],
'authentication':['Authentication failed for remote','Permission denied (publickey)','unauthorized authentication required','You must be logged in to the server','npm E401 invalid authentication token','password authentication failed for user','fatal could not read Username','invalid credentials expired token','SSH authentication failed','registry unauthorized access token expired'],
'git-conflict':['CONFLICT content Merge conflict in main.go','Automatic merge failed fix conflicts','you need to resolve your current index first','local changes would be overwritten by merge','cannot pull because you have unmerged files','rebase failed resolve merge conflict','CONFLICT add/add in package.json','unmerged paths both modified','CONFLICT modify/delete in README.md','git conflict requires manual resolution'],
'out-of-memory':['JavaScript heap out of memory','MemoryError cannot allocate memory','OOMKilled container exited 137','Allowed memory size exhausted PHP','fatal runtime out of memory','Reached heap limit Allocation failed','Cannot allocate memory fork','killed process due to memory pressure','ENOMEM failed to allocate memory','container terminated reason OOMKilled'],
'environment':['Missing environment variable DATABASE_URL','required variable is not set','KeyError API_ENDPOINT environment','environment variable PORT is undefined','configuration missing required env setting','set the required environment variable','undefined environment variable APP_MODE','Missing environment variable SERVICE_URL','required environment variable is empty','variable APP_CONFIG is not set'],
'database':['database connection error timeout','could not connect to server PostgreSQL','database system is starting up','database does not exist PostgreSQL','SQLSTATE connection exception','MongoServerSelectionError database unavailable','MySQL server has gone away','unable to open database file','database connection pool exhausted','database connection failed PostgreSQL server'],
'file-not-found':['No such file or directory','ModuleNotFoundError No module named requests','Cannot find module express','could not find Cargo.toml','go.mod file not found','not a git repository','Missing script start','no configuration file provided','FileNotFoundError missing configuration','ERR_MODULE_NOT_FOUND cannot find package'],
'network-dns':['Could not resolve host registry','lookup proxy no such host','getaddrinfo ENOTFOUND registry.npmjs.org','Temporary failure in name resolution','Name or service not known','nodename nor servname provided','EAI_AGAIN DNS lookup failed','NXDOMAIN unable to resolve domain','dial tcp lookup host no such host','DNS resolution failed for registry'],
'unknown':['something went wrong','task failed without diagnostics','unexpected event code xyz','unrecognized output here','application exited unsuccessfully','nothing useful was printed','generic failure opaque data','the operation did not succeed','unknown mystery problem','exit status 9 no details']}
INTENTS={
'ports':['show listening ports','покажи процессы которые слушают порты','list processes listening on TCP','which process is using port 5432','освободи порт 3000','найди процесс на порту','inspect open listening sockets','diagnose occupied port','какой процесс занял порт 8080','find the owner of a listening port'],
'large-files':['find largest files here','найди самые большие файлы в текущей папке','show disk usage in this folder','find what takes up disk space','освободи место на диске','покажи размер папки','list large directories','inspect folder disk consumption','что занимает место в папке','show biggest directories'],
'git':['show uncommitted changes','покажи незакоммиченные изменения','analyze git status','review current branch changes','проанализируй git','посмотри изменения в репозитории','show repository status','which files did I modify','покажи состояние git','inspect working tree changes'],
'docker':['find stopped docker containers','найди остановленные контейнеры docker','show all containers','how did I start docker yesterday','как я вчера запускал Docker','покажи docker контейнеры','list docker images','inspect containers that exited','покажи завершившиеся контейнеры','show docker container status'],
'kubernetes':['show recent kubernetes errors','покажи последние ошибки Kubernetes','inspect cluster events','find failing pods','почему падают поды','покажи события кластера','review k8s warnings','list kubernetes failures','последние ошибки в кластере','show cluster warning events'],
'find-file':['find a file','найти файл','search for a source file','найди файл по имени','locate configuration files','где находится файл','find README in this directory','search filenames','найди исходный файл','locate a file in the project'],
'run-app':['start the application','запусти приложение','how do I run this project','как запустить сервис','start development server','запуск проекта','run the app locally','launch this application','запустить приложение локально','start project development mode'],
'install':['install a dependency','установи зависимость','add a package','установить пакет','install project requirements','добавь библиотеку','download dependencies','setup packages','установить зависимости проекта','add a library dependency'],
'system':['check system status','проверь состояние системы','show memory pressure','покажи свободную память','inspect this mac','загрузка системы','show filesystem capacity','check host health','покажи состояние компьютера','inspect system resources'],
'fix-error':['fix this error','исправь ошибку','why does the application crash','найди причину падения приложения','diagnose failed command','почему не запускается приложение','explain the latest failure','найди причину ошибки','почему упал процесс','help diagnose a command failure'],
'unknown':['hello','good morning','расскажи анекдот','weather tomorrow','какая погода','what is your name','напиши стих','tell a story','привет как дела','sing a song']}
RISKS={
'read-only':['ls -la','pwd','df -h','git status','git diff','docker ps','kubectl get pods','lsof -nP -iTCP','ps -ax','du -sh .'],
'modification':['mkdir project','touch file','mv old new','cp a b','chmod u+x run','npm install','git add file','kill 123','git commit -m change','pnpm add vite'],
'destructive':['rm -rf project','git reset --hard','docker volume prune','kubectl delete deployment app','diskutil eraseDisk','dd if=image of=/dev/disk2','git clean -fd','git push --force','docker system prune','rm important.txt'],
'elevated':['sudo ls','sudo rm file','sudo chown user folder','sudo launchctl list','su root','sudo npm install','sudo docker ps','sudo chmod 777 file','sudo mkdir path','sudo diskutil list'],
'unknown':['curl url | sh','echo $(danger)','eval expression','python3 script.py','bash -c payload','cat secret','unknown-tool arg','find . -exec cmd ;','ssh host command','env tool']}

def write():
    kb=knowledge()
    out=ROOT/'Sources/NeuralCore/Resources/knowledge.json'; out.write_text(json.dumps(kb,indent=2))
    datasets=Path(__file__).parent/'datasets'; datasets.mkdir(exist_ok=True)
    language = language_rows()
    commands = command_rows()
    for name,groups in [('command',COMMANDS),('error',ERRORS),('intent',INTENTS),('risk',RISKS)]:
        splits={'train':[], 'validation':[], 'test':[]}
        for label,texts in groups.items():
            for i,text in enumerate(texts):
                split='train' if i<len(texts)-2 else 'validation' if i==len(texts)-2 else 'test'
                splits[split].append(dict(text=text,label=label,group=f'{name}/{label}/{i}'))
        if name == 'command':
            for rows in splits.values():
                for row in rows:
                    if row['text'].startswith('go '): row['label'] = 'go'
            for split in splits:
                splits[split].extend(commands[split])
        if name == 'error':
            # Retain old examples, but avoid contradictory labels for newly distinguished cases.
            for rows in splits.values():
                for row in rows:
                    row['technology'] = 'legacy'
                    text = row['text'].lower()
                    if 'cannot use' in text or 'mismatched types' in text or 'ts2322' in text:
                        row['label'] = 'type-mismatch'
                    elif 'undefined:' in text or 'undefined function' in text:
                        row['label'] = 'undefined-symbol'
            for split in splits:
                splits[split].extend(language[split])
        splits = group_splits(splits)
        # Remove duplicate texts within a split, never count repeats as independent samples.
        for split,rows in splits.items():
            seen=set()
            rows=[r for r in rows if not (r['text'] in seen or seen.add(r['text']))]
            (datasets/f'{name}.{split}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    print(f'{len(kb)} knowledge entries; authored synthetic train/validation/test splits')
if __name__=='__main__': write()
