"""Clip Merger - Merge adjacent high-score segments and handle forced clips."""
import re, logging
from typing import List, Optional, Tuple
from dataclasses import dataclass, field
logger = logging.getLogger(__name__)

CLIP_MIN_DURATION = 30.0
CLIP_MAX_DURATION = 120.0
SCORE_THRESHOLD = 6.0
FORCED_PHRASES = ["clip that","clip it","that's a clip","save that","highlight that","clip this"]

@dataclass
class MergedClip:
    start: float
    end: float
    segments: List[int] = field(default_factory=list)
    avg_score: float = 0.0
    max_score: float = 0.0
    forced: bool = False
    force_phrase: str = ""
    @property
    def duration(self) -> float:
        return self.end - self.start
    def is_valid(self) -> bool:
        return CLIP_MIN_DURATION <= self.duration <= CLIP_MAX_DURATION

class ClipMerger:
    def __init__(self, score_threshold=SCORE_THRESHOLD, min_dur=CLIP_MIN_DURATION, max_dur=CLIP_MAX_DURATION):
        self.score_threshold = score_threshold
        self.min_dur = min_dur; self.max_dur = max_dur
    def find_high_score_segments(self, scores) -> List[int]:
        return [i for i,s in enumerate(scores) if s.composite_score >= self.score_threshold]
    def merge_adjacent(self, high_indices, scores, segments) -> List[MergedClip]:
        if not high_indices: return []
        groups, current = [], [high_indices[0]]
        for i in range(1, len(high_indices)):
            if high_indices[i] - high_indices[i-1] <= 2:
                current.append(high_indices[i])
            else:
                groups.append(current); current = [high_indices[i]]
        groups.append(current)
        clips = []
        for group in groups:
            grp_scores = [scores[i] for i in group]
            start = segments[group[0]].start; end = segments[group[-1]].end
            clip = MergedClip(start=start, end=end, segments=list(group),
                avg_score=sum(s.composite_score for s in grp_scores)/len(grp_scores),
                max_score=max(s.composite_score for s in grp_scores))
            clips.append(clip)
        return clips
    def enforce_duration(self, clips, segments) -> List[MergedClip]:
        result = []
        for clip in clips:
            if clip.duration < self.min_dur:
                expand = (self.min_dur - clip.duration) / 2
                clip.start = max(0, clip.start - expand)
                clip.end = clip.end + expand
            if clip.duration > self.max_dur:
                clip.end = clip.start + self.max_dur
            result.append(clip)
        return result
    def detect_forced_clips(self, segments) -> List[MergedClip]:
        forced = []
        for seg in segments:
            txt = seg.transcript_text.lower()
            for phrase in FORCED_PHRASES:
                if phrase in txt:
                    start = max(0, seg.start - 30)
                    end = seg.end + 30
                    clip = MergedClip(start=start, end=min(end, start+self.max_dur),
                        segments=[seg.index], forced=True, force_phrase=phrase,
                        avg_score=10.0, max_score=10.0)
                    forced.append(clip); break
        logger.info(f"Detected {len(forced)} forced clips from transcript phrases")
        return forced
    def merge_overlapping(self, clips: List[MergedClip]) -> List[MergedClip]:
        if not clips: return []
        clips.sort(key=lambda c: c.start)
        merged = [clips[0]]
        for clip in clips[1:]:
            if clip.start <= merged[-1].end:
                merged[-1].end = max(merged[-1].end, clip.end)
                merged[-1].segments.extend(clip.segments)
                merged[-1].avg_score = max(merged[-1].avg_score, clip.avg_score)
                merged[-1].max_score = max(merged[-1].max_score, clip.max_score)
                merged[-1].forced = merged[-1].forced or clip.forced
            else:
                merged.append(clip)
        return merged
    def process(self, segments, scores) -> List[MergedClip]:
        high_idx = self.find_high_score_segments(scores)
        clips = self.merge_adjacent(high_idx, scores, segments)
        forced = self.detect_forced_clips(segments)
        all_clips = clips + forced
        all_clips = self.merge_overlapping(all_clips)
        all_clips = self.enforce_duration(all_clips, segments)
        logger.info(f"Final clip count: {len(all_clips)}")
        return all_clips