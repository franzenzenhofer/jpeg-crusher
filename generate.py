#!/usr/bin/env python3
"""Generate a JPEG compression demo HTML from any screenshot/image."""

import argparse
import base64
import io
import os
import sys

from PIL import Image


def make_step(img: Image.Image, target_w: int, quality: int) -> dict:
    ow, oh = img.size
    th = max(1, int(oh * target_w / ow))
    tiny = img.resize((target_w, th), Image.LANCZOS)
    buf = io.BytesIO()
    tiny.save(buf, format="JPEG", quality=quality)
    return {
        "w": target_w,
        "h": th,
        "q": quality,
        "bytes": len(buf.getvalue()),
        "b64": base64.b64encode(buf.getvalue()).decode(),
        "name": f"{target_w}px Q{quality}",
    }


def generate_html(image_path: str, output_path: str) -> None:
    img = Image.open(image_path).convert("RGB")
    ow, oh = img.size

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    orig_b64 = base64.b64encode(buf.getvalue()).decode()
    orig_bytes = len(buf.getvalue())

    compression_levels = [(320, 60), (160, 30), (80, 10), (40, 5), (20, 1), (8, 1)]
    steps = [make_step(img, tw, q) for tw, q in compression_levels]

    template_path = os.path.join(os.path.dirname(__file__), "template.html")
    with open(template_path) as f:
        template = f.read()

    import json

    steps_json = json.dumps(steps)

    html = template.replace("{{OW}}", str(ow))
    html = html.replace("{{OH}}", str(oh))
    html = html.replace("{{ORIG_BYTES}}", str(orig_bytes))
    html = html.replace("{{ORIG_B64}}", orig_b64)
    html = html.replace("{{STEPS_JSON}}", steps_json)
    html = html.replace("{{ORIG_KB}}", f"{orig_bytes // 1024}KB")
    html = html.replace("{{ORIG_DIMS}}", f"{ow}&times;{oh}")

    with open(output_path, "w") as f:
        f.write(html)

    print(f"Generated: {output_path} ({os.path.getsize(output_path) // 1024}KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate JPEG compression demo")
    parser.add_argument("image", help="Path to source image (PNG/JPEG)")
    parser.add_argument("-o", "--output", default="index.html", help="Output HTML path")
    args = parser.parse_args()

    if not os.path.exists(args.image):
        print(f"Error: {args.image} not found", file=sys.stderr)
        sys.exit(1)

    generate_html(args.image, args.output)


if __name__ == "__main__":
    main()
