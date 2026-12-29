<?php
use App\Http\Controllers\UserController;
use Illuminate\Support\Facades\Route;

Route::get("/users/{id}", [UserController::class, "show"]);
Route::post("/users", "UserController@store");
Route::put("/users/{id}", [UserController::class, "update"]);
Route::delete("/users/{id}", "UserController@destroy");
Route::patch("/users/{id}", [UserController::class, "edit"]);
Route::get($dynamic, $handler);
Route::get("/missing", "MissingController@show");
Route::get("/unknown-method", "UserController@missing");
Route::get("/dynamic-handler", $handler);
Other::get("/not-a-route", "UserController@show");
