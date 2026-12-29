<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
foreach (['minishop-mvc'=>'phplab04_minishop', 'clubhub'=>'phplab04_clubhub'] as $app=>$allowed) {
    $root=dirname(__DIR__).'/'.$app;
    if (!is_file($root.'/config/config.php')) copy($root.'/config/config.example.php', $root.'/config/config.php');
    $config=require $root.'/config/config.php'; $db=$config['db'];
    if ($db['name'] !== $allowed) throw new RuntimeException('Tên database khác cấu hình Lab 04.');
    $pdo=new PDO("mysql:host={$db['host']};port={$db['port']};charset=utf8mb4",$db['user'],$db['pass'],[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION]);
    $pdo->exec("SET time_zone = '+07:00'");
    $s=$pdo->prepare('SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=?'); $s->execute([$allowed]);
    if ((int)$s->fetchColumn() === 0) {
        $pdo->exec(file_get_contents($root.'/database/schema.sql'));
        // Ensure demo credentials match this PHP runtime's password implementation.
        $s=$pdo->prepare("UPDATE $allowed.users SET password_hash=? WHERE username=?");
        foreach (['admin'=>'Admin@123','student'=>'Student@123','binh'=>'Student@123'] as $user=>$password) $s->execute([password_hash($password,PASSWORD_DEFAULT),$user]);
        echo "$app: đã tạo schema và dữ liệu mẫu mới.\n";
    } else echo "$app: đã có dữ liệu, không import hoặc đổi mật khẩu.\n";
    foreach (glob($root.'/sample-images/*.jpg') as $image) {
        if (basename($image)==='fake-image.jpg') continue;
        $folder=$root.'/public/uploads/'.($app==='clubhub'?'events':'products');
        if (!is_dir($folder)) mkdir($folder,0755,true);
        if (!is_file($folder.'/'.basename($image))) copy($image,$folder.'/'.basename($image));
    }
}
echo "Hoàn tất. Xem README.md để chạy bằng PHP built-in server hoặc XAMPP.\n";
