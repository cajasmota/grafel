import { Component, Directive, Injectable, Pipe } from "@angular/core";
import { DATE_PICKER } from "../shared/constants";

@Component({ selector: "parcels-filter-modal", templateUrl: "parcels-filter-modal.html" })
export class ParcelsFilterModalPage {}

@Component({ selector: DATE_PICKER, templateUrl: "date-picker.html" })
export class DatePickerComponent {}

@Component({ templateUrl: "router-page.html" })
export class RouterPage {}

@Directive({ selector: "[appFocus]" })
export class FocusDirective {}

@Pipe({ name: "shortDate" })
export class ShortDatePipe {}

@Injectable({ selector: "not-a-component" })
export class EncountersService {}
