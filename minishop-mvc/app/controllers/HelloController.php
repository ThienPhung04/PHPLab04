<?php
// Small routing exercise retained as requested by Instruction stage 1.
final class HelloController extends Controller {
    public function index(string $name = 'bạn'): void { $this->view('hello/index',['title'=>'Hello Router','name'=>$name]); }
}
