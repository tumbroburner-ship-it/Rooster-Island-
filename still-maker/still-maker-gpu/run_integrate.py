#!/usr/bin/env python3
"""Solid Still Maker — Iteration 2 integration runner (RIG-FIRST).

The layout is built LOCALLY from the literal anchors: the character
rig posed into the approved plate, props placed, occlusion pasted
back. This runner ships that composite to ComfyUI for the GPU's one
job — INTEGRATION (blend, light, palette) via low-denoise img2img,
with the character card feeding IP-Adapter for palette/house style.

Refusals (the product, same as run_still.py):
  * No --cards  -> refuse. There is no unanchored mode.
  * No --composite -> refuse. A job with no layout composite is the
    failed Phase 1 reference approach; this runner does not do it.
  * No APPROVAL RECORD -> refuse (audit B11). The composite must be
    named, with its SHA-256 hash, in an approvals file issued by the
    audit process (--approval). Any other composite — however
    readable — does not go to the GPU.
  * --denoise above 0.35 -> refuse. Integration lives at low
    denoise; above the cap the pass stops integrating the layout
    and starts inventing over it.

The ComfyUI server address comes from COMFYUI_URL (point it at the
local header-adding forwarder, comfy_forward.py, when the server is
the Runpod template pod behind its auth proxy).

Usage:
  COMFYUI_URL=http://127.0.0.1:8189 python3 run_integrate.py \
      --cards ../art/zero-cockatoo.jpg \
      --composite ./candidates/T1-01-layout-RIGGED.png \
      --approval ./approvals.json \
      --prompt "Zero at the counter, crossword in wing, eyes narrowing at the framed picture on the wall" \
      --denoise 0.30 --seed 4217 \
      --out ./candidates/T1-01-iter2-d030-s4217.png
"""

import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
WORKFLOW_PATH = os.path.join(HERE, "workflows", "sdxl-img2img-integrate.json")

CARD_TOKEN = "CARD_INPUT"
COMPOSITE_TOKEN = "COMPOSITE_INPUT"
PROMPT_TOKEN = "PROMPT_POSITIVE"
SEED_TOKEN = "SEED"
DENOISE_TOKEN = "DENOISE"


def fail(msg, code=2):
    print(f"run_integrate: REFUSED — {msg}", file=sys.stderr)
    sys.exit(code)


def load_image_checked(path, role):
    if not path:
        fail(f"no {role} file supplied.")
    if not os.path.isfile(path):
        fail(f"{role} file not found: {path}")
    try:
        from PIL import Image
    except ImportError:
        fail("Pillow is required (pip install Pillow) to validate anchor images.")
    try:
        with Image.open(path) as im:
            im.verify()
    except Exception as e:
        fail(f"{role} file is not a readable image: {path} ({e})")
    return os.path.abspath(path)


def check_approval(composite_path, approval_path):
    """The GPU gate (audit B11): the composite must carry an APPROVAL
    RECORD — an entry in an approvals file binding this exact file
    (by name) to its SHA-256 hash, issued by the audit process.
    Approvals file format:
      {"approvals": [{"file": "T1-01-layout-RIGGED.png",
                      "sha256": "<hex>", "issued_by": "...",
                      "note": "..."}]}
    Returns the matching record; refuses on any mismatch."""
    if not approval_path:
        fail("no --approval file supplied. The integrator only runs "
             "on composites with an audit-issued approval record "
             "(file name + SHA-256) — see approvals.json.")
    if not os.path.isfile(approval_path):
        fail(f"approval file not found: {approval_path}")
    try:
        records = json.load(open(approval_path)).get("approvals", [])
    except Exception as e:
        fail(f"approval file is not readable JSON: {approval_path} ({e})")
    import hashlib
    digest = hashlib.sha256(open(composite_path, "rb").read()).hexdigest()
    base = os.path.basename(composite_path)
    for rec in records:
        if os.path.basename(rec.get("file", "")) == base:
            if rec.get("sha256") == digest:
                return rec
            fail(f"approval record exists for {base} but the hash "
                 f"does not match this file (record "
                 f"{str(rec.get('sha256'))[:12]}…, file "
                 f"{digest[:12]}…). The frame changed after approval "
                 "— it needs a fresh audit record.")
    fail(f"no approval record for {base} in {approval_path}. "
         "Unaudited composites do not go to the GPU.")


def assemble_workflow(card_name, composite_name, prompt, seed, denoise, out_prefix):
    with open(WORKFLOW_PATH) as f:
        wf = json.load(f)
    wf.pop("_meta", None)
    text = json.dumps(wf)
    text = text.replace(CARD_TOKEN, card_name)
    text = text.replace(COMPOSITE_TOKEN, composite_name)
    text = text.replace(f'"{PROMPT_TOKEN}"', json.dumps(prompt))
    text = text.replace(f'"{SEED_TOKEN}"', str(int(seed)))
    text = text.replace(f'"{DENOISE_TOKEN}"', str(float(denoise)))
    assembled = json.loads(text)
    # Structural self-checks: the card must be wired into IP-Adapter and
    # the composite must feed the VAEEncode. Refuse rather than run a
    # graph that lost either anchor.
    ip_nodes = [n for n in assembled.values()
                if isinstance(n, dict) and n.get("class_type", "").startswith("IPAdapter")]
    if not ip_nodes:
        fail("assembled workflow has no IP-Adapter node — the anchor path is broken.")
    loader = assembled.get("2", {})
    if loader.get("class_type") != "LoadImage" or not loader.get("inputs", {}).get("image"):
        fail("assembled workflow is missing its card LoadImage (node 2).")
    wired = any(n.get("inputs", {}).get("image") == ["2", 0] for n in ip_nodes)
    if not wired:
        fail("character card (node 2) is not wired into IP-Adapter in the assembled workflow.")
    enc = assembled.get("16", {})
    if enc.get("class_type") != "VAEEncode" or enc.get("inputs", {}).get("pixels") != ["3", 0]:
        fail("layout composite (node 3) is not wired into the VAEEncode (node 16).")
    ks = assembled.get("13", {})
    if ks.get("inputs", {}).get("denoise") != float(denoise):
        fail("denoise substitution failed in the assembled workflow.")
    assembled["15"]["inputs"]["filename_prefix"] = out_prefix
    return assembled


def http_post_json(url, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode())


def http_get_json(url):
    with urllib.request.urlopen(url, timeout=60) as resp:
        return json.loads(resp.read().decode())


def upload_image(server, path):
    boundary = "----stillmaker" + uuid.uuid4().hex
    filename = os.path.basename(path)
    with open(path, "rb") as f:
        body_bytes = f.read()
    parts = []
    parts.append(f"--{boundary}\r\n".encode())
    parts.append(f'Content-Disposition: form-data; name="image"; filename="{filename}"\r\n'.encode())
    parts.append(b"Content-Type: application/octet-stream\r\n\r\n")
    parts.append(body_bytes)
    parts.append(b"\r\n")
    parts.append(f"--{boundary}\r\n".encode())
    parts.append(b'Content-Disposition: form-data; name="overwrite"\r\n\r\n')
    parts.append(b"true\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    body = b"".join(parts)
    req = urllib.request.Request(
        server.rstrip("/") + "/upload/image", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode())["name"]


def download_view(server, filename, subfolder, img_type, dest):
    from urllib.parse import urlencode
    q = urlencode({"filename": filename, "subfolder": subfolder, "type": img_type})
    with urllib.request.urlopen(server.rstrip("/") + "/view?" + q, timeout=120) as resp:
        data = resp.read()
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(data)


def main():
    ap = argparse.ArgumentParser(
        description="Solid Still Maker — rig-first integration runner (img2img).")
    ap.add_argument("--cards", nargs="+", required=True, metavar="CARD",
                    help="Character card file(s). REQUIRED — no unanchored mode.")
    ap.add_argument("--composite", required=True, metavar="COMPOSITE",
                    help="Layout composite file. REQUIRED — no composite, no job.")
    ap.add_argument("--approval", required=True, metavar="APPROVALS",
                    help="Approvals JSON holding an audit-issued record "
                         "(file name + SHA-256) for this composite. "
                         "REQUIRED — no record, no run (audit B11).")
    ap.add_argument("--prompt", required=True,
                    help="The beat action only — never a style description.")
    ap.add_argument("--denoise", type=float, default=0.30,
                    help="Integration strength (default 0.30; hard-capped "
                         "at 0.35 — the integration range).")
    ap.add_argument("--out", default=None,
                    help="Destination file for the integrated still "
                         "(required unless --dry-run).")
    ap.add_argument("--seed", type=int, default=None,
                    help="Seed (default: derived from the prompt text).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Validate inputs and print the assembled workflow; contact no server.")
    args = ap.parse_args()

    if not args.cards:
        fail("no character card supplied (--cards). There is no unanchored mode.")
    if len(args.cards) > 1:
        fail("the integration workflow takes ONE card (the character in the "
             "composite). Multi-card integration is a later phase.")
    card_path = load_image_checked(args.cards[0], "character card")
    composite_path = load_image_checked(args.composite, "layout composite")
    approval = check_approval(composite_path, args.approval)
    print(f"approval: {os.path.basename(composite_path)} cleared by "
          f"{approval.get('issued_by', '?')} — {approval.get('note', '')}")
    if not args.prompt.strip():
        fail("empty --prompt. The prompt carries the beat action (style comes from the card).")
    if not (0.0 < args.denoise <= 0.35):
        fail(f"denoise {args.denoise} out of range — integration is "
             "hard-capped at 0.35 (audit B11); above it the pass "
             "invents instead of integrating.")
    if not args.dry_run and not args.out:
        fail("--out is required unless --dry-run.")

    seed = args.seed if args.seed is not None else (abs(hash(args.prompt)) % (2**31))
    out_prefix = "stillmaker-i2-" + uuid.uuid4().hex[:8]

    if args.dry_run:
        wf = assemble_workflow(os.path.basename(card_path),
                               os.path.basename(composite_path),
                               args.prompt, seed, args.denoise, out_prefix)
        print("# DRY RUN — inputs validated, no server contacted.")
        print(f"# card: {card_path}")
        print(f"# composite: {composite_path}")
        print(f"# denoise: {args.denoise}  seed: {seed}")
        print(f"# server (live mode): {os.environ.get('COMFYUI_URL', 'http://127.0.0.1:8188')}")
        print(json.dumps(wf, indent=2))
        return 0

    server = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188")
    try:
        card_name = upload_image(server, card_path)
        composite_name = upload_image(server, composite_path)
    except (urllib.error.URLError, OSError) as e:
        fail(f"could not reach ComfyUI at {server} ({e}). Is the server (or "
             f"comfy_forward.py) running? See RUNBOOK.md.", code=3)

    wf = assemble_workflow(card_name, composite_name, args.prompt, seed,
                           args.denoise, out_prefix)
    try:
        resp = http_post_json(server.rstrip("/") + "/prompt",
                              {"prompt": wf, "client_id": uuid.uuid4().hex})
    except (urllib.error.URLError, OSError) as e:
        fail(f"ComfyUI rejected the job ({e}).", code=3)
    prompt_id = resp.get("prompt_id")
    if not prompt_id:
        fail(f"ComfyUI returned no prompt_id: {resp}", code=3)
    print(f"submitted: prompt_id={prompt_id} — polling for completion…")

    deadline = time.time() + 1800
    while time.time() < deadline:
        hist = http_get_json(server.rstrip("/") + f"/history/{prompt_id}")
        entry = hist.get(prompt_id)
        if entry:
            outputs = entry.get("outputs", {})
            for node_out in outputs.values():
                for img in node_out.get("images", []):
                    download_view(server, img["filename"], img.get("subfolder", ""),
                                  img.get("type", "output"), args.out)
                    print(f"done: {args.out}")
                    return 0
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                fail(f"ComfyUI execution error: {status}", code=4)
        time.sleep(3)
    fail("timed out waiting for ComfyUI (30 min).", code=4)


if __name__ == "__main__":
    sys.exit(main())
