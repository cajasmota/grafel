<?php
use App\Http\Controllers\ThingEntry;
use App\Http\Controllers\PlainInvoke;
use Illuminate\Support\Facades\Route;

Route::post('/things', [ThingEntry::class, 'store']);
Route::get('/plain-invoke', PlainInvoke::class);
