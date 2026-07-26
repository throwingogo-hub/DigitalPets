# Contributing to ShadowPets

Bug reports, import notes, and focused fixes are welcome. Use the asset-problem
issue form for a broken sprite, loop, packed sheet, gallery interaction, release
archive, or documentation link. Use the request form for a future species or
motion with a concrete game use case.

## Before opening a pull request

1. Install the pinned developer dependency with
   `python3 -m pip install -r requirements-dev.txt`.
2. Keep the ten approved static sprites and their animation art unchanged unless
   the issue explicitly calls for a reviewed visual correction.
3. Run `python3 tools/validate_assets.py --check-rebuild --check-package`.
4. Open `index.html` through a local static server and check the affected
   interaction at phone and desktop widths.

The validator rebuilds derived animations and release archives in temporary
directories. It compares bytes without mutating tracked visual assets.

## Licensing contributions

By contributing code or documentation, you agree that it may be distributed
under the repository's MIT License. Only submit original visual work you have
the right to license under CC BY 4.0, because accepted ShadowPets visual assets
are distributed under that license.
