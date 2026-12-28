import { routes } from "./index";

export function CycleA() {
  return <CycleB />;
}

export function CycleB() {
  return <CycleA />;
}

export const cycleRoutes = [
  { path: "/cycle", element: <CycleA />, children: routes },
];
