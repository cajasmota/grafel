import { Component, Directive } from "@angular/core";
import { BasePage } from "./base-page";

@Component({ selector: "encounters-page", templateUrl: "encounters.page.html" })
export class EncountersPage extends BasePage {
  save() {}
}

@Directive({ selector: "button[appSave]" })
export class SaveDirective {}

@Component({ selector: "a, b" })
export class LinkPartsComponent {}

@Component({ selector: "dup-box" })
export class NearBox {}
