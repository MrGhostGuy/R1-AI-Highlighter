# Created by Jeff Hollaway

"""
AI Highlighter - Module 6: Vertical Rendering Engine
Renders clips as vertical 9:16 videos with captions.
Function: render_clip(vod_id, media_path, clip, transcript, title, style_preset) -> RenderedClip
Output: 1080x1920, H.264, AAC audio, 30fps
"""

import os
import subprocess
import uuid
import logging
from .models import RenderedClip

logger = logging.getLogger(__name__)

class RenderConfig:
    WIDTH = 1080
    HEIGHT = 1920
    CODEC = "libx264"
    AUDIO_CODEC = "aac"
    FPS = 30
    CRF = 16
    PRESET = "slow"
    VIDEO_BITRATE = "8M"
    AUDIO_BITRATE = "192k"
    PROFILE = "high"
    LEVEL = "4.2"
    PIX_FMT = "yuv420p"
    CAPTION_FONT = "Arial Bold"
    CAPTION_FONT_SIZE = 58
    CAPTION_MAX_CHARS = 28
    CAPTION_MAX_LINES = 2
    CAPTION_COLOR = "&H00FFFFFF"
    CAPTION_OUTLINE_COLOR = "&H00000000"
    CAPTION_SHADOW_COLOR = "&H80000000"
    CAPTION_OUTLINE_WIDTH = 3
    CAPTION_SHADOW_DEPTH = 2
    CAPTION_Y_POSITION = 0.72
    CAPTION_SPACING = 0.5
    SAFE_MARGIN = 60

class CaptionRenderer:
    def __init__(self, config):
        self.config = config

    def _wrap_text(self, text):
        words = text.split()
        lines, current = [], ""
        for word in words:
            if len(current) + len(word) + 1 <= self.config.CAPTION_MAX_CHARS:
                current = f"{current} {word}".strip()
            else:
                if current:
                    lines.append(current)
                current = word
                if len(lines) >= self.config.CAPTION_MAX_LINES - 1 and len(current) + len(word) > self.config.CAPTION_MAX_CHARS:
                    break
        if current:
            lines.append(current)
        return lines[:self.config.CAPTION_MAX_LINES]

    def generate_ass_subtitles(self, transcript, clip_start, clip_end, output_path):
        header = "[Script Info]\n"
        header += "Title: AI Highlighter Captions\n"
        header += "ScriptType: v4.00+\n"
        header += "WrapStyle: 0\n"
        header += "PlayResX: 1080\n"
        header += "PlayResY: 1920\n"
        header += "ScaledBorderAndShadow: yes\n\n"
        header += "[V4+ Styles]\n"
        header += "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
        header += "Style: Default,Arial Bold,58,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0.5,0,1,3,1.5,2,40,40,350\n\n"
        header += "[Events]\n"
        header += "Format: Layer,Start,End,Style,Text\n"
        events = []
        for seg in transcript:
            if seg.end < clip_start or seg.start > clip_end:
                continue
            s = max(0, seg.start - clip_start)
            e = min(clip_end - clip_start, seg.end - clip_start)
            lines = self._wrap_text(seg.text)
            text = "\\N".join(lines)
            sh, sm, ss = int(s // 3600), int((s % 3600) // 60), s % 60
            eh, em, es = int(e // 3600), int((e % 3600) // 60), e % 60
            events.append(f"Dialogue: 0,{sh}:{sm:02d}:{ss:05.2f},{eh}:{em:02d}:{es:05.2f},Default,,0,0,0,,{text}")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(header + "\n".join(events) + "\n")
        logger.info(f"Generated ASS subtitles: {output_path}")


def render_clip(vod_id, media_path, clip, transcript, title, summary, quality_rating,
                quality_preset="default"):
    clip_id = str(uuid.uuid4())[:8]
    out_dir = os.path.join(os.path.dirname(media_path), "rendered_clips")
    os.makedirs(out_dir, exist_ok=True)
    output_path = os.path.join(out_dir, f"{vod_id}_{clip_id}.mp4")
    sub_path = os.path.join(out_dir, f"{vod_id}_{clip_id}.ass")
    config = RenderConfig()
    captions = CaptionRenderer(config)
    captions.generate_ass_subtitles(transcript, clip.start, clip.end, sub_path)
    vf = (f"crop=ih*9/16:ih,scale={config.WIDTH}:{config.HEIGHT}:flags=lanczos,"
          f"ass={sub_path}")
    cmd = ["ffmpeg", "-i", media_path,
           "-ss", str(clip.start), "-to", str(clip.end),
           "-vf", vf,
           "-c:v", config.CODEC,
           "-preset", config.PRESET,
           "-crf", str(config.CRF),
           "-profile:v", config.PROFILE,
           "-level:v", config.LEVEL,
           "-pix_fmt", config.PIX_FMT,
           "-b:v", config.VIDEO_BITRATE,
           "-maxrate", "10M",
           "-bufsize", "16M",
           "-c:a", config.AUDIO_CODEC,
           "-b:a", config.AUDIO_BITRATE,
           "-ar", "48000",
           "-ac", "2",
           "-r", str(config.FPS),
           "-movflags", "+faststart",
           "-y", output_path]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=600)
        logger.info(f"Rendered clip {clip_id} to {output_path}")
    except Exception as e:
        logger.error(f"Render failed: {e}")
        raise
    rendered = RenderedClip(
        id=clip_id, vod_id=vod_id, start=clip.start, end=clip.end,
        title=title, summary=summary, quality_rating=quality_rating,
        output_path=output_path, source=clip.source,
        format_spec={"resolution": f"{config.WIDTH}x{config.HEIGHT}",
                     "codec": "H.264", "audio_codec": "AAC",
                     "fps": config.FPS, "aspect_ratio": "9:16"})
    return rendered
