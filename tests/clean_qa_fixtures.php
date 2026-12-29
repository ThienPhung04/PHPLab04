<?php
// Only test records with the generated qa + nine hex-digit prefix are eligible.
if (PHP_SAPI !== 'cli') exit;
require __DIR__.'/bootstrap.php';
$db=Database::connection();
$stmt=$db->prepare('SELECT id FROM events WHERE title REGEXP ?');
$stmt->execute(['^qa[0-9a-f]{9} ']);
foreach ($stmt->fetchAll() as $row) {
    $s=$db->prepare('DELETE FROM registrations WHERE event_id=?'); $s->execute([$row['id']]);
    $s=$db->prepare('DELETE FROM events WHERE id=?'); $s->execute([$row['id']]);
    echo 'Removed abandoned test event '.$row['id'].PHP_EOL;
}
