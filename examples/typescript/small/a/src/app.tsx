import { getClients, guard, open, toRow, save, normalize } from "./api";
import * as api from "./api";
import { useFetch } from "./hooks";
import { Table, Page, Panel } from "./components";

export function Clients() {
  const d = useFetch(getClients, { size: 5 });
  return <Table onRow={open} rows={d.map(toRow)} />;
}

export const routes = [
  { path: "/", loader: guard },
  { path: "/api", loader: api.getClients },
  { path: "/short", loader: save },
];

export function shorthand() {
  const opts = { save };
  return useFetch(opts, { loader: normalize });
}

export function alsoCalled() {
  save();
  useFetch(save);
}

export function shadow(getClients: () => void) {
  const open = () => 1;
  useFetch(getClients);
  return <Table onRow={open} />;
}

export const Wrapped = createElement(Page);

export function classHost() {
  return createElement(Panel);
}
