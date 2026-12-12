#!/usr/bin/env bash
# Install or update the Veritas skill for Claude Code.
#   curl -fsSL https://raw.githubusercontent.com/koffih/claude-skill-veritas/main/install.sh | bash
# Options: --project (install in ./.claude/skills)  --uninstall  --service (also start the register service, user systemd)
set -euo pipefail
NAME="veritas"; REPO="koffih/claude-skill-veritas"; BASE="${SKILLS_DIR:-$HOME/.claude/skills}"; MODE=install; SERVICE=0
for a in "$@"; do case "$a" in --project) BASE="$PWD/.claude/skills";; --uninstall) MODE=uninstall;; --service) SERVICE=1;;
  -h|--help) sed -n 2,4p "$0"; exit 0;; *) echo "unknown option: $a" >&2; exit 2;; esac; done
T="$BASE/$NAME"
if [ "$MODE" = uninstall ]; then rm -rf "$T"; echo "removed $T"; exit 0; fi
mkdir -p "$BASE"
if [ -d "$T/.git" ]; then git -C "$T" pull --ff-only -q && echo "updated $T"; else git clone -q --depth 1 "https://github.com/$REPO.git" "$T" && echo "installed $T"; fi
mkdir -p "$HOME/.local/bin"; ln -sf "$T/scripts/veritas" "$HOME/.local/bin/veritas"
if [ "$SERVICE" = 1 ]; then
  mkdir -p "$HOME/.config/veritas" "$HOME/.config/systemd/user"
  if [ ! -f "$HOME/.config/veritas/cles.env" ]; then
    { echo "VERITAS_CLE_ADMIN=$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')"; echo "VERITAS_CLE_AGENTS=$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')"; } > "$HOME/.config/veritas/cles.env"; chmod 600 "$HOME/.config/veritas/cles.env"; fi
  printf '[Unit]\nDescription=Veritas register\n[Service]\nExecStart=/usr/bin/python3 -I %s/service/serveur.py\nRestart=always\n[Install]\nWantedBy=default.target\n' "$T" > "$HOME/.config/systemd/user/veritas.service"
  systemctl --user daemon-reload; systemctl --user enable --now veritas; echo "service on http://127.0.0.1:8471/veritas/"
  echo "corpus: python3 $T/corpus/fetch.py   (official texts, a few minutes)"
fi
