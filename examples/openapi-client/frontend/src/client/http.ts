export const createClient = (config: any = {}) => {
  const request = (options: any) => options;
  const makeMethod = (method: string) => (options: any) => request({ ...options, method });
  return {
    get: makeMethod('GET'),
    post: makeMethod('POST'),
    put: makeMethod('PUT'),
    patch: makeMethod('PATCH'),
    delete: makeMethod('DELETE'),
    head: makeMethod('HEAD'),
    options: makeMethod('OPTIONS'),
    request,
  };
};
