export function unknown() {
  const address = getAddress();
  return new WebSocket(address);
}
export function unknownCall() {
  return unknown();
}
