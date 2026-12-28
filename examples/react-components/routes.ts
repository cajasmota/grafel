import { createElement } from "react";
import { Page } from "./Page";

export const routes = [
  { path: "/page", Component: Page },
  { path: "/element", element: createElement(Page) },
];
