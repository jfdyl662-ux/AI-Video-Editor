"""
مولّد مشاهد فيديو موشن جرافيك طولي (ستايل أبل - 9:16) مبني على بيانات apple_motion_nine_stories_data.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from apple_motion_nine_stories_data import AUDIO_FILE, SCENES, STYLE_CONFIG


def build_shorts_manifest(output_path: Path | None = None) -> dict[str, Any]:
    """يُنشئ ملف خطة زمنية وبصرية متكاملة لتوليد فيديو MP4 طولي بدقة 1080x1920."""
    width, height = STYLE_CONFIG["resolution"]
    fps = STYLE_CONFIG["fps"]

    rendered_scenes = []
    for scene in SCENES:
        start_sec = float(scene["start_sec"])
        end_sec = float(scene["end_sec"])
        duration_sec = round(max(0.0, end_sec - start_sec), 3)
        rendered_scenes.append(
            {
                "index": scene["index"],
                "id": scene["id"],
                "start_sec": start_sec,
                "end_sec": end_sec,
                "duration_sec": duration_sec,
                "start_frame": int(round(start_sec * fps)),
                "end_frame": int(round(end_sec * fps)),
                "counter_label": scene["counter_label"],
                "badge": scene["badge"],
                "headline": scene["headline"],
                "subtext": scene["subtext"],
                "visual_cue": scene["visual_cue"],
                "transition": scene["transition"],
            }
        )

    total_duration_sec = max((s["end_sec"] for s in rendered_scenes), default=0.0)
    manifest = {
        "project": "apple-motion-nine-stories-shorts",
        "audio_source": AUDIO_FILE,
        "recommended_output_format": "mp4",
        "video_codec": "libx264",
        "audio_codec": "aac",
        "pixel_format": "yuv420p",
        "resolution": {"width": width, "height": height, "aspect_ratio": STYLE_CONFIG["aspect_ratio"]},
        "fps": fps,
        "total_duration_sec": total_duration_sec,
        "total_frames": int(round(total_duration_sec * fps)),
        "style": STYLE_CONFIG,
        "scenes": rendered_scenes,
    }

    if output_path is not None:
        output_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    return manifest


if __name__ == "__main__":
    out = Path(__file__).with_name("shorts_render_manifest.json")
    data = build_shorts_manifest(out)
    print(f"Generated {out.name} with {len(data['scenes'])} scenes ({data['total_duration_sec']}s).")
