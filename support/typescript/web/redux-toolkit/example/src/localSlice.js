function createSlice(config) {
  return { actions: {} };
}

const localSlice = createSlice({
  name: "local",
  reducers: {
    tick(state) {
      state.n += 1;
    },
  },
});

const { tick } = localSlice.actions;

export function useLocal() {
  tick();
}
