import { themeSlice } from "./themeReducer";

export function applyTheme(dispatch) {
  dispatch(themeSlice.actions.switchTheme("dark"));
}
