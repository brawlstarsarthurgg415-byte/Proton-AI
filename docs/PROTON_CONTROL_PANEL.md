# Proton Control Panel

The web panel is developed on `feature/proton-control-panel`.

## Start on Termux

From the repository checkout:

```bash
git fetch origin
git checkout feature/proton-control-panel
git pull origin feature/proton-control-panel
python -m pip install -e . --no-deps
proton
```

The CLI starts the panel API on loopback port 8787. Open `http://127.0.0.1:8787` in the phone browser. Change the port with `PROTON_CONTROL_PORT` if necessary. The panel is local-only by default and is not exposed to the LAN.

## Implemented in this branch

- Responsive chat workspace with multiple browser-side conversations (stored in browser localStorage).
- Model ID/provider preference and effort levels (fraco, normal, medio, alto, max).
- Agent combo presets (balanced, developer, research, offline) passed as guidance to the configured online model.
- Built-in Markdown skills: GitHub, research, code review, project builder and MCP guidance. Users can enable/disable them.
- Upload of Markdown skills and ZIP plugin packages to a private quarantine directory. Markdown skills can be enabled; ZIP packages remain quarantined and are not executed.
- MCP Streamable HTTP connection by URL, optional Bearer token, initialize/tools/list, visible tool schemas and explicit manual tools/call actions.
- Limited top-level listing of the private Proton data directory.

## Important limits

- Chat uses the configured OpenAI-compatible/9Router provider. The model selector stores a model ID; it does not download model weights.
- The effort setting changes instructions sent to the model; it cannot guarantee extra compute or deeper internal reasoning.
- The local GGUF/neural inference engine is not wired to this web chat yet. Choosing Local reports that clearly.
- MCP support currently targets Streamable HTTP and optional Bearer authentication. OAuth flows and stdio-only MCP servers are not implemented here. Connect only servers you trust; every connection can expose powerful tools.
- MCP tools are listed and called manually from the MCP page. The model does not autonomously invoke MCP tools in chat yet.
- GitHub skill provides workflow guidance. Actual GitHub operations require connecting a trusted GitHub MCP server and selecting its tools. Publishing changes should require user approval.
- ZIP plugins are not installed or executed. Only uploaded Markdown skills can be activated in this version.
- Web terminal execution is disabled. This avoids exposing an unrestricted shell through the browser.
- Browser chat history is local to that browser. Server-side model history is in process memory and resets when Proton exits.

## Security

- HTTP service binds to `127.0.0.1` only.
- Provider and MCP Bearer credentials are stored in the private Proton config file with mode 0600 where supported.
- Uploads are size-limited; ZIP paths, symlinks, entry count and extracted size are checked. ZIPs stay in quarantine.
- Uploaded Markdown is included only after the user enables the skill. Treat its contents as untrusted guidance.
- MCP tool calls require an explicit click. Review tool schemas and arguments before execution.
- No arbitrary terminal command route is exposed.