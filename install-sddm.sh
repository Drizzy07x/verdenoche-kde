#!/usr/bin/env bash
# Installs the SDDM login theme (requires sudo).
# Usage: ./install-sddm.sh          install and enable
#        ./install-sddm.sh --test   preview it in a window
set -euo pipefail
cd "$(dirname "$0")"

if [[ "${1:-}" == "--test" ]]; then
    exec sddm-greeter-qt6 --test-mode --theme "$PWD/sddm/verdenoche"
fi

sudo rm -rf /usr/share/sddm/themes/verdenoche
sudo cp -r sddm/verdenoche /usr/share/sddm/themes/verdenoche
sudo mkdir -p /etc/sddm.conf.d
printf '[Theme]\nCurrent=verdenoche\n' | sudo tee /etc/sddm.conf.d/verdenoche.conf >/dev/null
echo "SDDM theme installed and enabled. You will see it at the next login."
