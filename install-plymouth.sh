#!/usr/bin/env bash
# Installs the VerdeNoche Plymouth boot splash (requires sudo).
# Usage: ./install-plymouth.sh            install, enable and rebuild the initrd
#        ./install-plymouth.sh --remove   restore the previous theme
set -euo pipefail
cd "$(dirname "$0")"
CONF=/etc/plymouth/plymouthd.conf
DEST=/usr/share/plymouth/themes/verdenoche

rebuild_initrd() {
    echo "Rebuilding the initrd (this can take a minute)…"
    if command -v sdbootutil >/dev/null && [[ "$(. /etc/sysconfig/bootloader 2>/dev/null; echo "${LOADER_TYPE:-}")" == systemd-boot ]]; then
        sudo sdbootutil mkinitrd
    else
        sudo dracut --force --regenerate-all
    fi
}

set_theme() {
    sudo mkdir -p "$(dirname "$CONF")"
    if [[ -f "$CONF" ]] && grep -q '^Theme=' "$CONF"; then
        sudo sed -i "s/^Theme=.*/Theme=$1/" "$CONF"
    else
        printf '[Daemon]\nTheme=%s\n' "$1" | sudo tee -a "$CONF" >/dev/null
    fi
}

if [[ "${1:-}" == "--remove" ]]; then
    if [[ -f "$CONF.verdenoche-created" ]]; then
        sudo rm -f "$CONF" "$CONF.verdenoche-created"      # back to the distribution defaults
    elif [[ -f "$CONF.verdenoche-backup" ]]; then
        sudo mv "$CONF.verdenoche-backup" "$CONF"
    fi
    sudo rm -rf "$DEST"
    rebuild_initrd
    echo "Restored the previous boot splash."
    exit 0
fi

if [[ ! -e /usr/lib64/plymouth/two-step.so && ! -e /usr/lib/plymouth/two-step.so ]]; then
    echo "The Plymouth two-step plugin is missing (package plymouth-plugin-two-step)." >&2
    exit 1
fi
if [[ ! -f "$CONF" ]]; then
    sudo touch "$CONF.verdenoche-created"
elif [[ ! -f "$CONF.verdenoche-backup" && ! -f "$CONF.verdenoche-created" ]]; then
    sudo cp "$CONF" "$CONF.verdenoche-backup"
fi
sudo rm -rf "$DEST"
sudo cp -r plymouth/verdenoche "$DEST"
set_theme verdenoche
rebuild_initrd
echo "Boot splash installed. You will see it at the next boot."
