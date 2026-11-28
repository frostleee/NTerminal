<?php
enum Phase: string {
    case Ready = 'ready';
}
foreach (['ready', 'waiting'] as $input) {
    $phase = Phase::tryFrom($input);
    echo $phase === null ? "invalid phase\n" : $phase->value . "\n";
}
