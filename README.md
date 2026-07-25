# DigitalPets 🐾

**ShadowPets** — a collection of ten pixel-art companions.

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

Everything lives in [`ShadowPets/`](ShadowPets/) — ten PNGs, one per pet.

- **128×128**, true pixel art at native resolution
- **Transparent**, with a crisp one-pixel white outline
- **17 colours**, one palette shared across the whole set
- **Hard edges** — no anti-aliasing, no half-transparent pixels

They're drawn to a single scale, so the pets sit together correctly without any
resizing: Frost really is rounder than Comet, and Draco really is the big one.

## Using them

Scale by **whole numbers only** — 2×, 3×, 4× — and use nearest-neighbour
sampling. Any other factor, or smooth scaling, will blur the pixels and undo the
look.

<sup>CSS: `image-rendering: pixelated;` · Unity: Filter Mode `Point (no filter)` ·
Godot: Texture Filter `Nearest`</sup>
