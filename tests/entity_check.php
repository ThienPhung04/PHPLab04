<?php
require __DIR__.'/bootstrap.php';
$count=0;
function check(bool $condition,string $name): void { global $count; if (!$condition) throw new RuntimeException($name); echo "PASS: $name\n"; $count++; }
$future=new DateTimeImmutable('+30 days');
$event=new Event('Hackathon trường','Mô tả sự kiện kiểm thử đầy đủ.','academic','Hội trường A',$future,30,100000,null,null,2);
check($event->seatsLeft()===28,'seatsLeft subtracts registered');
check(!$event->isFull() && !$event->hasStarted(),'upcoming and not full');
foreach (['setPrice'=>-5,'setCapacity'=>1,'setTitle'=>'ab','setCategory'=>'other'] as $method=>$value) {
    try { $event->$method($value); throw new RuntimeException('Setter accepted invalid value'); }
    catch (InvalidArgumentException) { check(true,$method.' rejects invalid value'); }
}
try { $event->capacity=0; throw new RuntimeException('Public property'); } catch (Error) { check(true,'private property cannot be assigned externally'); }
check((new StandardPricing())->price($event)===100000,'standard price');
check((new EarlyBirdPricing())->price($event)===80000 && (new EarlyBirdPricing())->isAvailable($event),'early 80 percent');
check((new GroupPricing())->price($event)===90000 && (new GroupPricing())->isAvailable($event),'group 90 percent');
$near=new Event('Sự kiện gần','Mô tả sự kiện kiểm thử đầy đủ.','art','Sân trường',new DateTimeImmutable('+3 days'),19,50000);
check(!(new EarlyBirdPricing())->isAvailable($near),'early unavailable at three days');
check(!(new GroupPricing())->isAvailable($near),'group unavailable below 20');
$near->setCapacity(20); check((new GroupPricing())->isAvailable($near),'group boundary 20');
$near->setPrice(0); check(array_keys(Tickets::availableFor($near))===['standard'],'free only standard');
$near->setPrice(100001); check((new EarlyBirdPricing())->price($near)===80000,'integer discount rounding');
$input=['title'=>'ab','description'=>'x','category'=>'bad','location'=>'x','start_at'=>'2020-01-01T08:00','capacity'=>'0','price'=>'-5'];
[$bad,$errors]=Event::fromInput($input); check($bad===null && count($errors)===7,'fromInput accumulates seven errors');
$input=['title'=>'Sự kiện hợp lệ','description'=>'Mô tả sự kiện kiểm thử đầy đủ.','category'=>'academic','location'=>'Hội trường A','start_at'=>$future->format('Y-m-d\TH:i'),'capacity'=>'30','price'=>'100000'];
[$good,$errors]=Event::fromInput($input); check($good instanceof Event && !$errors,'valid fromInput');
foreach (['2027-02-30T08:00',"2027-12-01T08:00\0",[]] as $date) {
    [$bad,$errors]=Event::fromInput(array_replace($input,['start_at'=>$date])); check(isset($errors['start_at']),'invalid datetime rejected');
}
$full=Event::fromRow(['id'=>99,'title'=>'Sự kiện cũ','description'=>'Mô tả sự kiện kiểm thử đầy đủ.','category'=>'sport','location'=>'Sân trường','start_at'=>'2020-01-01 08:00:00','capacity'=>2,'price'=>0,'image'=>null,'registered'=>2]);
check($full->isFull() && $full->hasStarted(),'hydration accepts historical event');
check(Database::connection()===Database::connection(),'Database singleton');
check((new ReflectionClass(Controller::class))->isAbstract() && (new ReflectionClass(Model::class))->isAbstract(),'abstract bases');
echo "$count entity checks passed.\n";
