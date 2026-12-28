import { Frame } from "./Frame";
import { Page } from "./Page";

export function ElementAttr() {
  return <Frame element={<Page />} />;
}

export function AlreadyCalled() {
  Page();
  return <Frame page={Page} />;
}
