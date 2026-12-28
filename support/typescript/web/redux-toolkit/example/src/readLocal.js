import { useSelector } from "react-redux";

export function readLocal() {
  return useSelector((state) => state.local.tick);
}
