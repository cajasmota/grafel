# bloody-mcp

The MCP protocol for servers in Blood. It answers one JSON-RPC 2.0 line at a time, in the modern era
(protocol version `2026-07-28`, per-request `_meta`) and the legacy era (`initialize`, `ping`), for
`tools/list`, `tools/call` and `server/discover`. Tools and their input schemas come in as data, and a
callback runs the named tool with its raw JSON arguments.

It can do:

- answer `initialize`, `ping`, `server/discover`, `tools/list` and `tools/call`;
- serve requests and notifications, returning `None` for notifications and responses;
- escape text, check the request shape and return standard JSON-RPC errors, including unknown tools
  and unsupported protocol versions;
- check a server once with `check_server`; it returns a clear message when a tool's input schema is
  not a JSON object.

It cannot do:

- transport: read lines from a socket or stdio, handle framing or sessions;
- client requests, resources, prompts, sampling or logging;
- decide what a tool does: the callback returns its text and error flag;
- validate tool arguments against their schemas, or enforce access control, rate limits or output
  sanitizing: the program must do these (see "What the program must do").

## What the program must do

The library answers one line at a time and keeps no session state. The program that owns the
transport loop and the tools is responsible for the following.

### Lifecycle

In the legacy versions (2024-11-05 through 2025-11-25), `initialize` must be the first request and
the other requests must wait for `notifications/initialized`. Keep the session state in the program
and refuse other legacy requests before `initialize`; the library answers each line on its own and
always answers `initialize` and `ping`. The modern version (2026-07-28) carries its version in every
request's `_meta`, so it needs no session order.

### Schemas

`Tool.schema` is JSON text written compactly (whitespace outside strings removed) into `tools/list` so
one answer stays on one line. Make it a valid JSON Schema object in its declared or default dialect
(JSON Schema 2020-12 when `$schema` is absent), return an error for an unsupported dialect, never
fetch network `$ref` values, reject unresolved external `$ref` values and bound validation work. Call
`check_server(server)` once after making the server; it returns a clear message unless every schema
is a JSON object (not null or another JSON value). The library does not validate schemas beyond
that.

### Tool inputs and safety

The `run` callback receives the tool's name and its raw JSON arguments (an object; the library
checks that much). The program has each tool's `schema` in its own `Server.tools` (or its own tool
list) and must validate the arguments against that schema, or have the tool do it, before acting.
It must also enforce access control, rate-limit invocations and sanitize outputs. On a bad input,
return `ToolOut { text: "...", bad: true }` so the client gets `isError: true`.

Requires Blood `0.0.23`. It has no `ffi` block and needs no C files.

## Example

Start with an empty folder and clone this library into it as `bloody-mcp`:

```sh
git clone <repository-url> bloody-mcp
```

Create `workspace.blood`:

```blood
Workspace {
    members: [".", "bloody-mcp"]
    toolchain: "0.0.23"
}
```

Create `package.blood`:

```blood
Package {
    name: "example"
    entry: "bloody.mcp.example.main"
    deps: [Dep { name: "bloody_mcp", source: .Path { path: "bloody-mcp" } }]
}
```

Create `main.blood`:

```blood
namespace bloody.mcp.example

pub fn main() -> u8 needs { std.sys.Stdio } {
    let tools: Vec<bloody.mcp.Tool> = [
        bloody.mcp.Tool { name: "echo", description: "Echoes its arguments.", schema: "{\"type\":\"object\"}" },
    ]
    let server = bloody.mcp.Server { name: "example", version: "1", instructions: "Try the echo tool.", tools }
    match bloody.mcp.check_server(server) {
        .Some(why) => {
            std.sys.Stdio.eprintln("server: $why")
            return 1
        },
        .None => {},
    }
    let line = "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/call\",\"params\":{\"name\":\"echo\",\"arguments\":{\"text\":\"hi\"}}}"
    let out = bloody.mcp.answer(server, std.bytes.of_str(line), { name, args =>
        bloody.mcp.ToolOut { text: "${name}: ${args.len()} bytes", bad: false }
    })
    let text = match out {
        .Some(s) => "${s}\n",
        .None => "no answer\n",
    }
    let ok = try { std.sys.Stdio.write_out(std.bytes.of_str(text))?; true } catch { std.sys.IoError { .. } => false }
    if ok { 0 } else { 1 }
}
```

Build and run it from the same folder:

```sh
blood build bloody.mcp.example.main -o example-bin
./example-bin
```

It prints:

```json
{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"echo: 13 bytes"}],"isError":false}}
```

The same program is in `example/` and is built and run by `tools/check.sh`.
