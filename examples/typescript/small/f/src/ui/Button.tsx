import React, { forwardRef, memo, observer, lazy } from "react";
import styled from "styled-components";

export interface ButtonProps {
  label: string;
}

export const UIButton = forwardRef((props: ButtonProps, ref: unknown) => {
  return <button>{props.label}</button>;
});

export const UIButton2 = React.forwardRef<HTMLButtonElement, ButtonProps>(function UIButton2(props, ref) {
  return <button>{props.label}</button>;
});

export const MemoButton = memo(forwardRef((props: ButtonProps) => {
  return <button>{props.label}</button>;
}));

export const ObserverButton = observer(UIButton);

export const LazyPanel = lazy(() => import("./Panel"));

export const StyledButton = styled(UIButton)`color: red;`;

export const StyledDiv = styled.div`color: blue;`;

export const Debounced = debounce(() => {
  refresh();
}, 100);

export const First = forwardRef(function Shared(props: ButtonProps) {
  return <span>{props.label}</span>;
});

export const Second = forwardRef(function Shared(props: ButtonProps) {
  return <i>{props.label}</i>;
});

export const a = axios.create();

export function refresh() {
  return true;
}
