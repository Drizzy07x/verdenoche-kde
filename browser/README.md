# Browser themes

## Chrome / Chromium

**Recommended:** *Settings → Appearance → Theme → QT*. Chrome then takes its colors
from the KDE color scheme, so it matches VerdeNoche / VerdeDía and follows the
automatic day/night switch.

If you prefer a fixed theme, `chrome/VerdeNoche` (dark) and `chrome/VerdeDia` (light)
are Chrome theme extensions:

1. Open `chrome://extensions` and turn on *Developer mode*.
2. *Load unpacked* → pick `browser/chrome/VerdeNoche` or `browser/chrome/VerdeDia`.

A fixed theme does not change with the day/night switch.

## Firefox

`firefox/verdenoche` is one theme with both variants: Firefox uses the dark one when
the system prefers a dark color scheme, so it follows the day/night switch.

Firefox only installs signed add-ons for good. `./make-release.sh` builds
`dist/verdenoche-firefox-<version>.xpi`; to install it:

- **Signed:** upload the `.xpi` to <https://addons.mozilla.org/developers/> (free,
  choose *On your own* to sign it without listing it), then open the signed file in
  Firefox.
- **To try it:** `about:debugging` → *This Firefox* → *Load Temporary Add-on…* → pick
  `browser/firefox/verdenoche/manifest.json`. It stays until Firefox restarts.
