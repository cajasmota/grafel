import { useRouter } from "expo-router";
import { useRouter as foreignRouter } from "other-router";

function useLocalRouter() {
  return { push: (path) => path, replace: (path) => path };
}

export function openBuilding() {
  const router = useRouter();
  router.replace({
    pathname: "/(secure)/(stack)/store-details/[storeId]",
    params: { storeId: "1" },
  });
}

export function openBuildingById(id) {
  const router = useRouter();
  router.push(`/store-details/${id}`);
}

export function openHome() {
  const router = useRouter();
  router.push("/(secure)/home");
}

export function openRoot() {
  const router = useRouter();
  router.push("/");
}

export function openQuery() {
  const router = useRouter();
  router.push("/anonymous?tab=1");
}

export function openBack() {
  const router = useRouter();
  router.back();
}

export function openForeign() {
  const router = foreignRouter();
  router.push("/anonymous");
}

export function openLocal() {
  const router = useLocalRouter();
  router.push("/anonymous");
}
