import os

def wf(p, c):
    with open(p, 'w', newline='\n') as f:
        f.write(c)
    print(f"Wrote {len(c)} to {p}")

# ============================================================
# FILE 1: modules/vod_segmenter.py - VOD Segmentation Engine
# ============================================================
wf('modules/vod_segmenter.py', '''"""
VOD Segmentation Engine - Splits VODs into 2-5 second segments
for multimodal analysis pipeline.
"""
import subprocess
import json
import os
import logging
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)

SEGMENT_MIN = 2.0
SEGMENT_MAX = 5.0
SEGMENT_DEFAULT = 3.0


@dataclass
class VodSegment:
    """Represents a single 2-5 second segment of a VOD."""
    vod_id: str
    index: int
    start: float
    end: float
    audio_path: Optional[str] = None
    frames_dir: Optional[str] = None
    transcript_text: str = ""
    transcript_confidence: float = 0.0

    @property
    def duration(self) -> float:
        return self.end - self.start

    @property
    def mid_point(self) -> float:
        return (self.start + self.end) / 2.0


class VodSegmenter:
    """Splits a VOD file into fixed-duration segments."""

    def __init__(self, segment_duration: float = SEGMENT_DEFAULT,
                 output_dir: str = "segments"):
        self.segment_duration = max(SEGMENT_MIN,
                                     min(SEGMENT_MAX, segment_duration))
        self.output_dir = output_dir

    def get_vod_duration(self, vod_path: str) -> float:
        """Get the total duration of a VOD file using ffprobe."""
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format", vod_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True,
                                     text=True, timeout=30)
            info = json.loads(result.stdout)
            return float(info["format"]["duration"])
        except Exception as e:
            logger.error(f"Failed to get VOD duration: {e}")
            raise

    def create_segments(self, vod_id: str, vod_path: str,
                        duration: Optional[float] = None) -> List[VodSegment]:
        """Split a VOD into fixed-duration segments."""
        if duration is None:
            duration = self.get_vod_duration(vod_path)

        segments = []
        current_time = 0.0
        index = 0

        while current_time < duration:
            seg_end = min(current_time + self.segment_duration, duration)
            if seg_end - current_time < SEGMENT_MIN and index > 0:
                segments[-1] = VodSegment(
                    vod_id=vod_id, index=segments[-1].index,
                    start=segments[-1].start, end=seg_end
                )
            else:
                segments.append(VodSegment(
                    vod_id=vod_id, index=index,
                    start=current_time, end=seg_end
                ))
                index += 1
            current_time = seg_end

        logger.info(f"Created {len(segments)} segments from VOD "
                     f"{vod_id} ({duration:.1f}s)")
        return segments

    def extract_segment_audio(self, vod_path: str,
                               segment: VodSegment) -> str:
        """Extract audio for a single segment using ffmpeg."""
        seg_dir = os.path.join(self.output_dir, segment.vod_id)
        os.makedirs(seg_dir, exist_ok=True)
        audio_path = os.path.join(seg_dir,
                                   f"seg_{segment.index:05d}.wav")
        cmd = [
            "ffmpeg", "-y", "-i", vod_path,
            "-ss", str(segment.start),
            "-t", str(segment.duration),
            "-vn", "-acodec", "pcm_s16le",
            "-ar", "16000", "-ac", "1",
            audio_path
        ]
        try:
            subprocess.run(cmd, capture_output=True, timeout=60,
                            check=True)
            segment.audio_path = audio_path
            return audio_path
        except subprocess.CalledProcessError as e:
            logger.error(f"Audio extraction failed for segment "
                          f"{segment.index}: {e}")
            return ""

    def extract_segment_frames(self, vod_path: str,
                                segment: VodSegment,
                                fps: int = 2) -> str:
        """Extract video frames for a single segment."""
        seg_dir = os.path.join(self.output_dir, segment.vod_id,
                                f"frames_{segment.index:05d}")
        os.makedirs(seg_dir, exist_ok=True)
        cmd = [
            "ffmpeg", "-y", "-i", vod_path,
            "-ss", str(segment.start),
            "-t", str(segment.duration),
            "-vf", f"fps={fps}",
            "-q:v", "2",
            os.path.join(seg_dir, "frame_%03d.jpg")
        ]
        try:
            subprocess.run(cmd, capture_output=True, timeout=60,
                            check=True)
            segment.frames_dir = seg_dir
            return seg_dir
        except subprocess.CalledProcessError as e:
            logger.error(f"Frame extraction failed for segment "
                          f"{segment.index}: {e}")
            return ""

    def extract_all_features(self, vod_path: str,
                              segments: List[VodSegment]) -> None:
        """Extract audio and frames for all segments."""
        for seg in segments:
            self.extract_segment_audio(vod_path, seg)
            self.extract_segment_frames(vod_path, seg)
        extracted = sum(1 for s in segments
