import express from 'express';

const host = 'http://localhost';

export async function search() {
  return fetch(`${host}/orders/_search`);
}

const app = express();

export function catalogHandler(req: any, res: any) {
  return res.json([]);
}

app.get('/catalog/_search', catalogHandler);
