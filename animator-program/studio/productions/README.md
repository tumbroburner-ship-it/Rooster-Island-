# Productions

One folder per screenplay:

    productions/<name>/
      screenplay.fountain    the writer's Fountain file
      beats/                 human-editable beat sheets (one YAML per scene)
      score/                 attached track, optional sections.yaml, beat grid
      audio/voice/           per-line takes; replace one line without redoing the rest
      README.md              optional notes

`sample-not-canon/` is the original two-shot SAMPLE. It is not canon.

`pipeline-sample-not-canon/` is the end-to-end SAMPLE. It is not canon.

Renders and frame caches go in `productions/<name>/render/` and are
not committed.
