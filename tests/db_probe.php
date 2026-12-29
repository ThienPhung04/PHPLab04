<?php
// CLI-only bridge for parameterized integration-test fixtures.
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require __DIR__.'/bootstrap.php';
$input=json_decode(stream_get_contents(STDIN),true,512,JSON_THROW_ON_ERROR);
$stmt=Database::connection()->prepare($input['sql']); $stmt->execute($input['params'] ?? []);
echo json_encode(['rows'=>$stmt->columnCount() ? $stmt->fetchAll() : [], 'id'=>Database::connection()->lastInsertId()],JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);
