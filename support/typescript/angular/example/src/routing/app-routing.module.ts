import { NgModule } from "@angular/core";
import { RouterModule, Routes } from "@angular/router";
import { LoginComponent } from "./login.component";
import { ErrorComponent } from "./error.component";

const routes: Routes = [
  { path: "", loadChildren: () => import("./main/main-page.module").then(m => m.MainPageModule), canActivate: [TokenGuard] },
  { path: "guests", loadChildren: () => import("./guests/guest.module").then(m => m.GuestModule) },
  { path: "login", component: LoginComponent },
  { path: "**", component: ErrorComponent, loadChildren: () => import("./main/main-page.module").then(m => m.MainPageModule) },
  { path: "old", redirectTo: "login" },
  { path: "remote", loadChildren: () => loadRemoteModule({ remoteName: "x", exposedModule: "./Mod" }).then(m => m.RemoteModule) },
  { path: "lazy", loadComponent: () => import("./lazy.component").then(m => m.LazyComponent) },
  { path: "direct", loadChildren: () => import("./direct/direct.module").then(m => m.DirectModule) },
  { path: "loop", loadChildren: () => import("./loop/loop.module").then(m => m.LoopModule) },
];

@NgModule({ imports: [RouterModule.forRoot(routes)], exports: [RouterModule] })
export class AppRoutingModule {}
