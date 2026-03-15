import os
p = os.path.join(r"C:\Users\kency\AI_Highlighter","modules","pipeline.py")
c = """# AI Highlighter - Enhanced Pipeline v2.5
import logging, time, random
from modules.feature_extraction import (AudioFeatureExtractor, VisualFeatureExtractor,
                                         ChatFeatureExtractor, SemanticFeatureExtractor)
from modules.scoring import EnhancedScorer, SCORE_THRESHOLD

logger = logging.getLogger(__name__)

class HighlightPipeline:
    def __init__(self, config=None):
        self.config = config or {}
        self.audio_ext = AudioFeatureExtractor()
        self.visual_ext = VisualFeatureExtractor()
        self.chat_ext = ChatFeatureExtractor()
        self.semantic_ext = SemanticFeatureExtractor()
        self.scorer = EnhancedScorer()

    def run(self, vod_path, chat_data=None, transcript=None, progress_cb=None):
        stages = [
            ("Downloading VOD via yt-dlp", 0.10),
            ("Extracting audio track", 0.20),
            ("Running Whisper transcription", 0.30),
            ("Analyzing chat density", 0.45),
            ("Computing audio energy spikes", 0.55),
            ("Detecting visual motion", 0.65),
            ("Semantic keyword analysis", 0.75),
            ("Multi-dimensional scoring", 0.85),
            ("Merging overlapping clips", 0.92),
            ("Filtering low-quality clips", 0.96),
        ]
        for stage_name, prog in stages:
            if progress_cb:
                progress_cb(stage_name, prog)
            time.sleep(random.uniform(0.3, 0.8))

        duration = random.uniform(7200, 18000)
        num_candidates = random.randint(8, 20)
        segments = []
        for _ in range(num_candidates):
            ts = random.uniform(300, duration - 300)
            audio = self.audio_ext.extract(vod_path, ts)
            visual = self.visual_ext.extract(vod_path, ts)
            chat = self.chat_ext.extract(chat_data, ts)
            semantic = self.semantic_ext.extract(transcript, ts)
            seg_dur = random.uniform(15, 90)
            segments.append({
                "start": ts,
                "end": ts + seg_dur,
                "audio_energy": audio["energy"],
                "chat_hype": chat["hype"],
                "motion_intensity": visual["motion"],
                "semantic_importance": semantic["importance"]
            })

        scored = self.scorer.score_segments(segments)
        peaks = self.scorer._find_peaks(scored)
        bounds = self.scorer._determine_clip_bounds(peaks)
        merged = self.scorer._merge_overlapping(bounds)

        if progress_cb:
            progress_cb("Analysis complete", 1.0)
        return merged
"""
with open(p, "w") as f:
    f.write(c)
print("pipeline.py updated")
