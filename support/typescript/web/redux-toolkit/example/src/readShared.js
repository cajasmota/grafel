import { useSelector } from "react-redux";

export function readShared() {
  return useSelector((state) => state.shared);
}
