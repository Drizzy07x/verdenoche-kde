# KDE Store listings

Archives come from `./make-release.sh <version>` (output in `dist/`).
Upload each one to its category on https://store.kde.org and reuse the texts below.

## Global Themes (Plasma 6) — `VerdeNoche-global-theme`, `VerdeDia-global-theme`

**VerdeNoche / VerdeDía** — a dark and a light global theme with openSUSE green and teal
accents. Includes color schemes, a Plasma theme with rounded popups and green task
indicators, an Aurorae window decoration, a day/night wallpaper and a splash screen.
Both variants work with Plasma's automatic light/dark switching and the Dark Mode toggle.

Full set (icons, Alt+Tab switcher, cursors, SDDM, Plymouth, Kvantum, Konsole, browser
themes) and an installer: https://github.com/Drizzy07x/verdenoche-kde

Screenshots: `screenshots/desktop-dark.png`, `screenshots/desktop-light.png`,
`screenshots/menu-dark.png`, `screenshots/splash.png`

## Plasma Themes — `VerdeNoche-plasma-theme`
Dark and light Plasma themes with rounded panels, popups, tooltips and notifications,
a thin green border, translucent variants, pill switches, thin sliders, a rounded green
highlight for menus and lists, and task indicators with a green pill on the screen edge.

## Window Decorations (Aurorae) — `VerdeNoche-aurorae`
Aurorae decorations with rounded top corners, a green top edge on the active window,
pixel-aligned 24 px buttons and a red close button.

## Color Schemes — `VerdeNoche-color-schemes`
Green-tinted dark and light color schemes; all text colors reach at least 4.5:1 contrast.

## Wallpapers — `Verde-wallpaper`
Hexagon and wave wallpaper with a light and a dark version in one package (3840×2160 and 1920×1080).

## Cursors — `VerdeNoche-cursors`
Breeze cursors with a dark green body and a green/teal busy animation. Scalable SVG + Xcursor.

## SDDM Login Themes (Qt 6) — `VerdeNoche-sddm`
Dark login screen with a large clock, a card with a green border and a gradient button.

## Kvantum — `VerdeNoche-kvantum`
Dark and light Kvantum themes based on KvArc, recolored to the VerdeNoche palette.

## Plymouth Themes — `VerdeNoche-plymouth`
Minimal dark boot splash: logo and a green/teal spinner (two-step module).

## Konsole Color Schemes — `VerdeNoche-konsole`
Dark and light terminal palettes matching the theme, with ready-made Konsole profiles.

## Full Icon Themes — `VerdeNoche-icons`
Breeze icons with two-tone folders (green body, teal tab), in a dark (VerdeNoche) and a
light (VerdeDía) version. Everything that is not a folder comes from Breeze / Breeze Dark,
so both need the Breeze icons installed.

Screenshot: crop of `screenshots/desktop-dark.png` (Dolphin)

## KWin Switching Layouts — `VerdeNoche-switcher`
Alt+Tab switcher with rounded cards: the app icon and title above a window thumbnail with
rounded corners, and a green frame around the selected window. Follows the color scheme,
so it works with any theme. Based on KWin's Thumbnail Grid.

Screenshots: `screenshots/switcher-dark.png`, `screenshots/switcher-light.png`

## Not on the KDE Store
- Firefox theme: `dist/verdenoche-firefox-<version>.xpi` goes to addons.mozilla.org
  (it needs a Mozilla account; "On your own" signs it without listing it publicly).
- Chrome themes: the Chrome Web Store charges a one-time developer fee; until then they
  are installed with "Load unpacked" (see `browser/README.md`).

## Upload checklist
1. `./make-release.sh 1.1`
2. On store.kde.org: *Add Product*, pick the category above, upload the archive from
   `dist/`, paste the text, add the screenshots, license GPL-2.0-or-later
   (Kvantum: GPL-3.0-or-later).
3. Put the GitHub link in every listing so people find the full set.
