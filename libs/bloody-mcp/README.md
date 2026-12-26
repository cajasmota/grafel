# bloody-mcp

The MCP protocol for servers in Blood. It answers one JSON-RPC 2.0 line at a time, in the modern era
(protocol version `2026-07-28`, per-request `_meta`) and the legacy era (`initialize`, `ping`), for
`tools/list`, `tools/call` and `server/discover`. Tools and their input schemas come in as data, and a
callback runs the named tool with its raw JSON arguments.

It can do:

- answer `initialize`, `ping`, `server/discover`, `tools/list` and `tools/call`;
- serve requests and notifications, returning `None` for notifications and responses;
- escape text, check the request shape and return standard JSON-RPC errors, including unknown tools
  and unsupported protocol versions.

It cannot do:

- transport: read lines from a socket or stdio, handle framing or sessions;
- client requests, resources, prompts, sampling or logging;
- decide what a tool does: the callback returns its text and error flag.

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
