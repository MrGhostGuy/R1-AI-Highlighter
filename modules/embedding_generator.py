"""Embedding Generation - CLIP/SigLIP for video, PANNs for audio, sentence-transformer for text."""
import numpy as np
import logging, os, json
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
logger = logging.getLogger(__name__)

CLIP_DIM = 512
AUDIO_EMB_DIM = 2048
TEXT_EMB_DIM = 384
MULTIMODAL_DIM = CLIP_DIM + AUDIO_EMB_DIM + TEXT_EMB_DIM

@dataclass
class SegmentEmbeddings:
    segment_index: int
    start: float
    end: float
    video_embedding: Optional[np.ndarray] = None
    audio_embedding: Optional[np.ndarray] = None
    text_embedding: Optional[np.ndarray] = None
    multimodal_vector: Optional[np.ndarray] = None
    def to_dict(self):
        return {"segment_index": self.segment_index, "start": self.start, "end": self.end,
                "has_video": self.video_embedding is not None, "has_audio": self.audio_embedding is not None,
                "has_text": self.text_embedding is not None, "has_multimodal": self.multimodal_vector is not None}

class VideoEmbedder:
    """Generate CLIP/SigLIP embeddings from video frames."""
    def __init__(self, model_name="ViT-B/32", device="cpu"):
        self.model_name = model_name; self.device = device; self.model = None; self.preprocess = None
    def load_model(self):
        try:
            import clip
            self.model, self.preprocess = clip.load(self.model_name, device=self.device)
            logger.info(f"Loaded CLIP model {self.model_name}")
        except ImportError:
            logger.warning("CLIP not available, using simulated embeddings")
    def embed_frames(self, frames_dir):
        if frames_dir and os.path.isdir(frames_dir):
            frame_files = sorted([f for f in os.listdir(frames_dir) if f.endswith('.jpg')])
            if not frame_files: return np.random.randn(CLIP_DIM).astype(np.float32)
            if self.model is not None:
                try:
                    from PIL import Image; import torch
                    embeddings = []
                    for ff in frame_files:
                        img = self.preprocess(Image.open(os.path.join(frames_dir, ff))).unsqueeze(0).to(self.device)
                        with torch.no_grad(): emb = self.model.encode_image(img)
                        embeddings.append(emb.cpu().numpy().flatten())
                    return np.mean(embeddings, axis=0).astype(np.float32)
                except Exception as e:
                    logger.error(f"CLIP embedding failed: {e}")
            n_frames = len(frame_files)
            np.random.seed(hash(frames_dir) % 2**31)
            return np.random.randn(CLIP_DIM).astype(np.float32) * (0.5 + 0.1 * n_frames)
        return np.zeros(CLIP_DIM, dtype=np.float32)

class AudioEmbedder:
    """Generate PANNs/CLIP-audio embeddings from audio segments."""
    def __init__(self, model_name="Cnn14", device="cpu"):
        self.model_name = model_name; self.device = device; self.model = None
    def load_model(self):
        try:
            import panns_inference
            self.model = panns_inference.AudioTagging(checkpoint_path=None, device=self.device)
            logger.info("Loaded PANNs model")
        except ImportError:
            logger.warning("PANNs not available, using simulated embeddings")
    def embed_audio(self, audio_path):
        if audio_path and os.path.isfile(audio_path):
            if self.model is not None:
                try:
                    import librosa
                    audio, sr = librosa.load(audio_path, sr=32000, mono=True)
                    clipwise, embedding = self.model.inference(audio[None, :])
                    return embedding.flatten().astype(np.float32)
                except Exception as e:
                    logger.error(f"PANNs embedding failed: {e}")
            np.random.seed(hash(audio_path) % 2**31)
            try:
                sz = os.path.getsize(audio_path)
                energy = min(sz / 32000.0, 5.0)
            except: energy = 1.0
            return np.random.randn(AUDIO_EMB_DIM).astype(np.float32) * energy
        return np.zeros(AUDIO_EMB_DIM, dtype=np.float32)

class TextEmbedder:
    """Generate sentence-transformer embeddings from transcript text."""
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model_name = model_name; self.model = None
    def load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Loaded sentence-transformer: {self.model_name}")
        except ImportError:
            logger.warning("sentence-transformers not available, using simulated embeddings")
    def embed_text(self, text):
        if text and text.strip():
            if self.model is not None:
                try:
                    return self.model.encode(text, convert_to_numpy=True).astype(np.float32)
                except Exception as e:
                    logger.error(f"Text embedding failed: {e}")
            np.random.seed(hash(text) % 2**31)
            word_count = len(text.split())
            return np.random.randn(TEXT_EMB_DIM).astype(np.float32) * (0.3 + 0.05 * min(word_count, 20))
        return np.zeros(TEXT_EMB_DIM, dtype=np.float32)

class MultimodalEmbedder:
    """Orchestrates all embedders and produces unified multimodal vectors."""
    def __init__(self, device="cpu"):
        self.video_embedder = VideoEmbedder(device=device)
        self.audio_embedder = AudioEmbedder(device=device)
        self.text_embedder = TextEmbedder()
        self._loaded = False
    def load_models(self):
        self.video_embedder.load_model(); self.audio_embedder.load_model(); self.text_embedder.load_model()
        self._loaded = True; logger.info("All embedding models loaded")
    def generate_embeddings(self, segment):
        if not self._loaded: self.load_models()
        embs = SegmentEmbeddings(segment_index=segment.index, start=segment.start, end=segment.end)
        embs.video_embedding = self.video_embedder.embed_frames(segment.frames_dir)
        embs.audio_embedding = self.audio_embedder.embed_audio(segment.audio_path)
        embs.text_embedding = self.text_embedder.embed_text(segment.transcript_text)
        v_norm = embs.video_embedding / (np.linalg.norm(embs.video_embedding) + 1e-8)
        a_norm = embs.audio_embedding / (np.linalg.norm(embs.audio_embedding) + 1e-8)
        t_norm = embs.text_embedding / (np.linalg.norm(embs.text_embedding) + 1e-8)
        embs.multimodal_vector = np.concatenate([v_norm, a_norm, t_norm]).astype(np.float32)
        return embs
    def batch_generate(self, segments):
        results = []
        for seg in segments:
            results.append(self.generate_embeddings(seg))
        logger.info(f"Generated embeddings for {len(results)} segments")
        return results
