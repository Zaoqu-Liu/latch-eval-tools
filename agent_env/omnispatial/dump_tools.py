"""Write the OmniSpatial tool list (name, description, input schema) as JSON, by asking `omnispatial mcp` over stdio.

Used at image build time: pi has no MCP client, so the agent reads this file to learn each tool's parameters and runs the tool with
`omnispatial call`. usage: python dump_tools.py OUT.json
"""
import json
import os
import subprocess
import sys

env = dict(os.environ, OMNISPATIAL_NO_PREINSTALL="1")
proc = subprocess.Popen(["omnispatial", "mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)


def send(msg):
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()


def read_response(want_id):
    for line in proc.stdout:
        line = line.strip()
        if not line.startswith("{"):
            continue
        msg = json.loads(line)
        if msg.get("id") == want_id:
            return msg
    raise SystemExit("omnispatial mcp closed its output before answering")


send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
      "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "dump_tools", "version": "1"}}})
read_response(1)
send({"jsonrpc": "2.0", "method": "notifications/initialized"})
tools, cursor, n = [], None, 2
while True:
    send({"jsonrpc": "2.0", "id": n, "method": "tools/list", "params": ({"cursor": cursor} if cursor else {})})
    result = read_response(n)["result"]
    tools += [{"name": t["name"], "description": t.get("description", ""), "inputSchema": t.get("inputSchema", {})} for t in result["tools"]]
    cursor = result.get("nextCursor")
    n += 1
    if not cursor:
        break
proc.stdin.close()
proc.terminate()
json.dump(tools, open(sys.argv[1], "w"), indent=1)
print(f"{len(tools)} tools written to {sys.argv[1]}")
