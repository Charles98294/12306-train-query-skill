#!/usr/bin/env python3
"""Call mcp-server-12306 via stdio JSON-RPC with non-blocking read."""
import sys, json, subprocess, os, time, threading

os.environ["PATH"] = os.path.expanduser("~/.local/bin") + ":" + os.environ.get("PATH", "")

INIT_MSGS = [
    {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"12306-skill","version":"1.0"}}},
    {"jsonrpc":"2.0","method":"notifications/initialized"},
]

def call_tools(calls, timeout=30):
    """
    Call one or more tools in a single MCP session.
    calls: list of (tool_name, arguments) tuples
    Returns: list of results (same order as calls), None for failures
    """
    proc = subprocess.Popen(
        ["mcp-server-12306"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        env={**os.environ}
    )

    messages = list(INIT_MSGS)
    for i, (tool_name, arguments) in enumerate(calls):
        messages.append({"jsonrpc":"2.0","id":10+i,"method":"tools/call","params":{"name":tool_name,"arguments":arguments}})

    stdin_data = "\n".join(json.dumps(m) for m in messages) + "\n"
    proc.stdin.write(stdin_data.encode())
    proc.stdin.flush()

    lines = []
    def read_output():
        for line in proc.stdout:
            lines.append(line.decode().strip())

    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    reader.join(timeout=timeout)
    proc.kill()

    results = [None] * len(calls)
    for line in lines:
        if not line:
            continue
        try:
            d = json.loads(line)
            rid = d.get("id", 0)
            idx = rid - 10
            if 0 <= idx < len(calls):
                content = d.get("result", {}).get("content", [])
                if content:
                    text = content[0].get("text", "")
                    try:
                        results[idx] = json.loads(text)
                    except:
                        results[idx] = text
        except json.JSONDecodeError:
            continue
    return results

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: query_12306.py <tool-name> '<json-args>' [interval_seconds]", file=sys.stderr)
        print("       query_12306.py batch '<json-array-of-calls>' [interval_seconds]", file=sys.stderr)
        sys.exit(1)

    mode = sys.argv[1]

    if mode == "batch":
        # Batch mode: multiple tool calls in one session
        # argv[2] = JSON array of [tool_name, arguments] pairs
        calls_raw = json.loads(sys.argv[2])
        calls = [(c[0], c[1]) for c in calls_raw]
        results = call_tools(calls)
        print(json.dumps(results, ensure_ascii=False))
    else:
        # Single tool call
        tool = mode
        args = json.loads(sys.argv[2])
        results = call_tools([(tool, args)])
        result = results[0]
        if result is not None:
            if isinstance(result, (dict, list)):
                print(json.dumps(result, ensure_ascii=False))
            else:
                print(result)
        else:
            print("ERROR: No response from 12306 server", file=sys.stderr)
            sys.exit(1)
