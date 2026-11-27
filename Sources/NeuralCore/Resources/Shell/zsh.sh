autoload -Uz add-zsh-hook
_NT_SEQUENCE=0
_nt_preexec() {
    local cmd cwd
    (( _NT_SEQUENCE += 1 ))
    cmd=$(printf '%s' "${1[1,8192]}" | /usr/bin/base64 | /usr/bin/tr -d '\n')
    cwd=$(printf '%s' "$PWD" | /usr/bin/base64 | /usr/bin/tr -d '\n')
    printf '\033]777;NT;%s;S;%s;%s\007' "$NT_NONCE" "$cmd" "$cwd"
    _NT_ACTIVE=1
}
_nt_precmd() {
    local result=$?
    if [[ $_NT_ACTIVE == 1 ]]; then
        printf '\033]777;NT;%s;E;%s;%s\007' "$NT_NONCE" "$result" "$_NT_SEQUENCE"
        _NT_ACTIVE=0
        if (( result != 0 )) && [[ -n $NT_CLI && -n $NT_SOCKET ]]; then
            "$NT_CLI" __assist "$NT_SOCKET" "$NT_NONCE" "$_NT_SEQUENCE"
        fi
    fi
    return 0
}
add-zsh-hook preexec _nt_preexec
precmd_functions=(_nt_precmd ${precmd_functions:#_nt_precmd})
