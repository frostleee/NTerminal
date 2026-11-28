#!/bin/sh
report() {
    printf '%s\n' 'report'
    printf '%s\n' 'warning' >&2
}
report >"$1" 2>&1
