function createIcon(n: string) { return () => n; }
const HomeIcon = createIcon('home');
const inner = () => 1;
export { HomeIcon, inner as Other };
