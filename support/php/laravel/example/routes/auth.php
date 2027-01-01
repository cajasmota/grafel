<?php
use App\Http\Controllers\UserController;
use Illuminate\Support\Facades\Route;

Route::get('/session', [UserController::class, 'show'])->middleware('verified');
