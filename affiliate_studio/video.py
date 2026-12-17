import subprocess
from pathlib import Path

def create_slideshow(image_paths, output_path, seconds_per_image=3):
    """Create a simple MP4 slideshow using FFmpeg. Requires ffmpeg on PATH."""
    paths = [Path(p) for p in image_paths]
    if not paths or any(not p.exists() for p in paths):
        raise FileNotFoundError("ไม่พบไฟล์ภาพที่ระบุ")
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
import subprocess
from pathlib import Path


def create_slideshow(
    image_paths,
    output_path,
    seconds_per_image=3,
    overlay_text="",
    audio_path=None
):
    """Create an MP4 slideshow with optional text and background music."""

    paths = [Path(p) for p in image_paths]

    if not paths or any(not p.exists() for p in paths):
        raise FileNotFoundError("ไม่พบไฟล์ภาพที่ระบุ")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    manifest = out.parent / "slideshow_manifest.txt"
    lines = []

    for p in paths:
        safe = str(p.resolve()).replace("'", r"'\''")
        lines.append(f"file '{safe}'")
        lines.append(f"duration {int(seconds_per_image)}")

    lines.append(f"file '{paths[-1].resolve()}'")
    manifest.write_text("\n".join(lines), encoding="utf-8")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(manifest)
    ]

    total_duration = len(paths) * int(seconds_per_image)

    filters = [
        "scale=1080:1920:force_original_aspect_ratio=decrease",
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
        "format=yuv420p"
    ]

    if overlay_text.strip():
        text_file = out.parent / "video_text.txt"
        text_file.write_text(overlay_text, encoding="utf-8")

        font_file = "/usr/share/fonts/truetype/tlwg/Garuda.ttf"

        if not Path(font_file).exists():
            raise RuntimeError("ไม่พบฟอนต์ภาษาไทย กรุณาตรวจสอบ packages.txt")

        filters.append(
            f"drawtext=fontfile={font_file}:"
            f"textfile={text_file.resolve()}:"
            "fontcolor=white:fontsize=48:"
            "borderw=3:bordercolor=black:"
            "x=(w-text_w)/2:y=h-text_h-100"
        )

    cmd += ["-vf", ",".join(filters), "-r", "30"]

    if audio_path:
        audio = Path(audio_path)

        if not audio.exists():
            raise FileNotFoundError("ไม่พบไฟล์เพลงประกอบ")

        cmd += [
            "-stream_loop", "-1",
            "-i", str(audio)
        ]
        cmd += [
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-t", str(total_duration),
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest"
        ]
    else:
        cmd += ["-t", str(total_duration)]

    cmd += [
        "-pix_fmt", "yuv420p",
        "-c:v", "libx264",
        "-movflags", "+faststart",
        str(out)
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1800:])

    return str(out)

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
