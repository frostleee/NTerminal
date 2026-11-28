#!/bin/sh
report() {
    printf '%s\n' 'report'
    printf '%s\n' 'warning' >&2
}
report 2>&1 >"$1"
