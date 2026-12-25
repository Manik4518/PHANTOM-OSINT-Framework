#!/usr/bin/env bash
# ╔══════════════════════════════════════════════════════════╗
# ║         PHANTOM OSINT — Kali Linux Setup Script          ║
# ╚══════════════════════════════════════════════════════════╝

RED='\033[91m'
GREEN='\033[92m'
YELLOW='\033[93m'
CYAN='\033[96m'
BOLD='\033[1m'
RESET='\033[0m'
DIM='\033[2m'

echo -e "\n${RED}${BOLD}"
echo "  ██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗"
echo "  ██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║"
echo "  ██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║"
echo "  ██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║"
echo "  ██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║"
echo "  ╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝"
echo -e "${RESET}${DIM}              OSINT Framework — Kali Linux Setup${RESET}"
echo -e "${YELLOW}  ─────────────────────────────────────────────────────────${RESET}\n"

echo -e "${CYAN}  [*] Checking system...${RESET}"

# Check if running as root or has sudo
if [ "$EUID" -ne 0 ]; then
    SUDO="sudo"
    echo -e "${YELLOW}  [!] Not root — will use sudo for package installs${RESET}"
else
    SUDO=""
    echo -e "${GREEN}  [+] Running as root${RESET}"
fi

# Check Python3
if command -v python3 &>/dev/null; then
    PY_VER=$(python3 --version 2>&1)
    echo -e "${GREEN}  [+] Python found: ${PY_VER}${RESET}"
else
    echo -e "${RED}  [-] Python3 not found! Installing...${RESET}"
    $SUDO apt-get install -y python3 python3-pip 2>/dev/null
fi

# Check pip
if ! command -v pip3 &>/dev/null; then
    echo -e "${YELLOW}  [!] pip3 missing — installing...${RESET}"
    $SUDO apt-get install -y python3-pip 2>/dev/null
fi

# Install system packages
echo -e "\n${CYAN}  [*] Installing system dependencies...${RESET}"
PACKAGES=(
    "dnsutils"       # dig, nslookup
    "traceroute"     # traceroute
    "whois"          # whois lookups
    "nmap"           # optional nmap integration
    "curl"           # http testing
    "netcat-openbsd" # nc utility
)

for pkg in "${PACKAGES[@]}"; do
    if dpkg -l "$pkg" &>/dev/null 2>&1; then
        echo -e "  ${GREEN}[✓]${RESET} ${pkg} already installed"
    else
        echo -e "  ${YELLOW}[↓]${RESET} Installing ${pkg}..."
        $SUDO apt-get install -y "$pkg" -qq 2>/dev/null && \
            echo -e "  ${GREEN}[✓]${RESET} ${pkg} installed" || \
            echo -e "  ${RED}[✗]${RESET} Failed to install ${pkg}"
    fi
done

# Make phantom.py executable
echo -e "\n${CYAN}  [*] Configuring Phantom...${RESET}"
chmod +x phantom.py
echo -e "  ${GREEN}[✓]${RESET} phantom.py is now executable"

# Create global symlink
if [ -w /usr/local/bin ]; then
    ln -sf "$(pwd)/phantom.py" /usr/local/bin/phantom 2>/dev/null && \
        echo -e "  ${GREEN}[✓]${RESET} Linked to /usr/local/bin/phantom (run 'phantom' anywhere)" || true
else
    $SUDO ln -sf "$(pwd)/phantom.py" /usr/local/bin/phantom 2>/dev/null && \
        echo -e "  ${GREEN}[✓]${RESET} Linked to /usr/local/bin/phantom (run 'phantom' anywhere)" || true
fi

# Create .desktop entry for Kali menu
echo -e "\n${CYAN}  [*] Creating desktop shortcut...${RESET}"
DESKTOP_FILE="/usr/share/applications/phantom-osint.desktop"
$SUDO bash -c "cat > $DESKTOP_FILE" 2>/dev/null <<DESKTOP
[Desktop Entry]
Version=1.0
Type=Application
Name=Phantom OSINT
Comment=Open Source Intelligence Framework
Exec=bash -c 'cd $(pwd) && python3 phantom.py; read'
Icon=kali-menu
Terminal=true
Categories=Network;Security;
Keywords=osint;recon;security;hacking;
DESKTOP

if [ -f "$DESKTOP_FILE" ]; then
    echo -e "  ${GREEN}[✓]${RESET} Desktop entry created"
fi

# Final summary
echo -e "\n${YELLOW}  ╔══════════════════════════════════════════════════════╗${RESET}"
echo -e "${YELLOW}  ║${RESET}            ${BOLD}PHANTOM SETUP COMPLETE${RESET}                  ${YELLOW}║${RESET}"
echo -e "${YELLOW}  ╠══════════════════════════════════════════════════════╣${RESET}"
echo -e "${YELLOW}  ║${RESET}  ${GREEN}Run from anywhere:${RESET}  phantom                       ${YELLOW}║${RESET}"
echo -e "${YELLOW}  ║${RESET}  ${GREEN}Run directly:${RESET}       python3 phantom.py            ${YELLOW}║${RESET}"
echo -e "${YELLOW}  ║${RESET}  ${GREEN}With target:${RESET}        python3 phantom.py            ${YELLOW}║${RESET}"
echo -e "${YELLOW}  ╠══════════════════════════════════════════════════════╣${RESET}"
echo -e "${YELLOW}  ║${RESET}  ${RED}For educational and authorized use only!${RESET}        ${YELLOW}║${RESET}"
echo -e "${YELLOW}  ╚══════════════════════════════════════════════════════╝${RESET}"
echo
