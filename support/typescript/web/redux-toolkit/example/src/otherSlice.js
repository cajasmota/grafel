import { createSlice } from "other-tools";

export const otherSlice = createSlice({
  name: "other",
  reducers: {
    poke(state) {
      state.n += 1;
    },
  },
});

export const { poke } = otherSlice.actions;
