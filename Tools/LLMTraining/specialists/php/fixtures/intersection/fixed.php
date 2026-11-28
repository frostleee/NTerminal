<?php
function saveRecord(Countable&Iterator $record): int {
    return $record->count();
}
echo saveRecord(new ArrayIterator([12, 22])), "\n";
