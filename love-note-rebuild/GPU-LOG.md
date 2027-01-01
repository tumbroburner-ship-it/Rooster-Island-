# A LOVE NOTE REBUILD — GPU / POD LOG

Pod: `wwrylc6ke0wqnq` (RTX 5090, SECURE, $1.39/hr) — **shared** with
the EP01 v3 render migration, which is the pod's primary tenant and
bills the pod regardless. This log records the Love Note rebuild's own
active work windows on the pod (transfers, renders, probes) so Ryan
can see exactly what this job used. Ryan's authorization: limited GPU
usage to change the video over to the protocol build — limited means
limited; no exploratory burns, no generation farming in this job.

| # | Window (HST) | Minutes | What ran | Why |
|---|---|---|---|---|
| 1 | 18:54–18:55 | ~1 | rsync of the rebuild bundle (3.0 MB, 145 files: renderer, 4 YNI rig packages, plate + overlay + silhouette stills, vocal envelope, font) to `/root/lovenote/` | the build runs on the pod only — nothing renders on the local VM |
| 2 | 18:56–18:57 | ~1 | S11 probe render on the pod (3 frames, ~7s compute) + pull-back | placement calibration against the v4 S11 grab before any full render |
| 3 | 18:58–19:03 | ~5 | Connection repair + bundle re-transfer: RunPod reassigned the pod's SSH port (14841→16740) and host key mid-job; the full bundle was re-verified on the pod (145 files) via the exec API | restore the working route; no rendering ran in this window |
| — | from 19:03 | — | **HELD by main-desk order:** all pod connection attempts stopped (each retry was spawning a fresh approval card on Ryan's phone). No pod contact until Ryan taps "Always allow this site" for 45.143.122.1 and the main desk releases the hold. | Ryan's phone, Ryan's call |

**Running total for this job:** ~7 active minutes · **≈ $0.16**
(7 × $1.39/60). The pod itself bills $1.39/hr regardless under the
EP01 render migration's tenancy; this figure is only the Love Note
rebuild's own active-window share.
