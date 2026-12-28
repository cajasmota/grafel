import { configureStore } from "@reduxjs/toolkit";
import themeReducer from "./themeReducer";
import { otherSlice } from "./otherSlice";

export const storeA = configureStore({
  reducer: {
    shared: themeReducer,
    otherPart: otherSlice.reducer,
  },
});
