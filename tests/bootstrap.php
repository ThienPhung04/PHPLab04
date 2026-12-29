<?php
declare(strict_types=1);
define('BASE_PATH', dirname(__DIR__).'/'.(getenv('LAB04_APP') ?: 'clubhub'));
define('BASE_URL', '');
date_default_timezone_set('Asia/Ho_Chi_Minh');
spl_autoload_register(function(string $class): void {
    foreach (['core','models','controllers','services','services/tickets','services/payments'] as $dir) {
        $file=BASE_PATH.'/app/'.$dir.'/'.$class.'.php';
        if (is_file($file)) { require $file; return; }
    }
});
require BASE_PATH.'/app/core/helpers.php';
