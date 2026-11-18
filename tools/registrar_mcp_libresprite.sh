#!/usr/bin/env bash
# Registra o servidor MCP do LibreSprite no Claude Desktop.
# Rode com o Claude Desktop FECHADO (ele regrava a config ao sair).
set -e
if pgrep -f -i "claude-desktop|/Claude/claude|claude.*electron" >/dev/null 2>&1 && pgrep -x claude-desktop >/dev/null 2>&1; then
  echo "Feche o Claude Desktop antes de rodar." ; exit 1
fi
F="$HOME/.config/Claude/claude_desktop_config.json"
cp "$F" "$F.bak"
python3 -I - "$F" <<'EOF'
import json, sys
p = sys.argv[1]
c = json.load(open(p))
c.setdefault("mcpServers", {})["libresprite"] = {
    "command": "/home/gule/.local/share/libresprite-mcp/venv/bin/python",
    "args": ["/home/gule/.local/share/libresprite-mcp/server.py"],
}
json.dump(c, open(p, "w"), indent=2)
print("OK:", list(c["mcpServers"]))
EOF
