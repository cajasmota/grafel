import { useSelector } from "react-redux";
import { selectTheme } from "./selectors";

export function readDefined() {
  return useSelector(selectTheme);
}
