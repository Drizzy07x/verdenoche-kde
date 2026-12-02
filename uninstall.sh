#!/usr/bin/env bash
# Removes VerdeNoche / VerdeDía for the current user. It does not change the
# active theme: pick another global theme before uninstalling.
set -euo pipefail
D="${XDG_DATA_HOME:-$HOME/.local/share}"
C="${XDG_CONFIG_HOME:-$HOME/.config}"
for v in VerdeNoche VerdeDia; do
    rm -rf "$D/color-schemes/$v.colors" "$D/konsole/$v.colorscheme" \
           "$D/plasma/desktoptheme/$v" "$D/aurorae/themes/$v" "$D/wallpapers/$v" \
           "$C/Kvantum/$v"
done
rm -rf "$D/wallpapers/Verde" "$D/icons/VerdeNoche-cursors" "$D/icons/VerdeNoche" "$D/icons/VerdeDia" \
       "$D/kwin/tabbox/verdenoche" "$HOME/.icons/VerdeNoche-cursors" \
       "$D/plasma/look-and-feel/org.verdenoche.desktop" \
       "$D/plasma/look-and-feel/org.verdedia.desktop"
[[ "$(kreadconfig6 --file kwinrc --group TabBox --key LayoutName)" == verdenoche ]] && kwriteconfig6 --file kwinrc --group TabBox --key LayoutName --delete
echo "Removed VerdeNoche / VerdeDía from $D"
if [[ -d /usr/share/sddm/themes/verdenoche ]]; then
    echo "The SDDM theme is still installed. To remove it:"
    echo "  sudo rm -rf /usr/share/sddm/themes/verdenoche /etc/sddm.conf.d/verdenoche.conf"
fi
if [[ -d /usr/share/plymouth/themes/verdenoche ]]; then
    echo "The Plymouth theme is still installed. To remove it: sudo ./install-plymouth.sh --remove"
fi
