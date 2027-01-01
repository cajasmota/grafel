<?php
namespace App\Providers;

use Illuminate\Support\Facades\Route;

class RouteServiceProvider {
    public function boot() {
        Route::middleware('api')->prefix('api')->group(base_path('routes/' . 'extra.php'));
        Route::middleware('api')->prefix('api')->group(base_path('routes/') . 'extra2.php');
    }
}
