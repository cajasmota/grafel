import { useNavigate, Link, NavLink, Navigate } from "react-router-dom";
import { useNavigate as foreignNavigate } from "other-router";

function useLocalNavigate() {
  return (path) => path;
}

export function openClient(id) {
  const navigate = useNavigate();
  navigate(`/clients/${id}`);
}

export function openClientAdd() {
  const navigate = useNavigate();
  navigate("/clients/add");
}

export function openMissing() {
  const navigate = useNavigate();
  navigate("/missing");
}

export function openBack() {
  const navigate = useNavigate();
  navigate(-1);
}

export function openQuery() {
  const navigate = useNavigate();
  navigate("/known?tab=1");
  navigate("/admin#top");
}

export function openForeign() {
  const go = foreignNavigate();
  go("/known");
}

export function openLocal() {
  const go = useLocalNavigate();
  go("/known");
}

export function openLinks() {
  return (
    <div>
      <Link to="/known">Known</Link>
      <NavLink to="/admin?tab=1">Admin</NavLink>
      <Navigate to="/login" />
      <Link to="/clients/add">Add</Link>
      <Link to="/wrapped-unknown">No</Link>
    </div>
  );
}
