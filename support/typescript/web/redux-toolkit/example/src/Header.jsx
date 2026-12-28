import { switchTheme, resetTheme } from "./themeReducer";

export function Header(dispatch) {
  dispatch(switchTheme("dark"));
  dispatch(resetTheme());
}
