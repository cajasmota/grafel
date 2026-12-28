import { NgModule } from "@angular/core";
import { RouterModule, Routes } from "@angular/router";
import { OrphanComponent } from "./orphan.component";

const routes: Routes = [{ path: "orphan", component: OrphanComponent }];
@NgModule({ imports: [RouterModule.forChild(routes)] })
export class OrphanModule {}
