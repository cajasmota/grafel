import { withWorkspace } from "../../../lib/workspace";

export async function GET(req: Request) {
  return log(req.url);
}

export const POST = withWorkspace(async ({ workspace }: { workspace: string }) => {
  return save(workspace);
});

export const PUT = POST;

const handler = async (req: Request) => {
  return log(req.url);
};

export { handler as DELETE };

function log(value: string) {
  return value;
}

function save(value: string) {
  return value;
}
