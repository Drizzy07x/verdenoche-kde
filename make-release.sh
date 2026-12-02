#!/usr/bin/env bash
# Builds the archives to upload to the KDE Store (store.kde.org) into dist/.
# Each Store category gets its own archive; verdenoche-kde-<version>.tar.gz has everything.
set -euo pipefail
cd "$(dirname "$0")"
VERSION="${1:-1.0}"
OUT=dist
rm -rf "$OUT" && mkdir -p "$OUT"

pack() { # archive-name  paths...
    local name=$1; shift
    tar --owner=0 --group=0 --sort=name -czf "$OUT/$name-$VERSION.tar.gz" "$@"
    echo "  $OUT/$name-$VERSION.tar.gz"
}

echo "Packing release $VERSION"
pack VerdeNoche-global-theme -C look-and-feel org.verdenoche.desktop
pack VerdeDia-global-theme   -C look-and-feel org.verdedia.desktop
pack VerdeNoche-plasma-theme -C desktoptheme VerdeNoche VerdeDia
pack VerdeNoche-aurorae      -C aurorae VerdeNoche VerdeDia
pack VerdeNoche-color-schemes -C color-schemes VerdeNoche.colors VerdeDia.colors
pack VerdeNoche-konsole      -C konsole VerdeNoche.colorscheme VerdeDia.colorscheme VerdeNoche.profile VerdeDia.profile
pack Verde-wallpaper         -C wallpapers Verde
pack VerdeNoche-cursors      -C cursors VerdeNoche-cursors
pack VerdeNoche-icons        -C icons VerdeNoche VerdeDia
pack VerdeNoche-switcher     -C windowswitcher verdenoche
pack VerdeNoche-sddm         -C sddm verdenoche
pack VerdeNoche-kvantum      -C kvantum VerdeNoche VerdeDia LICENSE
pack VerdeNoche-plymouth     -C plymouth verdenoche
# Browser themes: Chrome folders (load unpacked) and the Firefox .xpi (zip of the manifest)
pack VerdeNoche-chrome       -C browser/chrome VerdeNoche VerdeDia
python3 -c "import sys,zipfile; z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED); z.write(sys.argv[2],'manifest.json'); z.close()" \
    "$OUT/verdenoche-firefox-$VERSION.xpi" browser/firefox/verdenoche/manifest.json
echo "  $OUT/verdenoche-firefox-$VERSION.xpi"
git archive --format=tar.gz --prefix="verdenoche-kde-$VERSION/" -o "$OUT/verdenoche-kde-$VERSION.tar.gz" HEAD
echo "  $OUT/verdenoche-kde-$VERSION.tar.gz"
