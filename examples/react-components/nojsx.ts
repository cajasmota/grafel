export function Settings() {
  return 1;
}

export function HomeScreen() {
  return 1;
}

function withAuth(x: unknown) {
  return x;
}

export const Guarded = withAuth(Settings);
export const screens = { home: HomeScreen };
