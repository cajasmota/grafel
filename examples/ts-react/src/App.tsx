import {
  UIButton,
  UIButton2,
  MemoButton,
  ObserverButton,
  LazyPanel,
  StyledButton,
  StyledDiv,
  Debounced,
} from "./ui/Button";
import Tabs from "./ui/Tabs";
import { useOrders } from "./hooks/useOrders";
import { useAppSelector, useOrdersAgain } from "./hooks/useAppSelector";

export function App() {
  const orders = useOrders();
  const again = useOrdersAgain();
  const load = useOrders((s) => s.load);
  const { load: picked } = useOrders();
  useOrders.getState().load();
  load();
  picked();
  useAppSelector((s) => s.count);
  Debounced();
  return (
    <div>
      <UIButton label="one" />
      <UIButton2 label="two" />
      <MemoButton label="three" />
      <ObserverButton label="four" />
      <LazyPanel />
      <StyledButton label="five" />
      <StyledDiv />
      <Tabs.Panel />
    </div>
  );
}

