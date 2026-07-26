# DigitalPets 🐾

**ShadowPets** — a collection of ten pixel-art companions.

**[Open the live animation preview →](https://throwingogo-hub.github.io/DigitalPets/)**

Each one is a small black creature in a dark hoodie with a blue **T** on the
chest and big, bright eyes. They're named after constellations and the things
you find in a night sky.

<table align="center">
  <tr>
    <td align="center"><img src="ShadowPets/Felis.png"  width="128" alt="Felis"><br><b>Felis</b><br>cat</td>
    <td align="center"><img src="ShadowPets/Corvus.png" width="128" alt="Corvus"><br><b>Corvus</b><br>crow</td>
    <td align="center"><img src="ShadowPets/Vesper.png" width="128" alt="Vesper"><br><b>Vesper</b><br>fox</td>
    <td align="center"><img src="ShadowPets/Luna.png"   width="128" alt="Luna"><br><b>Luna</b><br>owl</td>
    <td align="center"><img src="ShadowPets/Ursa.png"   width="128" alt="Ursa"><br><b>Ursa</b><br>bear cub</td>
  </tr>
  <tr>
    <td align="center"><img src="ShadowPets/Lupus.png"  width="128" alt="Lupus"><br><b>Lupus</b><br>wolf pup</td>
    <td align="center"><img src="ShadowPets/Draco.png"  width="128" alt="Draco"><br><b>Draco</b><br>dragon</td>
    <td align="center"><img src="ShadowPets/Comet.png"  width="128" alt="Comet"><br><b>Comet</b><br>bunny</td>
    <td align="center"><img src="ShadowPets/Nova.png"   width="128" alt="Nova"><br><b>Nova</b><br>axolotl</td>
    <td align="center"><img src="ShadowPets/Frost.png"  width="128" alt="Frost"><br><b>Frost</b><br>penguin</td>
  </tr>
</table>

## The pack

The ten static PNGs live in [`ShadowPets/`](ShadowPets/). Complete animation
sets live in [`ShadowPets/Animations/`](ShadowPets/Animations/).

- **128×128**, true pixel art at native resolution
- **Transparent**, with a crisp one-pixel white outline
- **17 colours**, one palette shared across the whole set
- **Hard edges** — no anti-aliasing, no half-transparent pixels

They're drawn to a single scale, so the pets sit together correctly without any
resizing: Frost really is rounder than Comet, and Draco really is the big one.

## Animations

Every pet has three looping animations:

- `idle` — rest, blink/dip, rise
- `bounce` — anticipation, tiny bounce, landing
- `greet` — a species-specific tail, wing, paw, ear, gill, or flipper gesture

Each loop was generated as part of that pet's own single 3×3 prompt sheet. The
same prompt structure was used for all ten pets, keeping the motion language and
rendering consistent without asking the model to redraw each frame separately.

<table align="center">
  <tr>
    <td align="center"><img src="ShadowPets/Animations/Felis/idle.gif"  width="128" alt="Felis idle animation"><br><b>Felis</b></td>
    <td align="center"><img src="ShadowPets/Animations/Corvus/idle.gif" width="128" alt="Corvus idle animation"><br><b>Corvus</b></td>
    <td align="center"><img src="ShadowPets/Animations/Vesper/idle.gif" width="128" alt="Vesper idle animation"><br><b>Vesper</b></td>
    <td align="center"><img src="ShadowPets/Animations/Luna/idle.gif"   width="128" alt="Luna idle animation"><br><b>Luna</b></td>
    <td align="center"><img src="ShadowPets/Animations/Ursa/idle.gif"   width="128" alt="Ursa idle animation"><br><b>Ursa</b></td>
  </tr>
  <tr>
    <td align="center"><img src="ShadowPets/Animations/Lupus/idle.gif"  width="128" alt="Lupus idle animation"><br><b>Lupus</b></td>
    <td align="center"><img src="ShadowPets/Animations/Draco/idle.gif"  width="128" alt="Draco idle animation"><br><b>Draco</b></td>
    <td align="center"><img src="ShadowPets/Animations/Comet/idle.gif"  width="128" alt="Comet idle animation"><br><b>Comet</b></td>
    <td align="center"><img src="ShadowPets/Animations/Nova/idle.gif"   width="128" alt="Nova idle animation"><br><b>Nova</b></td>
    <td align="center"><img src="ShadowPets/Animations/Frost/idle.gif"  width="128" alt="Frost idle animation"><br><b>Frost</b></td>
  </tr>
</table>

Each pet folder contains:

```text
PetName/
├── idle/01.png … 03.png
├── bounce/01.png … 03.png
├── greet/01.png … 03.png
├── idle.gif / bounce.gif / greet.gif
└── sheet.png
```

Every individual PNG frame and animated GIF canvas is **128×128**. `sheet.png`
is the same nine frames packed into a 384×384 3×3 sprite sheet. See
[`Animations/SOURCE.md`](ShadowPets/Animations/SOURCE.md) for the shared prompt
template and generation details.

## Using them

Scale by **whole numbers only** — 2×, 3×, 4× — and use nearest-neighbour
sampling. Any other factor, or smooth scaling, will blur the pixels and undo the
look.

<sup>CSS: `image-rendering: pixelated;` · Unity: Filter Mode `Point (no filter)` ·
Godot: Texture Filter `Nearest`</sup>
