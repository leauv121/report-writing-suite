#!/bin/sh
#
# report-writing-suite — Cross-Platform Installer
#
# Auto-detects the current platform and installs the skill suite.
#

set -eu

SKILL_NAME="report-writing-suite"
SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"

# Detect platform
detect_platform() {
    if [ -d "$HOME/.claude/skills" ] || [ -d ".claude/skills" ]; then
        echo "claude-code"
    elif [ -d "$HOME/.config/goose/skills" ]; then
        echo "goose"
    elif [ -d "$HOME/.gemini/skills" ]; then
        echo "gemini"
    elif [ -d "$HOME/.config/opencode/skills" ]; then
        echo "opencode"
    else
        echo "universal"
    fi
}

# Install to a platform path
install_to() {
    local platform="$1"
    local target=""

    case "$platform" in
        claude-code)
            if [ -d "$HOME/.claude/skills" ]; then
                target="$HOME/.claude/skills/$SKILL_NAME"
            else
                target=".claude/skills/$SKILL_NAME"
            fi
            ;;
        opencode)
            target="$HOME/.config/opencode/skills/$SKILL_NAME"
            ;;
        goose)
            target="$HOME/.config/goose/skills/$SKILL_NAME"
            ;;
        gemini)
            target="$HOME/.gemini/skills/$SKILL_NAME"
            ;;
        cursor)
            target=".cursor/rules/$SKILL_NAME"
            ;;
        windsurf)
            target=".windsurf/rules/$SKILL_NAME"
            ;;
        copilot)
            target=".github/skills/$SKILL_NAME"
            ;;
        cline)
            target=".clinerules/$SKILL_NAME"
            ;;
        codex|universal|*)
            target="$HOME/.agents/skills/$SKILL_NAME"
            ;;
    esac

    echo "Installing to: $target"
    mkdir -p "$(dirname "$target")"
    rm -rf "$target"
    cp -R "$SKILL_DIR" "$target"
    echo "Done. Skill installed at: $target"
}

# Main
PLATFORM="${1:-$(detect_platform)}"

if [ "$PLATFORM" = "--all" ] || [ "$PLATFORM" = "-a" ]; then
    for p in claude-code opencode codex gemini goose; do
        install_to "$p" 2>/dev/null || true
    done
    echo "Installed to all detected platforms."
elif [ "$PLATFORM" = "--dry-run" ]; then
    echo "Would install to: $(detect_platform)"
    echo "Skill directory: $SKILL_DIR"
else
    install_to "$PLATFORM"
fi

echo ""
echo "To use, open a new session and type:"
echo "  /report-writing-suite 帮我写一份报告"
