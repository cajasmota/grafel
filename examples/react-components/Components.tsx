import { forwardRef, memo } from "react";

export const ArrowComp = () => <div />;
export const MemoComp = memo(() => <div />);
export const RefComp = forwardRef((props, ref) => <div ref={ref} />);
export const MAX_SIZE = 10;
