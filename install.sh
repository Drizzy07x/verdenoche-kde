#!/usr/bin/env bash
# Installs VerdeNoche / VerdeDía for the current user (~/.local/share).
# Usage: ./install.sh [--dark | --light | --auto | --no-auto | --kvantum | --no-kvantum]
set -euo pipefail
cd "$(dirname "$0")"
D="${XDG_DATA_HOME:-$HOME/.local/share}"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}"

copy() { # source destination
    rm -rf "$2"
    mkdir -p "$(dirname "$2")"
    cp -r "$1" "$2"
    echo "  → $2"
}

echo "Installing VerdeNoche into $D"
mkdir -p "$D/color-schemes" "$D/konsole"
for v in VerdeNoche VerdeDia; do
    cp "color-schemes/$v.colors" "$D/color-schemes/" && echo "  → $D/color-schemes/$v.colors"
    cp "konsole/$v.colorscheme" "konsole/$v.profile" "$D/konsole/" && echo "  → $D/konsole/$v.colorscheme, $v.profile"
    copy "desktoptheme/$v" "$D/plasma/desktoptheme/$v"
    copy "aurorae/$v" "$D/aurorae/themes/$v"
    rm -rf "$D/wallpapers/$v"   # old per-variant wallpapers (now a single "Verde" package)
done
copy wallpapers/Verde "$D/wallpapers/Verde"
copy look-and-feel/org.verdenoche.desktop "$D/plasma/look-and-feel/org.verdenoche.desktop"
copy look-and-feel/org.verdedia.desktop "$D/plasma/look-and-feel/org.verdedia.desktop"
copy cursors/VerdeNoche-cursors "$D/icons/VerdeNoche-cursors"
copy icons/VerdeNoche "$D/icons/VerdeNoche"
copy icons/VerdeDia "$D/icons/VerdeDia"
copy windowswitcher/verdenoche "$D/kwin/tabbox/verdenoche"
# Some Plasma/libXcursor setups only look for cursor themes in ~/.icons
mkdir -p "$HOME/.icons" && ln -sfn "$D/icons/VerdeNoche-cursors" "$HOME/.icons/VerdeNoche-cursors"
if [[ -d kvantum/VerdeNoche ]]; then
    for v in VerdeNoche VerdeDia; do copy "kvantum/$v" "${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum/$v"; done
fi
# Konsole: use our profile unless the user already picked a default one
if [[ -z "$(kreadconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile)" ]]; then
    kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile VerdeNoche.profile
fi
# verdenoche-sync: Kvantum and Konsole follow the day/night switch
mkdir -p "$HOME/.local/bin" "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
install -m 755 bin/verdenoche-sync "$HOME/.local/bin/verdenoche-sync" && echo "  → $HOME/.local/bin/verdenoche-sync"
cp systemd/verdenoche-sync.path systemd/verdenoche-sync.service "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/"
if systemctl --user daemon-reload 2>/dev/null; then
    systemctl --user enable --now verdenoche-sync.path >/dev/null 2>&1 || true
fi
# Clear SVG caches so Plasma and KWin pick up the new graphics
rm -f "$CACHE"/plasma_theme_Verde*.kcache
rm -rf "$CACHE"/ksvg-elements*
rm -f "$CACHE"/icon-cache.kcache

pair() {
    # Tell Plasma which themes are the light/dark pair, so the "Dark Mode" toggle
    # in Brightness & Color switches between VerdeDía and VerdeNoche (not Breeze)
    kwriteconfig6 --file kdeglobals --group KDE --key DefaultLightLookAndFeel org.verdedia.desktop
    kwriteconfig6 --file kdeglobals --group KDE --key DefaultDarkLookAndFeel org.verdenoche.desktop
}

apply() { # global-theme-package  decoration
    pair
    lookandfeeltool --apply "$1"
    "$HOME/.local/bin/verdenoche-sync"
    # Switching to Breeze and back forces KWin to reload the Aurorae SVGs
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
    qdbus6 org.kde.KWin /KWin reconfigure 2>/dev/null || true
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__$2"
    qdbus6 org.kde.KWin /KWin reconfigure 2>/dev/null || true
    # The "Verde" wallpaper switches between its light and dark images by itself
    plasma-apply-wallpaperimage "$D/wallpapers/Verde" || true
    plasma-apply-cursortheme VerdeNoche-cursors >/dev/null 2>&1 || true
    switcher
    gtk_accent
}

switcher() {
    # Alt+Tab: the VerdeNoche window switcher
    kwriteconfig6 --file kwinrc --group TabBox --key LayoutName verdenoche
    qdbus6 org.kde.KWin /KWin reconfigure 2>/dev/null || true
}

gtk_accent() {
    # GTK3 apps follow the KDE color scheme through Breeze-GTK.
    # GTK4/libadwaita apps only take an accent color, so make it green.
    if command -v gsettings >/dev/null; then
        gsettings set org.gnome.desktop.interface accent-color green 2>/dev/null || true
    fi
}

case "${1:-}" in
    --apply|--dark)
        echo "Applying VerdeNoche (dark)…"
        apply org.verdenoche.desktop VerdeNoche
        ;;
    --light)
        echo "Applying VerdeDía (light)…"
        apply org.verdedia.desktop VerdeDia
        ;;
    --auto)
        echo "Enabling automatic switching: VerdeDía by day, VerdeNoche by night…"
        pair
        kwriteconfig6 --file kdeglobals --group KDE --key AutomaticLookAndFeel --type bool true
        qdbus6 org.kde.kded6 /kded org.kde.kded6.loadModule lookandfeelautoswitcher >/dev/null 2>&1 || true
        qdbus6 org.kde.kded6 /kded org.kde.kded6.reconfigure >/dev/null 2>&1 || true
        plasma-apply-wallpaperimage "$D/wallpapers/Verde" || true
        gtk_accent
        echo "The schedule comes from System Settings → Display & Monitor → Night Light"
        echo "(location or sunrise/sunset). To turn it off: ./install.sh --no-auto"
        ;;
    --kvantum)
        # Rounder Qt controls through Kvantum (needs the kvantum-qt6 package)
        variant=VerdeNoche
        [[ "$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)" == VerdeDia ]] && variant=VerdeDia
        mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum"
        printf '[General]\ntheme=%s\n' "$variant" > "${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum/kvantum.kvconfig"
        kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum
        echo "Kvantum enabled with $variant. Restart open apps to see it. Undo: ./install.sh --no-kvantum"
        echo "It follows the day/night switch automatically (new apps get the new variant)."
        ;;
    --no-kvantum)
        kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
        echo "Back to the Breeze widget style. Restart open apps to see it."
        ;;
    --no-auto)
        kwriteconfig6 --file kdeglobals --group KDE --key AutomaticLookAndFeel --type bool false
        qdbus6 org.kde.kded6 /kded org.kde.kded6.reconfigure >/dev/null 2>&1 || true
        echo "Automatic switching disabled."
        ;;
    "")
        echo
        echo "Installed. Pick it in System Settings → Global Theme, or run:"
        echo "  ./install.sh --dark     VerdeNoche"
        echo "  ./install.sh --light    VerdeDía"
        echo "  ./install.sh --auto     light by day, dark by night"
        echo "  ./install.sh --kvantum  rounder Qt controls (optional, needs Kvantum)"
        ;;
    *)
        echo "Unknown option: $1" >&2; exit 1 ;;
esac
echo "Browsers: see browser/README.md for the Chrome and Firefox themes."
echo "Login screen (needs root): ./install-sddm.sh   Boot splash (needs root): ./install-plymouth.sh"
