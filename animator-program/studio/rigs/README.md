# Rigs

The Godot animator reads this folder. Flat layout:

    <name>.rig.v2.json
    <name>-parts-v2/*.png

The 30 JSON manifests and their `*-parts-v2/` part folders are here.
Part images are the files named in each manifest (`file` is relative
to this folder). PSDs, normalized source sprites, QC sheets, and the
cutout build scripts live in `animator-program/rigs/` so those
scripts still find their inputs next to themselves.

Kit manifests replaced the earlier repo copies. They match the part
art and are the post-audit layer-contract versions: structured
`pose_overrides`, `z` equal to the manifest index, and (where the
audit changed stacking) updated `rest_z_order_back_to_front`.

## Approval

Approved / installed for rendering: block, cat, charley, chey, chico,
dig, erv, harmony, honu, iau, ika, johnny, lulu, manx, mona, paka,
ronrico, tackle, unka, yni, zero.

Unapproved candidates (rigs built on CANDIDATE cards; Ryan's card
approval is still pending): alton, gsbass, gsdrums, gsguitar, gssax,
gstbone, gstpt.

Partial (source card cropped; legs were not invented): brine,
jackson.

Do not invent missing parts. Medium Rare is never depicted and has
no rig.
