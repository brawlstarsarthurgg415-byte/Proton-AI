#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
REPO="https://github.com/brawlstarsarthurgg415-byte/Proton-AI.git"
BRANCH="Proton-IA-Kaggle-V1-beta"; DEST="$HOME/Proton-AI"
echo "== Instalador Proton IA Beta para Termux =="
pkg update -y; pkg install -y python git curl
if [ -d "$DEST/.git" ]; then
 git -C "$DEST" fetch --depth 1 origin "$BRANCH"
 git -C "$DEST" checkout -B "$BRANCH" FETCH_HEAD
else
 git clone --depth 1 --filter=blob:none --sparse --branch "$BRANCH" "$REPO" "$DEST"
 git -C "$DEST" sparse-checkout set termux
fi
mkdir -p "$HOME/.local/bin"; chmod +x "$DEST/termux/proton" "$DEST/termux/install.sh"
ln -sf "$DEST/termux/proton" "$HOME/.local/bin/proton"
if ! grep -q 'HOME/.local/bin' "$HOME/.bashrc" 2>/dev/null; then echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"; fi
echo "Instalação concluída. Execute: source ~/.bashrc && proton help"
echo "Depois de iniciar o relay Kaggle: proton connect"
