<?php
use App\Http\Controllers\PostController;
use Illuminate\Support\Facades\Route;

Route::get('/acme', [PostController::class, 'index'])->middleware('acme');
