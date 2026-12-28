import { createAction, props, createActionGroup } from "@ngrx/store";

export class AuthActions {
  public static readonly login = createAction("[Auth] Login", props<{ c: Credentials }>());
  public static readonly loginSuccess = createAction("[Auth] Login Success", props<{ user: User }>());
}

export const logout = createAction("[Auth] Logout");
export const unusedAction = createAction("[Auth] Unused");
export const group = createActionGroup({
  source: "Auth",
  events: {
    ping: props<{ id: string }>(),
  },
});
export const copy = AuthActions.login;
