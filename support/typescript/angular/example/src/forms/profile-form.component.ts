import { Component } from "@angular/core";
import { FormBuilder, FormGroup, Validators } from "@angular/forms";
import { Validators as OtherValidators } from "other-forms";
import { dateNotInFuture, minAge } from "./form-validators";

@Component({ selector: "app-profile-form", templateUrl: "./profile-form.component.html" })
export class ProfileFormComponent {
  form: FormGroup;
  zipPattern = "[0-9]{5}";

  constructor(private fb: FormBuilder) {
    this.form = this.fb.group({
      name: ["", [Validators.required, Validators.maxLength(40)]],
      age: [null, [minAge(18)]],
      birthday: ["", [dateNotInFuture]],
      email: ["", Validators.email],
      note: this.fb.control("", Validators.minLength(2)),
      address: this.fb.group({
        city: ["", Validators.required],
      }),
      code: ["", [OtherValidators.required]],
      zip: ["", Validators.pattern(this.zipPattern)],
      site: ["", Validators.pattern(/^https/)],
      phone: ["", Validators.compose([Validators.required, Validators.minLength(7)])],
    });
  }
}
