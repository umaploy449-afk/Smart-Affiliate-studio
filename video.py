import subprocess
from pathlib import Path

def create_slideshow(image_paths, output_path, seconds_per_image=3):
    """Create a simple MP4 slideshow using FFmpeg. Requires ffmpeg on PATH."""
    paths = [Path(p) for p in image_paths]
    if not paths or any(not p.exists() for p in paths):
        raise FileNotFoundError("ไม่พบไฟล์ภาพที่ระบุ")
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    # Build a concat manifest; FFmpeg reads local paths only.
    manifest = out.parent / "slideshow_manifest.txt"
    lines = []
    for p in paths:
        safe = str(p.resolve()).replace("'", r"'\''")
        lines.append(f"file '{safe}'")
        lines.append(f"duration {int(seconds_per_image)}")
    lines.append(f"file '{paths[-1].resolve()}'")
    manifest.write_text("\n".join(lines), encoding="utf-8")
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(manifest),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-r", "30", "-pix_fmt", "yuv420p", str(out)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1800:])
    return str(out)
