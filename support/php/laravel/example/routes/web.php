<?php
use App\Http\Controllers\UserController;
use App\Http\Controllers\PostController;
use App\Http\Controllers\TagController;
use App\Http\Controllers\CommentController;
use App\Http\Controllers\ArticleController;
use App\Http\Controllers\BookController;
use App\Http\Controllers\FetchOverviewController;
use App\Http\Controllers\InheritedActionController;
use App\Http\Controllers\NoInvokeController;
use App\Http\Controllers\ContractController;
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\AlbumSongController;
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
Route::get("/inherited", InheritedActionController::class);
Route::get("/inline", static fn () => null);
Route::get("/external", \Vendor\Http\ExternalController::class);
Route::get("/not-invokable", NoInvokeController::class);

Route::resource("posts", PostController::class);
Route::apiResource("tags", TagController::class)->only(["index", "show"]);
Route::apiResource("comments", CommentController::class)->except(["destroy"]);
Route::resource("articles", ArticleController::class)->parameters(["articles" => "slug"])->only(["index", "show"]);
Route::resource("books", BookController::class, ["parameters" => ["books" => "book_id"], "only" => ["index", "show"]]);
Route::resource("missing", MissingController::class);
Route::resource($dynamic, PostController::class);
Other::resource("not-a-resource", UserController::class);

Route::prefix("api")->group(function () {
    Route::get("/users", [UserController::class, "show"]);
    Route::get("overview", FetchOverviewController::class);
});
Route::middleware("auth")->prefix("api")->group(function () {
    Route::get("/me", "UserController@show");
    Route::get("/profile", InheritedActionController::class);
});
Route::group(["prefix" => "v1", "middleware" => "auth", "name" => "orders."], function () {
    Route::post("/orders", "UserController@store");
});
Route::prefix($var)->group(function () {
    Route::get("/from-variable", "UserController@show");
});
Route::prefix("admin")->group(function () {
    Route::group(["prefix" => "v1", "name" => "admin."], function () {
        Route::delete("/users/{id}", [UserController::class, "destroy"]);
    });
});
Route::group(["middleware" => "web"], function () {
    Route::patch("/plain", "UserController@edit");
});
Route::get('/chosen-action', $chosen::class);

Route::get('/contracts', [ContractController::class, 'index']);
Route::post('/contracts', [ContractController::class, 'store'])->middleware(['auth:sanctum', 'can:update,book']);
Route::put('/contracts', [ContractController::class, 'update'])->middleware(['auth:sanctum', 'can:update,book'])->withoutMiddleware('auth:sanctum');
Route::get('/contracts/{id}', [ContractController::class, 'show'])->withoutMiddleware('web');
Route::delete('/contracts/{id}', [ContractController::class, 'destroy'])->middleware('web')->withoutMiddleware('web');
Route::get('/plain', [ContractController::class, 'plain']);
Route::match(["GET", "PROPFIND", "QUERY"], "/logs", [UserController::class, "show"]);
$endpointControllers = [
    "logs" => FetchOverviewController::class,
    "profile" => InheritedActionController::class,
];
foreach ($endpointControllers as $endpoint => $controller) {
    Route::match(["GET"], "/{$endpoint}/{format?}", $controller);
}
$routesByName = $config['routes'];
foreach ($routesByName as $name => $controllerClass) {
    Route::match(["GET"], "/{$name}", $controllerClass);
}

$staleRoutes = ["old" => UserController::class];
$staleRoutes = $config['routes'];
foreach ($staleRoutes as $name => $controllerClass) {
    Route::match(["GET"], "/{$name}", $controllerClass);
}
$versionedControllers = [
    "orders" => UserController::class,
];
$ver = "v1";
foreach ($versionedControllers as $resource => $controller) {
    Route::match(["GET"], "/{$ver}/{$resource}", $controller);
}
Route::get('manifest.json', [ContractController::class, 'index']);
Route::prefix('api')->get('', [ContractController::class, 'index']);
Route::prefix('/a/')->get('/b/', [ContractController::class, 'index']);
Route::middleware('auth')->get('guarded', [ContractController::class, 'index']);
Route::name('n')->post('named', [ContractController::class, 'store']);
Route::match(['GET', 'POST'], 'm', [ContractController::class, 'index']);
Route::any('n', [ContractController::class, 'index']);
Route::view('v', 'page');
Route::redirect('old', '/new');
require __DIR__.'/administrator.php';
Route::middleware('auth')->prefix('auth')->group(function () {
    require __DIR__.'/auth.php';
});
require __DIR__.'/things.php';

Route::apiResource('albums.songs', AlbumSongController::class);
Route::resource('artists.albums.songs', AlbumSongController::class)
    ->parameters(['artists' => 'performer', 'songs' => 'track'])->scoped(['track' => 'slug']);
Route::prefix('music')->group(function () {
    Route::resource('playlist-folders.songs', AlbumSongController::class)->shallow();
});
Route::apiResource('albums.demos', AlbumSongController::class)->shallow(true)->only(['index', 'show']);
Route::apiResource('albums.singles', AlbumSongController::class, ['shallow' => true, 'only' => ['show']]);
Route::apiResource('albums.mixes', AlbumSongController::class)->shallow()->shallow(false)->only(['show']);
Route::apiResource('albums.songs', AlbumSongController::class)->only(['create']);
Route::apiResource('albums.tracks', AlbumSongController::class)->only(['show'])->except(['index']);
Route::apiResource('labels.songs', AlbumSongController::class)
    ->parameters(['labels' => 'old_label', 'songs' => 'old_song'])
    ->parameters(['labels' => 'record_label'])->parameter('songs', 'track')->only(['show']);
Route::apiResource('publishers.songs', AlbumSongController::class)
    ->parameters(['publishers' => 'old_publisher'])->parameters(['songs' => 'track'])->only(['show']);
Route::apiResource('news.series', AlbumSongController::class)->only(['show']);

Route::get('/x', 'index');
Route::controller(PostController::class)->group(function () {
    Route::get('/list', 'index');
    Route::get('/missing-action', 'missing');
    Route::prefix('inner')->middleware('auth')->controller(TagController::class)->group(function () {
        Route::get('/list', 'index');
    });
    Route::group(['controller' => TagController::class], function () {
        Route::get('/tags-list', 'index');
        Route::group(['controller' => $chosen], function () {
            Route::get('/unknown-controller', 'index');
        });
    });
});
Route::controller(PostController::class)->prefix('posts')->middleware('auth')->group(function () {
    Route::get('/list', 'index');
});
