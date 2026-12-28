import { useSelector } from "react-redux";
import { switchTheme, resetTheme } from "./themeReducer";

export function Header(dispatch) {
  dispatch(switchTheme("dark"));
  dispatch(resetTheme());
  const { selected } = useSelector((state) => state.theme);
  return selected;
}
