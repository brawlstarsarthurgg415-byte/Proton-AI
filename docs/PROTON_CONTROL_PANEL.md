# Proton Control Panel

Initial foundation on branch `feature/proton-control-panel`.

## Languages
- HTML: semantic panel shell
- CSS: responsive visual system
- TypeScript: typed client interactions (compile to `control.js`)
- Python: loopback HTTP service and future Proton integration
- Rust: planned native supervisor/launcher integration

## Start (current scaffold)

The static client must be compiled from TypeScript to JavaScript before serving. The API currently exposes status and a constrained home-directory listing. Chat, model changes, plugin installation, MCP management and terminal execution are explicitly not implemented yet.

## Security boundaries
- Server binds to 127.0.0.1 only.
- Plugin uploads must be quarantined and reviewed before installation.
- MCP servers need explicit per-server permissions and private credential storage.
- Terminal access must use an allowlist and confirmation gate; no arbitrary remote shell.
- GitHub skill must use least-privilege credentials and require approval before publishing.
