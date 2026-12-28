import { bump } from "./actions";

export function increase(dispatch) {
  dispatch(bump());
}
