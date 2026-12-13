"""
منشئ مخطط الحركة والإطارات الطولية (Shorts 9:16) بستايل أبل
يتكامل مع بيانات المشاهد في apple_motion_nine_stories_data.py
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from apple_motion_nine_stories_data import AUDIO_FILE, SCENES, SHORTS_CONFIG


@dataclass
class SceneTimelineSpec:
    index: int
    id: str
    start_sec: float
    end_sec: float
    duration_sec: float
    start_frame: int
    end_frame: int
    badge: str
    headline: str
    subtext: str
    counter_label: str
    motion_style: str
    card_rect: dict[str, int]


def build_shorts_timeline(
    scenes: list[dict[str, Any]] = SCENES,
    config: dict[str, Any] = SHORTS_CONFIG,
) -> dict[str, Any]:
    """يبني جدولاً زمنياً متكاملاً لفيديو Shorts طولي 1080x1920."""
    fps = int(config["fps"])
    width = int(config["width"])
    height = int(config["height"])
    margins = config["safe_margins"]

    card_x = int(margins["horizontal"])
    card_w = width - (int(margins["horizontal"]) * 2)
    card_y = int(margins["top"]) + 140
    card_h = height - card_y - int(margins["bottom"]) - 120

    specs: list[SceneTimelineSpec] = []
    max_end_sec = 0.0

    for scene in scenes:
        start_sec = float(scene["start_sec"])
        end_sec = float(scene["end_sec"])
        duration_sec = round(max(0.1, end_sec - start_sec), 3)
        max_end_sec = max(max_end_sec, end_sec)

        specs.append(
            SceneTimelineSpec(
                index=int(scene["index"]),
                id=str(scene["id"]),
                start_sec=start_sec,
                end_sec=end_sec,
                duration_sec=duration_sec,
                start_frame=int(round(start_sec * fps)),
                end_frame=int(round(end_sec * fps)),
                badge=str(scene["badge"]),
                headline=str(scene["headline"]),
                subtext=str(scene["subtext"]),
                counter_label=str(scene["counter_label"]),
                motion_style=str(scene["motion_style"]),
                card_rect={
                    "x": card_x,
                    "y": card_y,
                    "width": card_w,
                    "height": card_h,
                },
            )
        )

    return {
        "audio_file": AUDIO_FILE,
        "width": width,
        "height": height,
        "aspect_ratio": config["aspect_ratio"],
        "fps": fps,
        "total_duration_sec": round(max_end_sec, 3),
        "total_frames": int(round(max_end_sec * fps)),
        "style": config,
        "scenes": [asdict(s) for s in specs],
    }


def export_timeline_json(output_path: str | Path = "shorts_timeline.json") -> Path:
    """يحفظ ملف الجدول الزمني بصيغة JSON لاستخدامه في محركات المونتاج."""
    target = Path(output_path)
    payload = build_shorts_timeline()
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def render_preview_frames(output_dir: str | Path = "preview_frames") -> list[Path]:
    """
    يولّد صوراً مبدئية (1080x1920) لكل مشهد بستايل أبل إذا كانت مكتبة Pillow متوفرة.
    """
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return []

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    timeline = build_shorts_timeline()
    created: list[Path] = []

    palette = SHORTS_CONFIG["palette"]
    width = timeline["width"]
    height = timeline["height"]

    for scene in timeline["scenes"]:
        img = Image.new("RGB", (width, height), palette["bg_base"])
        draw = ImageDraw.Draw(img)

        rect = scene["card_rect"]
        x0, y0 = rect["x"], rect["y"]
        x1, y1 = x0 + rect["width"], y0 + rect["height"]

        draw.rounded_rectangle(
            [x0, y0, x1, y1],
            radius=SHORTS_CONFIG["motion_presets"]["card_corner_radius"],
            fill="#141720",
            outline="#2E3446",
            width=2,
        )

        draw.text(
            (x0 + 48, y0 + 56),
            f"{scene['counter_label']}  •  {scene['badge']}",
            fill=palette["text_secondary"],
        )
        draw.text(
            (x0 + 48, y0 + 140),
            scene["headline"],
            fill=palette["text_primary"],
        )
        draw.text(
            (x0 + 48, y0 + 240),
            scene["subtext"],
            fill=palette["text_secondary"],
        )

        frame_file = out_path / f"scene_{scene['index']:02d}_{scene['id']}.png"
        img.save(frame_file)
        created.append(frame_file)

    return created


if __name__ == "__main__":
    exported = export_timeline_json()
    print(f"Exported vertical Shorts timeline to: {exported}")
