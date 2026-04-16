"""
Generate the Haldane hero background video with Gemini Veo 3.

Usage:
    GEMINI_API_KEY=...  python generate_hero.py

Writes: hero.mp4 in the same directory.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import requests


API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    sys.exit("GEMINI_API_KEY env var is not set.")

BASE = "https://generativelanguage.googleapis.com/v1beta"
OUT_PATH = Path(__file__).parent / "hero.mp4"


PROMPT = (
    "Cinematic 3D architectural visualization of a minimalist luxury interior design vignette, "
    "centered on a single carefully composed arrangement: a curved cream bouclé sofa, a round "
    "travertine coffee table with one slim stoneware vase holding a single tall dried pampas "
    "branch, a bleached oak lounge chair with a soft taupe cushion, and a low linen-bound stack "
    "of books on a woven sisal floor pad. The entire scene sits on a pure seamless ivory-white "
    "infinity background like a high-end product render — no walls, no horizon line, no ceiling, "
    "just soft infinite white.\n\n"
    "Lighting: gentle diffuse studio illumination from the upper left, with soft long contact "
    "shadows beneath each object. Physically-based materials with microscopic surface texture — "
    "the bouclé loops visible, the travertine pitted and tonal, the oak showing faint grain.\n\n"
    "Camera motion: ONE single, continuous, extremely slow orbital dolly that smoothly circles "
    "360 degrees around the composition on a perfectly level horizontal plane at eye height. "
    "The arrangement stays locked in the exact center of the frame the entire time. Motion is "
    "buttery smooth, like a motorized gimbal on a circular rail. Absolutely no cuts, no zoom, "
    "no push-in, no hand-held shake, no pan — ONLY the slow orbit. Shallow depth of field, focus "
    "on the sofa, subtle background blur.\n\n"
    "Aesthetic: premium editorial design campaign — Kinfolk, Cabana and The Gentlewoman magazine "
    "mood. Warm neutral palette only — ivory, bone, oatmeal, soft taupe, bleached oak. No sharp "
    "colors. 8 second seamless loop.\n\n"
    "STRICTLY: no text, no logos, no watermarks, no captions, no subtitles, no UI, no people."
)

NEGATIVE_PROMPT = (
    "text, letters, words, typography, watermark, logo, caption, subtitle, UI, interface, "
    "people, humans, hands, face, cut, jump cut, hard pan, fast zoom, push-in, handheld shake, "
    "lens flare, strong color saturation, cartoon, low quality"
)


def start_job(model: str) -> str:
    """Kick off a Veo 3 long-running generation and return the operation name."""
    url = f"{BASE}/models/{model}:predictLongRunning"
    params = {"key": API_KEY}
    body = {
        "instances": [{"prompt": PROMPT}],
        "parameters": {
            "aspectRatio": "16:9",
            "negativePrompt": NEGATIVE_PROMPT,
        },
    }
    print(f"[submit] model={model}", flush=True)
    r = requests.post(url, params=params, json=body, timeout=60)
    if r.status_code >= 400:
        raise RuntimeError(f"{r.status_code} {r.text}")
    name = r.json()["name"]
    print(f"[submit] op={name}", flush=True)
    return name


def poll(op_name: str, max_wait_s: int = 600) -> dict:
    """Poll the operation until done or timeout."""
    url = f"{BASE}/{op_name}"
    params = {"key": API_KEY}
    start = time.time()
    while True:
        r = requests.get(url, params=params, timeout=30)
        if r.status_code >= 400:
            raise RuntimeError(f"{r.status_code} {r.text}")
        op = r.json()
        if op.get("done"):
            print("[poll] done", flush=True)
            return op
        elapsed = int(time.time() - start)
        if elapsed > max_wait_s:
            raise RuntimeError(f"timed out after {elapsed}s (op still running)")
        print(f"[poll] +{elapsed}s ...", flush=True)
        time.sleep(12)


def download(op_result: dict, out_path: Path) -> None:
    """Extract video URI from the operation result and download to disk."""
    if "error" in op_result:
        raise RuntimeError(f"operation error: {op_result['error']}")

    resp = op_result.get("response", {})
    # Find the video uri in the generated samples (shape varies slightly by API version)
    uri = None
    try:
        samples = (
            resp.get("generateVideoResponse", {}).get("generatedSamples")
            or resp.get("generatedSamples")
            or resp.get("videos")
            or []
        )
        if samples:
            first = samples[0]
            v = first.get("video", first)
            uri = v.get("uri") or v.get("videoUri") or v.get("fileUri")
    except Exception:
        pass

    if not uri:
        raise RuntimeError(f"no video uri in response: {resp}")

    print(f"[download] {uri}", flush=True)
    # the uri may or may not already include ?alt=media — make sure we request bytes
    sep = "&" if "?" in uri else "?"
    if "alt=media" not in uri:
        uri = f"{uri}{sep}alt=media"
    # auth: include API key header (works for both files.download and signed URIs)
    headers = {"x-goog-api-key": API_KEY}
    with requests.get(uri, headers=headers, stream=True, timeout=120) as r:
        if r.status_code >= 400:
            raise RuntimeError(f"download failed: {r.status_code} {r.text[:400]}")
        with open(out_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 128):
                if chunk:
                    f.write(chunk)
    size = out_path.stat().st_size
    print(f"[download] wrote {out_path} ({size:,} bytes)", flush=True)


def main() -> int:
    # Try Veo 3 preview first, then fall back to Veo 3 GA name, then Veo 3 fast.
    candidates = [
        "veo-3.0-generate-001",
        "veo-3.0-fast-generate-001",
    ]
    last_err = None
    for model in candidates:
        try:
            op_name = start_job(model)
        except Exception as e:
            last_err = e
            msg = str(e).lower()
            # Only fall through on model-unavailable style errors
            if any(s in msg for s in ("not found", "unsupported", "permission", "403", "404", "invalid_argument")):
                print(f"[skip] {model}: {e}", flush=True)
                continue
            raise
        op = poll(op_name)
        download(op, OUT_PATH)
        return 0

    raise SystemExit(f"all Veo 3 model candidates failed. last error: {last_err}")


if __name__ == "__main__":
    sys.exit(main())
