import { NgModule } from "@angular/core";
import { GuestRoutingModule } from "./guest-routing.module";
import { GuestComponent } from "./guest.component";

@NgModule({ imports: [GuestRoutingModule], declarations: [GuestComponent] })
export class GuestModule {}
