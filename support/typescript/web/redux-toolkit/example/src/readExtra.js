import { useSelector } from "react-redux";

export function readExtra() {
  return useSelector((state) => state.extra.count);
}
