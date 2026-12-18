"""Write NUL-delimited ffmpeg argument files for run.sh; never emit shell commands.
Usage: render.py <input.mp4> <brand> <variant> "<title>" (paths are relative to /work)."""
import hashlib
import json
import os
import pathlib
import re
import sys

# Add safe_path to path
sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        ),
        "scripts",
    ),
)
from safe_path import SafePathError, safe_resolve


def hexc(color):
    return "0x" + color.lstrip("#")


def main():
    if len(sys.argv) != 6:
        raise SystemExit('usage: render.py <input.mp4> <brand> <variant> "<title>" <duration-seconds>')
    inp, brand, variant, title, duration_arg = sys.argv[1:6]
    try:
        duration = float(duration_arg)
    except ValueError:
        raise SystemExit("duration must be a positive number of seconds") from None
    if not duration > 0:
        raise SystemExit("duration must be a positive number of seconds")

    # Validate input path is within /work
    try:
        safe_inp = safe_resolve("/work", inp)
    except SafePathError:
        raise SystemExit(f"input path not allowed: {inp}") from None
    if safe_inp is None:
        raise SystemExit(f"input video not found or not allowed: {inp}") from None

    cfg = json.loads(pathlib.Path("/work/brand.json").read_text(encoding="utf-8"))
    brands = cfg.get("brands", {})
    if brand not in brands:
        raise SystemExit(f"unknown brand {brand!r}; choose one of: {', '.join(sorted(brands))}")
    b = brands[brand]
    variants = b.get("variants", {})
    if variant not in variants:
        raise SystemExit(f"unknown variant {variant!r} for brand {brand!r}; choose one of: {', '.join(sorted(variants))}")
    v = variants[variant]
    colors = {**b["colors"], **{k: value for k, value in v.items() if k == "accent"}}
    tagline = v.get("tagline", b["tagline"])
    source = pathlib.Path(safe_inp)
    if not source.is_file():
        raise SystemExit(f"input video not found: {inp}")

    # Validate output directory is within /work
    try:
        safe_out_dir = safe_resolve("/work", "out")
    except SafePathError:
        raise SystemExit("output directory not allowed") from None
    if safe_out_dir is None:
        out_dir = pathlib.Path("/work/out")
        out_dir.mkdir(parents=True, exist_ok=True)
        safe_out_dir = str(out_dir)
    else:
        pathlib.Path(safe_out_dir).mkdir(parents=True, exist_ok=True)

    title_path = pathlib.Path(safe_out_dir) / "title.txt"
    intro_path = pathlib.Path(safe_out_dir) / "intro.txt"
    outro_path = pathlib.Path(safe_out_dir) / "outro.txt"

    title_path.write_text(title, encoding="utf-8")
    intro_path.write_text(b["intro_text"], encoding="utf-8")
    outro_path.write_text(b["outro_text"], encoding="utf-8")

    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", source.stem).strip("-")[:60] or "video"
    suffix = hashlib.sha256((str(source) + "\0" + title).encode("utf-8")).hexdigest()[:10]
    font = str(b.get("font", "DejaVu Sans")).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    for name, fmt in cfg["formats"].items():
        w, h = int(fmt["w"]), int(fmt["h"])
        title_size = min(h // 24, int(w * 0.85 / (max(len(title), 1) * 0.6)))
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color={hexc(colors['bg'])},"
            f"drawtext=font='{font}':textfile=/work/out/title.txt:fontcolor={hexc(colors['fg'])}:fontsize={title_size}:"
            f"x=(w-text_w)/2:y=h*0.06:box=1:boxcolor={hexc(colors['accent'])}@0.85:boxborderw={max(1, h // 90)},"
            f"drawtext=font='{font}':textfile=/work/out/intro.txt:fontcolor={hexc(colors['fg'])}:fontsize={max(1, h // 40)}:"
            f"x=(w-text_w)/2:y=h*0.90:enable='between(t,0,3)',"
            f"drawtext=font='{font}':textfile=/work/out/outro.txt:fontcolor={hexc(colors['fg'])}:fontsize={max(1, h // 40)}:"
            f"x=(w-text_w)/2:y=h*0.95:enable='gte(t,{max(0.0, duration - 3.0):.3f})'"
        )
        output = f"out/{slug}_{suffix}_{brand}_{variant}_{name}.mp4"
        # Validate output path is within /work
        try:
            safe_output = safe_resolve("/work", output)
        except SafePathError:
            raise SystemExit(f"output path not allowed: {output}") from None
        if safe_output is None:
            raise SystemExit(f"output path not allowed: {output}") from None
        argv = ["-y", "-i", inp, "-vf", vf, "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-c:a", "copy", output]
        args_path = pathlib.Path(safe_out_dir) / f"ffmpeg-{name}.args"
        args_path.write_bytes(b"\0".join(a.encode("utf-8") for a in argv) + b"\0")
    print(f"Prepared {len(cfg['formats'])} ffmpeg argument files; tagline for captions: {tagline}", file=sys.stderr)


if __name__ == "__main__":
    main()
