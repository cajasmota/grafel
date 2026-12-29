export default function createClient(config: any = {}) {
  const request = (options: any) => options;
  const makeMethod = (method: string) => (options: any) => request({ ...options, method });
  return {
    get: makeMethod('GET'),
    post: makeMethod('POST'),
    request,
  };
}
