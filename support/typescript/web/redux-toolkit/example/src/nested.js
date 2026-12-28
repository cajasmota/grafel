import { useSelector } from "react-redux";

export function readNested() {
  return useSelector((s) => s.theme.selected);
}
