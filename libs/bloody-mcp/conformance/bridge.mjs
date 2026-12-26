// Test-only bridge: Streamable HTTP requests in, JSON-RPC lines to a stdio server, responses back.
// It decides only the HTTP shape the conformance client needs: statuses, 202 for notifications,
// 405 for GET/DELETE, the protocol-version header check, and error-code to HTTP-status mapping.
import http from 'node:http';
import fs from 'node:fs';
import { spawn } from 'node:child_process';

const [urlFile, command, ...args] = process.argv.slice(2);
if (!command) {
  console.error('usage: node bridge.mjs <url-file> <server> [args...]');
  process.exit(2);
}

const child = spawn(command, args, { stdio: ['pipe', 'pipe', 'inherit'] });
const pending = new Map();
let childBuffer = '';

function idKey(id) {
  return typeof id + ':' + JSON.stringify(id);
}

function addWaiter(id, callback) {
  const key = idKey(id);
  const queue = pending.get(key) ?? [];
  queue.push(callback);
  pending.set(key, queue);
}

function routeResponse(response) {
  if (response === null || typeof response !== 'object') return;
  const key = idKey(response.id);
  const queue = pending.get(key);
  if (!queue || queue.length === 0) return;
  const callback = queue.shift();
  if (queue.length === 0) pending.delete(key);
  else pending.set(key, queue);
  callback(response);
}

function routeLine(line) {
  let parsed;
  try {
    parsed = JSON.parse(line);
  } catch {
    return;
  }
  if (Array.isArray(parsed)) {
    for (const item of parsed) routeResponse(item);
  } else {
    routeResponse(parsed);
  }
}

child.stdout.setEncoding('utf8');
child.stdout.on('data', (chunk) => {
  childBuffer += chunk;
  for (;;) {
    const at = childBuffer.indexOf('\n');
    if (at < 0) break;
    const line = childBuffer.slice(0, at);
    childBuffer = childBuffer.slice(at + 1);
    if (line.trim() !== '') routeLine(line);
  }
});
child.stdin.on('error', () => {});
child.on('exit', () => {
  for (const queue of pending.values()) {
    while (queue.length > 0) queue.shift()(null);
  }
  pending.clear();
});

function isRequest(message) {
  return (
    message !== null &&
    typeof message === 'object' &&
    !Array.isArray(message) &&
    'id' in message &&
    'method' in message
  );
}

function requestsOf(message) {
  if (Array.isArray(message)) return message.filter(isRequest);
  return isRequest(message) ? [message] : [];
}

function isModernRequest(message) {
  const meta = message?.params?._meta;
  return (
    meta !== null &&
    typeof meta === 'object' &&
    'io.modelcontextprotocol/protocolVersion' in meta
  );
}

function statusFor(message) {
  const messages = Array.isArray(message) ? message : [message];
  for (const item of messages) {
    const code = item?.error?.code;
    if (code === -32601) return 404;
    if (
      code === -32600 ||
      code === -32602 ||
      code === -32020 ||
      code === -32021 ||
      code === -32022
    ) {
      return 400;
    }
  }
  return 200;
}

function headerMismatch(message, headers) {
  if (!isRequest(message) || !isModernRequest(message)) return null;
  const header = headers['mcp-protocol-version'];
  if (typeof header !== 'string') return null;
  const meta = message.params._meta['io.modelcontextprotocol/protocolVersion'];
  if (typeof meta !== 'string' || meta === header) return null;
  return {
    jsonrpc: '2.0',
    id: message.id,
    error: {
      code: -32020,
      message: `Header mismatch: MCP-Protocol-Version is ${header}, request declares ${meta}`,
    },
  };
}

function sendJson(res, status, body) {
  const text = body === undefined ? '' : JSON.stringify(body);
  res.writeHead(status, {
    'content-type': 'application/json; charset=utf-8',
    'content-length': Buffer.byteLength(text),
  });
  res.end(text);
}

function waitForRequests(requests, batched) {
  return new Promise((resolve) => {
    const answers = new Array(requests.length).fill(undefined);
    let left = requests.length;
    let failed = false;
    requests.forEach((request, index) => {
      addWaiter(request.id, (response) => {
        if (failed) return;
        if (response === null) {
          failed = true;
          resolve(null);
          return;
        }
        answers[index] = response;
        left -= 1;
        if (left === 0) resolve(batched ? answers : answers[0]);
      });
    });
  });
}

const server = http.createServer((req, res) => {
  if (req.method === 'GET' || req.method === 'DELETE' || req.method !== 'POST') {
    res.writeHead(405, { allow: 'POST' });
    res.end();
    return;
  }
  const chunks = [];
  req.on('data', (chunk) => chunks.push(chunk));
  req.on('end', () => {
    const raw = Buffer.concat(chunks).toString('utf8');
    let message;
    try {
      message = JSON.parse(raw);
    } catch {
      // Let the stdio server produce its own parse error.
      waitForRequests([{ id: null }], false).then((parsed) => {
        if (parsed === null) {
          sendJson(res, 500, {
            jsonrpc: '2.0',
            id: null,
            error: { code: -32603, message: 'server exited' },
          });
        } else {
          sendJson(res, statusFor(parsed), parsed);
        }
      });
      child.stdin.write(raw.replace(/\r?\n/g, ' ') + '\n');
      return;
    }

    const mismatch = headerMismatch(message, req.headers);
    if (mismatch) {
      sendJson(res, 400, mismatch);
      return;
    }

    const requests = requestsOf(message);
    if (requests.length === 0) {
      child.stdin.write(JSON.stringify(message) + '\n');
      res.writeHead(202);
      res.end();
      return;
    }

    waitForRequests(requests, Array.isArray(message)).then((parsed) => {
      if (parsed === null) {
        sendJson(res, 500, {
          jsonrpc: '2.0',
          id: null,
          error: { code: -32603, message: 'server exited' },
        });
        return;
      }
      sendJson(res, statusFor(parsed), parsed);
    });
    child.stdin.write(JSON.stringify(message) + '\n');
  });
});

server.listen(0, '127.0.0.1', () => {
  const { port } = server.address();
  const url = `http://127.0.0.1:${port}/mcp`;
  if (urlFile) fs.writeFileSync(urlFile, url + '\n');
  else console.log(url);
});

function stop() {
  try { child.kill('SIGTERM'); } catch {}
  server.close(() => process.exit(0));
  setTimeout(() => process.exit(0), 200).unref();
}
process.on('SIGTERM', stop);
process.on('SIGINT', stop);
