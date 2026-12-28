import { useSelector } from "react-redux";

export function readCounter() {
  return useSelector((state) => state.counter);
}
