import { combineReducers, configureStore } from "@reduxjs/toolkit";
import { extraSlice } from "./extraSlice";

export const combinedStore = configureStore({
  reducer: combineReducers({ extra: extraSlice.reducer }),
});
