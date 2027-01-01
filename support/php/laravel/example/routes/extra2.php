<?php
use App\Http\Controllers\ContractController;
use Illuminate\Support\Facades\Route;

Route::get('/extra2', [ContractController::class, 'index']);
