export default async function handler(req: Request, res: Response) {
  return one(req);
}

function one(req: Request) {
  return req;
}
