<?php
enum Phase: string {
    case Ready = 'ready';
}
echo Phase::from('waiting')->value, "\n";
