import { createElement } from "react";
import { createBrowserRouter } from "react-router-dom";
import { Dashboard, ClientDetails, Admin, NotFound, Guard, Page, Known, IndexPage, Wrapped } from "./components";

const ROUTES = { known: "known" };

export const routes = [
  { path: "/", element: createElement(Dashboard) },
  { name: "Clients", path: "clients", children: [
    { path: ":id", loader: guard, element: <ClientDetails /> },
  ] },
  { children: [
    { path: "admin", element: <Admin /> },
  ] },
  { path: "*", element: <NotFound /> },
  { path: "wrap", element: <Guard><Page /></Guard> },
  { path: ROUTES.known, element: <Known /> },
  { path: ROUTES.unknown, element: <Wrapped /> },
  { path: "b", Component: Admin },
  { path: "idx", children: [ { index: true, element: <IndexPage /> } ] },
  { path: "clients/add", element: <Admin /> },
];

export const router = createBrowserRouter(routes);
