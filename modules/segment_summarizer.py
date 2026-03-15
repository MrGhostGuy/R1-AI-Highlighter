"""JSON Summary Generator for each VOD segment."""
import json, logging, os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
logger = logging.getLogger(__name__)

@dataclass
class SegmentSummary:
    vod_id: str
    segment_index: int
    start: float
    end: float
    duration: float
    transcript: str
    transcript_confidence: float
    audio_energy: float = 0.0
    audio_spike: bool = False
    motion_intensity: float = 0.0
    scene_change: bool = False
    chat_hype: float = 0.0
    semantic_importance: float = 0.0
    has_video_embedding: bool = False
    has_audio_embedding: bool = False
    has_text_embedding: bool = False
    has_multimodal_vector: bool = False
    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

class SegmentSummarizer:
    def __init__(self, output_dir: str = "summaries"):
        self.output_dir = output_dir
    def create_summary(self, segment, embeddings=None, features=None) -> SegmentSummary:
        s = SegmentSummary(
            vod_id=segment.vod_id, segment_index=segment.index,
            start=segment.start, end=segment.end,
            duration=segment.duration, transcript=segment.transcript_text,
            transcript_confidence=segment.transcript_confidence)
        if embeddings:
            s.has_video_embedding = embeddings.video_embedding is not None
            s.has_audio_embedding = embeddings.audio_embedding is not None
            s.has_text_embedding = embeddings.text_embedding is not None
            s.has_multimodal_vector = embeddings.multimodal_vector is not None
        if features:
            s.audio_energy = getattr(features, 'audio_energy', 0.0)
            s.audio_spike = getattr(features, 'audio_spike', False)
            s.motion_intensity = getattr(features, 'motion_intensity', 0.0)
            s.scene_change = getattr(features, 'scene_change', False)
            s.chat_hype = getattr(features, 'chat_hype', 0.0)
            s.semantic_importance = getattr(features, 'semantic_importance', 0.0)
        return s
    def batch_summarize(self, segments, embeddings_list=None, features_list=None) -> List[SegmentSummary]:
        results = []
        for i, seg in enumerate(segments):
            emb = embeddings_list[i] if embeddings_list and i < len(embeddings_list) else None
            feat = features_list[i] if features_list and i < len(features_list) else None
            results.append(self.create_summary(seg, emb, feat))
        logger.info(f"Created {len(results)} segment summaries")
        return results
    def save_summaries(self, summaries: List[SegmentSummary], vod_id: str) -> str:
        out_dir = os.path.join(self.output_dir, vod_id)
        os.makedirs(out_dir, exist_ok=True)
        all_data = [s.to_dict() for s in summaries]
        path = os.path.join(out_dir, "summaries.json")
        with open(path, 'w') as f:
            json.dump(all_data, f, indent=2)
        logger.info(f"Saved {len(summaries)} summaries to {path}")
        return path
    def load_summaries(self, vod_id: str) -> List[Dict]:
        path = os.path.join(self.output_dir, vod_id, "summaries.json")
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
        return []