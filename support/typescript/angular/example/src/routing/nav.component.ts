import { Component } from "@angular/core";
import { Router } from "@angular/router";

@Component({ selector: "app-nav", template: "" })
export class NavComponent {
  constructor(private router: Router) {}
  open(id: string) {
    this.router.navigate(["/guests", id, "chart"]);
    this.router.navigateByUrl("/login");
    this.router.navigate(["../x"]);
    this.router.navigate(["/login"], { relativeTo: this.route });
  }
}
