<?php
function saveRecord(Countable&Iterator $record): int {
    return $record->count();
}
echo saveRecord(new ArrayObject([12, 22])), "\n";
