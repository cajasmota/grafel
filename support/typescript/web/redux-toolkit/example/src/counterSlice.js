import { createSlice } from "@reduxjs/toolkit";

export const counterSlice = createSlice({
  name: "counter",
  reducers: {
    bump(state) {
      state.count += 1;
    },
  },
});
