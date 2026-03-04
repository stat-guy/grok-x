#!/usr/bin/env bash
# install.sh — Installer for the grok-x Claude Code skill
# https://github.com/stat-guy/grok-x

set -e

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
REPO_RAW="https://raw.githubusercontent.com/stat-guy/grok-x/main"
SKILL_DIR="${HOME}/.claude/skills/grok-x"
VENV_DIR="${SKILL_DIR}/.venv"
FILES=("SKILL.md" "grok_x.py")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
info()    { printf '\033[1;34m[grok-x]\033[0m %s\n' "$*"; }
success() { printf '\033[1;32m[grok-x]\033[0m %s\n' "$*"; }
warn()    { printf '\033[1;33m[grok-x]\033[0m %s\n' "$*"; }
die()     { printf '\033[1;31m[grok-x] ERROR:\033[0m %s\n' "$*" >&2; exit 1; }

# ---------------------------------------------------------------------------
# Preflight checks
# ---------------------------------------------------------------------------
info "Checking prerequisites..."

command -v python3 &>/dev/null || die "python3 is required but was not found in PATH."

# Pick a downloader (curl preferred, fall back to wget)
if command -v curl &>/dev/null; then
    download() { curl -fsSL "$1" -o "$2"; }
    DOWNLOADER="curl"
elif command -v wget &>/dev/null; then
    download() { wget -q "$1" -O "$2"; }
    DOWNLOADER="wget"
else
    die "Neither curl nor wget is available. Please install one and re-run."
fi

info "Using ${DOWNLOADER} for downloads."

# ---------------------------------------------------------------------------
# Create (or update) the skill directory
# ---------------------------------------------------------------------------
if [[ -d "${SKILL_DIR}" ]]; then
    warn "Directory ${SKILL_DIR} already exists — updating files."
else
    info "Creating ${SKILL_DIR}..."
    mkdir -p "${SKILL_DIR}"
fi

# ---------------------------------------------------------------------------
# Download skill files
# ---------------------------------------------------------------------------
for file in "${FILES[@]}"; do
    info "Downloading ${file}..."
    download "${REPO_RAW}/${file}" "${SKILL_DIR}/${file}"
done

# ---------------------------------------------------------------------------
# Set up Python virtual environment
# ---------------------------------------------------------------------------
if [[ -d "${VENV_DIR}" ]]; then
    warn "Virtual environment already exists at ${VENV_DIR} — skipping creation."
else
    info "Creating Python virtual environment at ${VENV_DIR}..."
    python3 -m venv "${VENV_DIR}"
fi

info "Installing openai package into the virtual environment..."
"${VENV_DIR}/bin/pip" install --quiet --upgrade openai

# ---------------------------------------------------------------------------
# Permissions
# ---------------------------------------------------------------------------
info "Making grok_x.py executable..."
chmod +x "${SKILL_DIR}/grok_x.py"

# ---------------------------------------------------------------------------
# Done
# ---------------------------------------------------------------------------
success "Installation complete!"
echo
echo "  Skill location : ${SKILL_DIR}"
echo "  Venv           : ${VENV_DIR}"
echo
echo "Next steps:"
echo "  1. Add your xAI API key to ~/.claude/settings.json:"
echo '     {'
echo '       "env": {'
echo '         "XAI_API_KEY": "xai-YOUR_KEY_HERE"'
echo '       }'
echo '     }'
echo
echo "  2. In Claude Code, use the skill with:"
echo "     /grok-x \"your search query\""
echo
echo "  Get an API key at: https://console.x.ai/"
