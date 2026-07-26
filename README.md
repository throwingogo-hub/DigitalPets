# ShadowPets

Ten night-black pixel-art companions, ready to drop into a game: **10 static
sprites, 90 PNG frames, 30 GIFs, and 10 packed sprite sheets**.

[**Explore the Motion Lab**](https://throwingogo-hub.github.io/DigitalPets/) ·
[**Download `ShadowPets.zip`**](https://github.com/throwingogo-hub/DigitalPets/releases/latest/download/ShadowPets.zip) ·
[Verify the SHA-256](https://github.com/throwingogo-hub/DigitalPets/releases/latest/download/ShadowPets.zip.sha256) ·
[Read the asset license](LICENSE-ASSETS.md)

![ShadowPets — ten pixel-art companions](social-preview.png)

The visual assets are licensed **CC BY 4.0**, so you may use and modify them in
commercial or non-commercial games and projects with attribution. The gallery,
scripts, automation, and documentation use the MIT License.

> If ShadowPets earns a place in your project, consider starring the repository.
> It helps other small-game developers find the pack.

## Use the pack in four steps

1. Download and extract [`ShadowPets.zip`](https://github.com/throwingogo-hub/DigitalPets/releases/latest/download/ShadowPets.zip).
2. Pick a static `PetName.png`, individual PNG frames, a looping GIF, or a
   packed `sheet.png`.
3. Import at **128×128** and enable nearest-neighbour / point filtering.
4. Add this line to your credits, README, or asset-credits file:

> ShadowPets by throwingogo-hub — https://github.com/throwingogo-hub/DigitalPets — licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

If you modify the artwork, say so in the credit. Copy-ready examples and the
exact asset scope live in [`ATTRIBUTION.md`](ATTRIBUTION.md) and
[`LICENSE-ASSETS.md`](LICENSE-ASSETS.md).

## What is included

| Deliverable | Count | Size | Best for |
|---|---:|---:|---|
| Static transparent PNG | 10 | 128×128 | portraits, UI, simple scenes |
| Individual animation PNG | 90 | 128×128 | engines and custom timing |
| Ping-pong GIF loop | 30 | 128×128 | prototypes, web, previews |
| Packed sprite sheet | 10 | 384×384 | one-texture engine imports |

Every pet has `idle`, `bounce`, and `greet` motion. The visual set uses hard
alpha—no half-transparent pixels—and one shared 17-colour palette. The sprites
are drawn at a common scale, so Frost really is rounder than Comet and Draco
really is the big one.

```text
ShadowPets/
├── Felis.png … Vesper.png
└── Animations/
    └── PetName/
        ├── idle/01.png … 03.png
        ├── bounce/01.png … 03.png
        ├── greet/01.png … 03.png
        ├── idle.gif / bounce.gif / greet.gif
        └── sheet.png
```

The release ZIP contains the game-ready files above plus a per-file SHA-256
manifest, license, attribution text, and import notes. Preserved generation
inputs remain in the repository for provenance but are intentionally excluded
from the player-facing pack.

## Meet the companions

<table align="center">
  <tr>
    <td align="center"><img src="ShadowPets/Felis.png" width="128" alt="Felis, a pixel-art cat"><br><b>Felis</b><br>cat</td>
    <td align="center"><img src="ShadowPets/Corvus.png" width="128" alt="Corvus, a pixel-art crow"><br><b>Corvus</b><br>crow</td>
    <td align="center"><img src="ShadowPets/Vesper.png" width="128" alt="Vesper, a pixel-art fox"><br><b>Vesper</b><br>fox</td>
    <td align="center"><img src="ShadowPets/Luna.png" width="128" alt="Luna, a pixel-art owl"><br><b>Luna</b><br>owl</td>
    <td align="center"><img src="ShadowPets/Ursa.png" width="128" alt="Ursa, a pixel-art bear cub"><br><b>Ursa</b><br>bear cub</td>
  </tr>
  <tr>
    <td align="center"><img src="ShadowPets/Lupus.png" width="128" alt="Lupus, a pixel-art wolf pup"><br><b>Lupus</b><br>wolf pup</td>
    <td align="center"><img src="ShadowPets/Draco.png" width="128" alt="Draco, a pixel-art dragon"><br><b>Draco</b><br>dragon</td>
    <td align="center"><img src="ShadowPets/Comet.png" width="128" alt="Comet, a pixel-art bunny"><br><b>Comet</b><br>bunny</td>
    <td align="center"><img src="ShadowPets/Nova.png" width="128" alt="Nova, a pixel-art axolotl"><br><b>Nova</b><br>axolotl</td>
    <td align="center"><img src="ShadowPets/Frost.png" width="128" alt="Frost, a pixel-art penguin"><br><b>Frost</b><br>penguin</td>
  </tr>
</table>

## Engine import notes

- **Godot:** set Texture Filter to `Nearest` and define three-frame animations
  from each motion folder.
- **Unity:** set Filter Mode to `Point (no filter)`, Compression to `None`, and
  Pixels Per Unit consistently across all ten pets.
- **Web:** use `image-rendering: pixelated;` and scale by whole numbers such as
  2×, 3×, or 4×.

Avoid smooth filtering and fractional scaling: both blur deliberate pixel edges.

## Asset provenance and quality gates

Each pet's nine animation frames came from one dedicated 3×3 source sheet. The
shared prompt structure, species-specific greeting rules, and final Luna/Ursa
anatomy corrections are documented in
[`ShadowPets/Animations/SOURCE.md`](ShadowPets/Animations/SOURCE.md).

The asset validator enforces the public promise: exact pet/frame/GIF counts,
dimensions, hard alpha, shared palette, GIF timing, packed-sheet fidelity,
README/site links, licensing copy, social metadata, and a non-mutating
pixel- and timing-exact rebuild across platforms. Release packaging is
deterministic and verified twice.

```bash
python3 -m pip install -r requirements-dev.txt
python3 tools/validate_assets.py --check-rebuild --check-package

# Maintainers: create the same release files CI creates.
python3 tools/package_release.py --output dist
```

Do not run `tools/build_animations.py` against the repository casually: it is a
derivation tool for approved source sheets. CI rebuilds into a temporary
directory so validation never mutates tracked artwork.

## Licensing

- **Visual assets:** everything under `ShadowPets/` plus `social-preview.png`
  uses [CC BY 4.0](LICENSE-ASSETS.md).
- **Code and documentation:** `index.html`, `tools/`, `.github/`, and Markdown
  documentation use the [MIT License](LICENSE).

The repository URL remains `DigitalPets` so existing links, clones, and Pages
deployments keep working; the collection's public-facing name is **ShadowPets**.
