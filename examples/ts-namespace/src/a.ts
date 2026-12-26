export function top() {}
export namespace A {
  export function other() {}
  export function run() { other(); top(); }
  export namespace B {
    export function deep() { run(); }
  }
}
export function other() {}
export function outside() { other(); }
