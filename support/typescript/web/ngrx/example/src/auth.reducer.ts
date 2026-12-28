import { createReducer, on } from "@ngrx/store";
import { AuthActions, logout } from "./auth.actions";

export const authReducer = createReducer(
  initial,
  on(AuthActions.login, (s) => ({ ...s, busy: true })),
  on(logout, AuthActions.loginSuccess, (s) => ({ ...s, user: null })),
);
