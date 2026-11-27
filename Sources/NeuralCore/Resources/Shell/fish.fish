set -g _NT_SEQUENCE 0
function _nt_preexec --on-event fish_preexec
    set -g _NT_SEQUENCE (math $_NT_SEQUENCE + 1)
    set -l cmd (printf '%s' "$argv[1]" | /usr/bin/head -c 8192 | /usr/bin/base64 | /usr/bin/tr -d '\n')
    set -l cwd (printf '%s' "$PWD" | /usr/bin/base64 | /usr/bin/tr -d '\n')
    printf '\033]777;NT;%s;S;%s;%s\007' "$NT_NONCE" "$cmd" "$cwd"
end
function _nt_postexec --on-event fish_postexec
    set -l result $status
    printf '\033]777;NT;%s;E;%s;%s\007' "$NT_NONCE" "$result" "$_NT_SEQUENCE"
    if test $result -ne 0; and test -n "$NT_CLI"; and test -n "$NT_SOCKET"
        "$NT_CLI" __assist "$NT_SOCKET" "$NT_NONCE" "$_NT_SEQUENCE"
    end
end
