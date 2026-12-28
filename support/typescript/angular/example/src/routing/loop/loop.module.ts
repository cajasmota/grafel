import { NgModule } from "@angular/core";
import { RouterModule, Routes } from "@angular/router";
import { LeafComponent } from "./leaf.component";

const routes: Routes = [
  { path: "loop", loadChildren: () => import("./loop.module").then(m => m.LoopModule) },
  { path: "leaf", component: LeafComponent },
];
@NgModule({ imports: [RouterModule.forChild(routes)] })
export class LoopModule {}
