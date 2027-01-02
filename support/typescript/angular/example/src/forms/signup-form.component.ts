import { Component } from "@angular/core";
import { FormArray, FormBuilder, FormControl, FormGroup, UntypedFormControl, UntypedFormGroup, Validators } from "@angular/forms";

@Component({ selector: "app-signup-form", templateUrl: "./signup-form.component.html" })
export class SignupFormComponent {
  form: FormGroup;
  other: UntypedFormGroup;

  constructor(private fb: FormBuilder) {
    this.form = new FormGroup({
      zip: new FormControl("", [Validators.required, Validators.maxLength(5)]),
      email: new FormControl("", { validators: [Validators.email], updateOn: "blur" }),
      phone: new FormControl<string>("", [Validators.minLength(7)]),
      address: new FormGroup({
        city: new FormControl("", Validators.required),
      }),
      numbers: this.fb.array([
        this.fb.group({ number: this.fb.control("", [Validators.required]), kind: "work" }),
        this.fb.group({ number: this.fb.control("", [Validators.required]), kind: "fax" }),
      ]),
      tags: new FormArray([new FormControl("", Validators.maxLength(9))]),
    });
    const settings = new Map(Object.entries({ nick: [Validators.required] }));
    this.other = new UntypedFormGroup({
      code: new UntypedFormControl("", [Validators.required]),
    });
  }
}
