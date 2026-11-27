_NT_ACTIVE=0
_NT_SEQUENCE=0
_NT_OLD_PROMPT=$PROMPT_COMMAND
_nt_start() {
    [[ $_NT_ACTIVE == 1 || $1 == _nt_prompt* || $1 == '_nt_start'* ]] && return
    _NT_ACTIVE=1
    _NT_SEQUENCE=$((_NT_SEQUENCE + 1))
    local cmd cwd
    cmd=$(printf '%s' "${1:0:8192}" | /usr/bin/base64 | /usr/bin/tr -d '\n')
    cwd=$(printf '%s' "$PWD" | /usr/bin/base64 | /usr/bin/tr -d '\n')
    printf '\033]777;NT;%s;S;%s;%s\007' "$NT_NONCE" "$cmd" "$cwd"
}
_nt_prompt() {
    local result=$?
    if [[ $_NT_ACTIVE == 1 ]]; then
        printf '\033]777;NT;%s;E;%s;%s\007' "$NT_NONCE" "$result" "$_NT_SEQUENCE"
        # Suppress DEBUG while invoking our helper and inherited prompt commands.
        _NT_ACTIVE=1
        if [[ $result != 0 && -n $NT_CLI && -n $NT_SOCKET ]]; then
            "$NT_CLI" __assist "$NT_SOCKET" "$NT_NONCE" "$_NT_SEQUENCE"
        fi
    fi
    _NT_ACTIVE=1
    [[ -n $_NT_OLD_PROMPT ]] && eval "$_NT_OLD_PROMPT"
    _NT_ACTIVE=0
    return "$result"
}
PROMPT_COMMAND=_nt_prompt
trap '_nt_start "$BASH_COMMAND"' DEBUG
