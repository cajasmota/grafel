import { configureStore } from "@reduxjs/toolkit";
import { otherSlice } from "./otherSlice";
import { extraSlice } from "./extraSlice";

export const storeB = configureStore({
  reducer: {
    shared: otherSlice.reducer,
    leftover: extraSlice.reducer,
  },
});
