# Leather strap: notes for AI agents

An adjustable leather strap that follows curves. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Leather strap.blend` | The adjustable model. The node group is called `Leather strap` |
| `asset.json` | The version, and what it's built from: [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet). [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Leather strap.blend", link=False) as (src, dst):
    dst.node_groups = ["Leather strap"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Leather strap", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.8, "Width": 0.03, "Holes": 5, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **On a curve:** add the node group as a modifier on a Curve object. It runs the whole length, with End 1 at the start. The curve's own bevel should be 0.
- **The curve is the middle of the strap's thickness,** so two straps lying together need curves one thickness apart.
- **Across** must not point along the curve. For a strap that loops in the YZ plane, use X.
- **Across in the middle** turns the width from Across to this direction and back again along the curve. Use it where a loop's bend would otherwise point along Across. It doesn't work with Face the surface.
- **Straight pieces** are centred on the origin, along X, with the underside at about Z = 0.
- **Holes** are measured from End 2. Background has no holes or stitches.
- **It doesn't know about collisions.** Draw the curve so that it clears whatever is underneath, or put [Lay on surface](https://github.com/StoryUniverseStudio/lay-on-surface) before it, with the same Width.
- **Face the surface** reads the curve's `contact` and `surface up` point attributes. Where `contact` is 0, or they're missing, it uses Across. The strap never turns over partway along.
- **Materials:** two slots, set through the **Leather** and **Thread** sockets.
- **Attributes:** `edge`, `wear`, `cavity`, `grime` and `tone`, all on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.
- **The parts inside are linked, not copied.** `Leather strap.blend` links to [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet), so keep its folder beside this one. A file that appends it gets the same links.

## Change it

The script is `leather-strap/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
