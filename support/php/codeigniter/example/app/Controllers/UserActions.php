<?php

namespace App\Controllers;

use App\Models\Fake;
use App\Models\MissingModel;
use App\Models\UserModel;

class UserActions {
    public function readOne($id) {
        $m = new UserModel();
        $m->find(1);
        $m->first();
        $m->all();
        $m->find($id);
    }

    public function writeMany($data) {
        $m = new UserModel();
        $m->save($data);
        $m->insert($data);
        $m->update(1, $data);
        $m->delete(1);
    }

    public function staticRead() {
        UserModel::find(1);
    }

    public function lookalike($data) {
        $p = new Fake();
        $p->find(1);
        $p->save($data);
        Fake::find(1);
        Fake::save($data);
    }

    public function dynamic($model, $method) {
        $model->find(1);
        $m = new UserModel();
        $m->$method();
    }

    public function createOnly() {
        $m = new UserModel();
        $missing = new MissingModel();
        $missing->find(1);
        $unknown = new GhostModel();
        $unknown->save();
    }
}
