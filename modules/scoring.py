# AI Highlighter - Enhanced Scoring Engine v2.5
import logging, math
from dataclasses import dataclass
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)

WEIGHTS = {"audio": 0.30, "chat": 0.30, "visual": 0.20, "semantic": 0.20}
SCORE_THRESHOLD = 0.55
HIGH_QUALITY_THRESHOLD = 0.80
MEDIUM_QUALITY_THRESHOLD = 0.55
MIN_CLIP = 15
MAX_CLIP = 90
MERGE_GAP = 8
MIN_DIMENSION_SCORE = 0.5
SPIKE_THRESHOLD = 0.75

@dataclass
class ScoredSegment:
    start: float = 0.0
    end: float = 0.0
    audio_energy: float = 0.0
    chat_hype: float = 0.0
    motion_intensity: float = 0.0
    semantic_importance: float = 0.0
    composite_score: float = 0.0
    quality: str = "low"
    peak_dimension: str = ""
    confidence: float = 0.0

class EnhancedScorer:
    def __init__(self, weights=None, threshold=None):
        self.weights = weights or WEIGHTS
        self.threshold = threshold or SCORE_THRESHOLD

    def _compute_score(self, audio, chat, visual, semantic):
        base = (audio * self.weights['audio'] + chat * self.weights['chat']
                + visual * self.weights['visual'] + semantic * self.weights['semantic'])
        dims = {'audio': audio, 'chat': chat, 'visual': visual, 'semantic': semantic}
        peak_dim = max(dims, key=dims.get)
        strong = sum(1 for v in dims.values() if v >= SPIKE_THRESHOLD)
        bonus = 0.10 if strong >= 3 else (0.05 if strong >= 2 else 0.0)
        if audio >= 0.7 and chat >= 0.7:
            bonus += 0.05
        weak = sum(1 for v in dims.values() if v < 0.25)
        penalty = weak * 0.03
        final = min(1.0, max(0.0, base + bonus - penalty))
        vals = list(dims.values())
        avg = sum(vals) / len(vals)
        var = sum((v - avg) ** 2 for v in vals) / len(vals)
        conf = 1.0 - min(1.0, math.sqrt(var) * 2)
        return round(final, 3), peak_dim, round(conf, 3)

    def _quality_rating(self, score, confidence):
        if score >= HIGH_QUALITY_THRESHOLD and confidence >= 0.4:
            return "high"
        elif score >= MEDIUM_QUALITY_THRESHOLD:
            return "medium"
        return "low"

    def score_segments(self, segments):
        scored = []
        for seg in segments:
            a = seg.get('audio_energy', 0.0)
            c = seg.get('chat_hype', 0.0)
            v = seg.get('motion_intensity', 0.0)
            s = seg.get('semantic_importance', 0.0)
            composite, peak, conf = self._compute_score(a, c, v, s)
            quality = self._quality_rating(composite, conf)
            if max(a, c, v, s) < MIN_DIMENSION_SCORE:
                continue
            if quality == "low":
                continue
            scored.append(ScoredSegment(
                start=seg.get('start', 0), end=seg.get('end', 0),
                audio_energy=a, chat_hype=c, motion_intensity=v,
                semantic_importance=s, composite_score=composite,
                quality=quality, peak_dimension=peak, confidence=conf))
        scored.sort(key=lambda x: x.composite_score, reverse=True)
        return scored

    def _find_peaks(self, segments):
        return [s for s in segments if s.composite_score >= self.threshold]

    def _merge_overlapping(self, segments):
        if len(segments) <= 1:
            return segments
        segments.sort(key=lambda s: s.start)
        merged = [segments[0]]
        for seg in segments[1:]:
            prev = merged[-1]
            if seg.start <= prev.end + MERGE_GAP:
                prev.end = max(prev.end, seg.end)
                if seg.composite_score > prev.composite_score:
                    prev.composite_score = seg.composite_score
                    prev.quality = seg.quality
                if prev.end - prev.start > MAX_CLIP:
                    prev.end = prev.start + MAX_CLIP
            else:
                merged.append(seg)
        return merged

    def _determine_clip_bounds(self, segments):
        for seg in segments:
            dur = seg.end - seg.start
            if dur < MIN_CLIP:
                pad = (MIN_CLIP - dur) / 2
                seg.start = max(0, seg.start - pad)
                seg.end = seg.start + MIN_CLIP
            elif dur > MAX_CLIP:
                seg.end = seg.start + MAX_CLIP
        return segments


# === Multimodal Scoring Integration ===
MULTIMODAL_DIMENSIONS = ["highlight_score","hype","surprise","humor","skill","narrative","virality"]

class MultimodalScorer:
    """Integrates LLM scoring with existing feature-based scoring."""
    def __init__(self, feature_weight=0.3, llm_weight=0.7):
        self.feature_weight = feature_weight
        self.llm_weight = llm_weight
    def combine_scores(self, feature_score, llm_scores):
        if llm_scores is None:
            return feature_score
        composite = llm_scores.composite_score if hasattr(llm_scores, 'composite_score') else 0.0
        return self.feature_weight * feature_score + self.llm_weight * composite
    def rank_segments(self, segments_with_scores):
        ranked = sorted(segments_with_scores, key=lambda x: x[1], reverse=True)
        return ranked
    def get_top_segments(self, segments_with_scores, top_n=10):
        ranked = self.rank_segments(segments_with_scores)
        return ranked[:top_n]