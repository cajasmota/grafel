import { Route } from "react-router-dom";
import { Login, Admin } from "./components";

export function App() {
  return (
    <div>
      <Route path="/login" element={<Login />} />
      <Route path="component" Component={Admin} />
    </div>
  );
}
