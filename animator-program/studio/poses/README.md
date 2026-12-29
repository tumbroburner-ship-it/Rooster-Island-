# Pose / action library

One YAML file per rig (`dig.yaml`, `iau.yaml`, …). Each named action
is an authored keyframe sequence. The compiler only plays actions
listed here. It does not invent motion.

Seeded from the rig test poses (`rest`, plus each test pose such as
`fold`, `raise`, `crouch`). Add a new action by copying a block and
editing the pose. If a screenplay asks for an action that is not in
the file, the beat is reported and rendering waits.
