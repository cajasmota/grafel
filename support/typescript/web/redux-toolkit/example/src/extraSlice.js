import { createSlice } from "@reduxjs/toolkit";

export const extraSlice = createSlice({
  name: "extra",
  reducers: {},
  extraReducers: (builder) => {
    builder.addCase("seed", (state) => state);
  },
});

export const { extraAction } = extraSlice.actions;
