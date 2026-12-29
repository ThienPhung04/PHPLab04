<?php
require __DIR__.'/bootstrap.php';
try {
    $id=(new RegistrationModel())->register((int)$argv[1],(int)$argv[2],new StandardPricing());
    echo json_encode(['ok'=>true,'id'=>$id]);
} catch (DomainException $ex) { echo json_encode(['ok'=>false,'error'=>$ex->getMessage()],JSON_UNESCAPED_UNICODE); }
