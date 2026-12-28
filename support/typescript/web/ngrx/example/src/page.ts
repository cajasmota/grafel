import { Store } from "@ngrx/store";
import { AuthActions, logout, unusedAction, group } from "./auth.actions";

export class LoginPage {
  constructor(private readonly store: Store, private readonly other: OtherStore) {}

  submit(c: Credentials) {
    this.store.dispatch(AuthActions.login({ c }));
    this.store.dispatch(logout());
  }

  lookalikes(c: Credentials) {
    this.other.dispatch(AuthActions.login({ c }));
    this.store.dispatch(unusedAction());
    this.store.dispatch(group.ping({ id: "1" }));
    const copied = AuthActions.login;
    this.store.dispatch(copied({ c }));
  }
}
