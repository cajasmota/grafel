import { createSlice } from "@reduxjs/toolkit";

export const themeSlice = createSlice({
  name: "theme",
  initialState: { mode: "light" },
  reducers: {
    switchTheme: (state, action) => {
      state.mode = action.payload;
    },
    reset(state) {
      state.mode = "light";
    },
  },
});

export const { switchTheme, reset: resetTheme } = themeSlice.actions;

export default themeSlice.reducer;
