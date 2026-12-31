# Leather strap

An adjustable leather strap for Blender that follows any curve: belts, stirrup straps, reins and bag straps.

![Five leather straps made from the same model](images/shapes.jpg)

- **Any path:** put it on a curve, and it bends to follow
- **Lies on things:** it can turn to sit flat on whatever is under it
- **Real holes and stitches:** both go right through
- **Worn:** polished edges, pressed lines and dirt
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

The adjustable file links to [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet). This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/leather-strap
python3 asset-format/asset_tool.py fetch leather-strap
```

1. **For an adjustable one,** open `Leather strap.blend`, or append the **Leather strap** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. **To follow a curve,** draw one, add the **Leather strap** Geometry Nodes modifier to it, and choose the materials again. Set **Across** to the direction the strap's width should face.
4. Replace the two placeholder materials. The pictures here show **Leather** from [Leather](https://github.com/StoryUniverseStudio/leather) and **Linen thread** from [Canvas](https://github.com/StoryUniverseStudio/canvas).

**To lie on something,** add [Lay on surface](https://github.com/StoryUniverseStudio/lay-on-surface) to the curve first. Give both modifiers the same Width, set Lift to half the strap's Thickness, and turn on **Face the surface**.

![A stitched leather strap lying across a stone](images/on-a-surface.jpg)

[Riding saddle](https://github.com/StoryUniverseStudio/riding-saddle) shows how to take it round a bar and through a buckle.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length | Ignored when the modifier is on a curve |
| Width, Thickness | The size |
| Edge radius | How rounded the edges are |
| Across | The direction the width faces, on a curve |
| Across in the middle | For a strap that twists between its ends, such as slack webbing lying in a loop on its edge. At 0, 0, 0 it keeps to Across all the way |
| Face the surface | For a curve laid with Lay on surface: the strap turns to lie flat. Across is still used where the curve was left as drawn |
| End 1, End 2 | Square, Rounded or Pointed |
| Tip length | For pointed ends |
| Holes, Hole size | How many, near End 2, and how big |
| First hole, Hole spacing | From End 2 to the first hole, then between holes |
| Stitched | Stitches along both edges |
| Stitch, Stitch inset | From one stitch to the next, and how far in from the edge |
| Crease | The line pressed along each edge |
| Seed | A different strap for each number |
| Unevenness | Slightly stretched and wavy |
| Edge wear, Dirt | How worn and dirty it is |
| Leather, Thread | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "holed-strap-600:Hero"
```

| Piece | Size | For |
|---|---|---|
| Holed strap 600 | 60 cm × 28 mm | Stirrups and girths |
| Plain strap 600 | 60 cm × 28 mm | Bindings and handles |
| Belt 1000 | 1 m × 34 mm | Belts |
| Thin strap 300 | 30 cm × 16 mm | Bags and bridles |
| Wide strap 500 | 50 cm × 60 mm | Harness and slings |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Holed strap 600 |
||---|---|
| Hero | 70,006 |
| Standard | 5,590 |
| Background | 114 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- Five point attributes, from 0 to 1, are there for your materials to use: `edge`, `wear`, `cavity` in the pressed lines, `grime` and `tone`.
- The UV map is called `UVMap`. One unit is 1 metre, with U along the strap.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use [Leather](https://github.com/StoryUniverseStudio/leather), made from the texture below with its colour changed. The stone is [Stone](https://github.com/StoryUniverseStudio/stone) in [Weathered stone](https://github.com/StoryUniverseStudio/stone-weathered), which lists its own textures.

The leather texture is from [Poly Haven](https://polyhaven.com/), made by Rob Tuytel and released under CC0. No credit is required, but it's deserved.

| Used for | Texture | Original | Downloads used |
|---|---|---|---|
| Leather | Brown Leather | [Poly Haven](https://polyhaven.com/a/brown_leather) | 8K JPG: [colour](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_albedo_8k.jpg), [normal](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_nor_gl_8k.jpg), [roughness](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_rough_8k.jpg) |

See [Poly Haven's licence page](https://polyhaven.com/license) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are Rob Tuytel's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.4.0:** an **Across in the middle** setting for straps that twist, off to start with. Everything else is the same
- **1.3.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.2.0:** a **Face the surface** setting, off to start with, for straps that lie on something. Everything else is the same
- **1.1.0:** the adjustable file links to its part instead of holding a copy, so it needs its folder beside it. The shapes and settings are the same
- **1.0.0:** first version
