import { NgModule } from "@angular/core";
import { RouterModule, Routes } from "@angular/router";
import { ChartComponent } from "./chart.component";
import { GuestComponent } from "./guest.component";

const routes: Routes = [
  { path: ":id", component: GuestComponent, children: [
    { path: "chart", component: ChartComponent },
  ] },
];

@NgModule({ imports: [RouterModule.forChild(routes)], exports: [RouterModule] })
export class GuestRoutingModule {}
