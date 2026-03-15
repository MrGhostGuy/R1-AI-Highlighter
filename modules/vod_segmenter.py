"""VOD Segmentation Engine - Splits VODs into 2-5 second segments."""
import subprocess, json, os, logging
from dataclasses import dataclass, field
from typing import List, Optional
logger = logging.getLogger(__name__)
SEGMENT_MIN, SEGMENT_MAX, SEGMENT_DEFAULT = 2.0, 5.0, 3.0

@dataclass
class VodSegment:
    vod_id: str; index: int; start: float; end: float
    audio_path: Optional[str] = None; frames_dir: Optional[str] = None
    transcript_text: str = ""; transcript_confidence: float = 0.0
    @property
    def duration(self): return self.end - self.start
    @property
    def mid_point(self): return (self.start + self.end) / 2.0

class VodSegmenter:
    def __init__(self, segment_duration=SEGMENT_DEFAULT, output_dir="segments"):
        self.segment_duration = max(SEGMENT_MIN, min(SEGMENT_MAX, segment_duration))
        self.output_dir = output_dir
    def get_vod_duration(self, vod_path):
        cmd = ["ffprobe","-v","quiet","-print_format","json","-show_format",vod_path]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return float(json.loads(r.stdout)["format"]["duration"])
        except Exception as e:
            logger.error(f"Failed to get VOD duration: {e}"); raise
    def create_segments(self, vod_id, vod_path, duration=None):
        if duration is None: duration = self.get_vod_duration(vod_path)
        segments, ct, idx = [], 0.0, 0
        while ct < duration:
            se = min(ct + self.segment_duration, duration)
            if se - ct < SEGMENT_MIN and idx > 0:
                segments[-1] = VodSegment(vod_id=vod_id, index=segments[-1].index, start=segments[-1].start, end=se)
            else:
                segments.append(VodSegment(vod_id=vod_id, index=idx, start=ct, end=se)); idx += 1
            ct = se
        logger.info(f"Created {len(segments)} segments from VOD {vod_id} ({duration:.1f}s)")
        return segments
    def extract_segment_audio(self, vod_path, segment):
        seg_dir = os.path.join(self.output_dir, segment.vod_id); os.makedirs(seg_dir, exist_ok=True)
        ap = os.path.join(seg_dir, f"seg_{segment.index:05d}.wav")
        cmd = ["ffmpeg","-y","-i",vod_path,"-ss",str(segment.start),"-t",str(segment.duration),"-vn","-acodec","pcm_s16le","-ar","16000","-ac","1",ap]
        try:
            subprocess.run(cmd, capture_output=True, timeout=60, check=True); segment.audio_path = ap; return ap
        except Exception as e:
            logger.error(f"Audio extraction failed seg {segment.index}: {e}"); return ""
    def extract_segment_frames(self, vod_path, segment, fps=2):
        sd = os.path.join(self.output_dir, segment.vod_id, f"frames_{segment.index:05d}"); os.makedirs(sd, exist_ok=True)
        cmd = ["ffmpeg","-y","-i",vod_path,"-ss",str(segment.start),"-t",str(segment.duration),"-vf",f"fps={fps}","-q:v","2",os.path.join(sd,"frame_%03d.jpg")]
        try:
            subprocess.run(cmd, capture_output=True, timeout=60, check=True); segment.frames_dir = sd; return sd
        except Exception as e:
            logger.error(f"Frame extraction failed seg {segment.index}: {e}"); return ""
    def extract_all_features(self, vod_path, segments):
        for seg in segments:
            self.extract_segment_audio(vod_path, seg); self.extract_segment_frames(vod_path, seg)
        logger.info(f"Extracted features for {sum(1 for s in segments if s.audio_path and s.frames_dir)}/{len(segments)} segments")
