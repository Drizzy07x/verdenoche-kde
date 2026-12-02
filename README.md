# VerdeNoche / VerdeDía

A complete theme for **KDE Plasma 6** with the green (`#73ba25`) and teal (`#35b9ab`)
accents of openSUSE. It comes in two variants, **VerdeNoche** (dark) and **VerdeDía**
(light), and Plasma can switch between them automatically by time of day.

![VerdeNoche](screenshots/desktop-dark.png)
![VerdeDía](screenshots/desktop-light.png)

## What is included

| Component | Path | Notes |
|---|---|---|
| Global themes | `look-and-feel/` | `org.verdenoche.desktop` and `org.verdedia.desktop` |
| Color schemes | `color-schemes/` | Text contrast ≥ 4.5:1 in both variants |
| Plasma theme | `desktoptheme/` | Own panel, popup, tooltip and task-indicator graphics with rounded corners and a thin green border; pill switches, sliders, radio buttons and a rounded green highlight for lists and menus; everything else falls back to Breeze |
| Window decoration (Aurorae) | `aurorae/` | Green top edge on the active window, pixel-aligned 24 px buttons, red close button |
| Wallpaper | `wallpapers/Verde` | One package with a light and a dark image; Plasma picks the right one |
| Icons | `icons/` | Breeze icons with two-tone folders (green body, teal tab); everything else comes from Breeze / Breeze Dark |
| Window switcher (Alt+Tab) | `windowswitcher/verdenoche` | Rounded cards with the app icon and title above the thumbnail; the selected window gets a green frame |
| Cursors | `cursors/VerdeNoche-cursors` | Breeze cursors with a dark green body and green busy animation (SVG + Xcursor) |
| Splash screen | `look-and-feel/org.verdenoche.desktop/contents/splash` | |
| Login screen (SDDM, Qt 6) | `sddm/verdenoche` | |
| Boot splash (Plymouth) | `plymouth/verdenoche` | Uses the `two-step` module |
| Kvantum theme (optional) | `kvantum/` | Rounder Qt controls, based on KvArc |
| Konsole color schemes and profiles | `konsole/` | Konsole uses the matching profile; new windows follow the day/night switch |
| Browser themes | `browser/` | Chrome themes and a Firefox theme with both variants; see [browser/README.md](browser/README.md) |

GTK apps: GTK 3 apps (Firefox, GIMP, LibreOffice…) follow the color scheme through
Breeze-GTK; GTK 4 / libadwaita apps get a green accent color.

Application menu:

| VerdeNoche | VerdeDía |
|---|---|
| ![Menu, VerdeNoche](screenshots/menu-dark.png) | ![Menu, VerdeDía](screenshots/menu-light.png) |

Window switcher (Alt+Tab):

![Window switcher, VerdeNoche](screenshots/switcher-dark.png)
![Window switcher, VerdeDía](screenshots/switcher-light.png)

| Login | Splash | Boot |
|---|---|---|
| ![Login](screenshots/login.png) | ![Splash](screenshots/splash.png) | ![Boot](screenshots/boot.png) |

![Kvantum](screenshots/kvantum.png)
![Cursors](screenshots/cursors.png)

## Install

```bash
git clone https://github.com/Drizzy07x/verdenoche-kde.git
cd verdenoche-kde
./install.sh            # copy everything to ~/.local/share
./install.sh --dark     # apply VerdeNoche
./install.sh --light    # apply VerdeDía
./install.sh --auto     # VerdeDía by day, VerdeNoche by night
./install.sh --no-auto  # turn the automatic switch off
./install.sh --kvantum  # optional: rounder controls (needs kvantum-qt6)
```

System-wide parts need root:

```bash
./install-sddm.sh --test   # preview the login screen in a window
./install-sddm.sh          # install the login screen
./install-plymouth.sh      # install the boot splash and rebuild the initrd
./install-plymouth.sh --remove
```

`./uninstall.sh` removes the per-user files. The schedule for `--auto` comes from
*System Settings → Display & Monitor → Night Light*.

## Building

All graphics are generated from the palettes in `build.py`:

```bash
python3 build.py && ./install.sh
```

Requirements: Python 3, `ksvgtopng` (KDE), ImageMagick. The cursor and Kvantum
themes are derived from the Breeze cursors and the KvArc themes installed on the
system (`breeze6-cursors`, `kvantum-themes`). `./make-release.sh` builds the
archives for the KDE Store into `dist/`.

## Known limitations

- In Plasma 6 the lock and logout screens belong to the Plasma shell, not to global
  themes, so they keep Breeze's layout (with this theme's colors).
- Kvantum and Konsole follow the day/night switch through a small user service
  (`verdenoche-sync.path`). New Konsole windows and newly started apps get the new
  variant; windows that are already open keep theirs. Konsole can also switch open
  windows if you turn on *Settings → Configure Konsole → General → Enable the security
  sensitive parts of the DBus API* (it is off by default for a reason: it lets other
  programs control your terminals).
- The panel corners are only visible with a floating panel.

## Changes

See [CHANGELOG.md](CHANGELOG.md). Releases with ready-made archives are on the
[Releases page](https://github.com/Drizzy07x/verdenoche-kde/releases).

## License

- Code and theme files: GPL-2.0-or-later (see `LICENSE`).
- Cursors: derived from KDE Breeze cursors, GPL-2.0-or-later.
- Kvantum theme: derived from Kvantum's KvArc themes, GPL-3.0-or-later (see `kvantum/LICENSE`).
- Wallpaper and logo: CC-BY-SA-4.0.
