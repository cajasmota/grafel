<?php
use App\Http\Controllers\UserController;
use Illuminate\Support\Facades\Route;

Route::middleware('administrator')->group(function () {
    Route::get('/administrator', [UserController::class, 'show']);
});
