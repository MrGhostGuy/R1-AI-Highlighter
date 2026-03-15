# Created by Jeff Hollaway

from modules.config import PipelineConfig
from modules.pipeline import HighlighterPipeline
__version__ = "2.0.0"
__all__ = ["PipelineConfig", "HighlighterPipeline"]


# Multimodal Pipeline Modules
from modules.vod_segmenter import VodSegmenter, VodSegment
from modules.embedding_generator import MultimodalEmbedder, SegmentEmbeddings
from modules.segment_summarizer import SegmentSummarizer, SegmentSummary
from modules.llm_scorer import LLMScorer, SegmentScores
from modules.clip_merger import ClipMerger, MergedClip
from modules.clip_output import ClipOutputGenerator, ClipMetadata