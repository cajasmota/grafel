import { configureStore } from "@reduxjs/toolkit";
import themeReducer from "./themeReducer";
import { counterSlice } from "./counterSlice";

export default configureStore({
  reducer: {
    theme: themeReducer,
    counter: counterSlice.reducer,
  },
});
