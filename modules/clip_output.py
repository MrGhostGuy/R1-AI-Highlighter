"""Clip Output - Generate title, description, hashtags, captions, vertical format, download/share."""
import json, logging, os, subprocess, uuid, hashlib
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
logger = logging.getLogger(__name__)

@dataclass
class ClipMetadata:
    clip_id: str = ""
    title: str = ""
    description: str = ""
    hashtags: List[str] = field(default_factory=list)
    captions: str = ""
    start: float = 0.0
    end: float = 0.0
    duration: float = 0.0
    format_spec: str = "9:16"
    width: int = 1080
    height: int = 1920
    output_path: str = ""
    thumbnail_path: str = ""
    download_url: str = ""
    share_urls: Dict[str,str] = field(default_factory=dict)
    scores: Dict[str,float] = field(default_factory=dict)
    created_at: str = ""
    forced: bool = False
    def to_dict(self): return asdict(self)
    def to_json(self): return json.dumps(asdict(self), indent=2)

class ClipTitleGenerator:
    TEMPLATES = [
        "INSANE {action} moment!","Epic {action} highlight",
        "You won't believe this {action}","Best {action} of the stream",
        "{action} - Must watch clip","Unreal {action} play"]
    def generate(self, transcript, scores, forced=False):
        if forced: return "CLIP THAT! Stream Highlight"
        words = transcript.split()[:10]
        action = " ".join(words[:4]) if words else "gaming"
        top = max(scores.items(), key=lambda x:x[1], default=("highlight",5)) if scores else ("highlight",5)
        import random; random.seed(hash(transcript)%2**31)
        template = random.choice(self.TEMPLATES)
        return template.format(action=action.strip(".,!?"))

class ClipDescriptionGenerator:
    def generate(self, transcript, scores, clip_meta):
        lines = [f"Stream highlight clip ({clip_meta.duration:.0f}s)"]
        if transcript: lines.append(f'"{transcript[:100]}..."' if len(transcript)>100 else f'"{transcript}"')
        if scores:
            top3 = sorted(scores.items(), key=lambda x:x[1], reverse=True)[:3]
            lines.append("Scores: " + ", ".join(f"{k}:{v:.1f}" for k,v in top3))
        return "\n".join(lines)

class HashtagGenerator:
    BASE = ["#gaming","#streamer","#highlight","#clip","#viral"]
    SCORE_MAP = {"hype":["#hype","#exciting"],"humor":["#funny","#lol"],
        "skill":["#skillful","#pro"],"surprise":["#unexpected","#wow"],
        "virality":["#trending","#mustwatch"]}
    def generate(self, scores):
        tags = list(self.BASE)
        if scores:
            for dim,val in scores.items():
                if val >= 7.0 and dim in self.SCORE_MAP: tags.extend(self.SCORE_MAP[dim])
        return list(dict.fromkeys(tags))[:15]

class ClipOutputGenerator:
    def __init__(self, output_dir="output/clips"):
        self.output_dir = output_dir
        self.title_gen = ClipTitleGenerator()
        self.desc_gen = ClipDescriptionGenerator()
        self.hash_gen = HashtagGenerator()
    def render_vertical(self, vod_path, start, end, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cmd = ["ffmpeg","-y","-i",vod_path,"-ss",str(start),"-t",str(end-start),
            "-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
            "-c:v","libx264","-preset","slow","-crf","16","-profile:v","high",
            "-c:a","aac","-b:a","192k","-movflags","+faststart",output_path]
        try:
            subprocess.run(cmd, capture_output=True, timeout=300, check=True)
            logger.info(f"Rendered vertical clip: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Render failed: {e}"); return False
    def generate_thumbnail(self, vod_path, timestamp, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cmd = ["ffmpeg","-y","-i",vod_path,"-ss",str(timestamp),"-vframes","1",
            "-vf","scale=1080:1920",output_path]
        try: subprocess.run(cmd, capture_output=True, timeout=30, check=True); return True
        except: return False
    def create_clip_output(self, merged_clip, vod_path, segments, scores_list, vod_id="") -> ClipMetadata:
        cid = str(uuid.uuid4())[:8]
        transcript = " ".join(s.transcript_text for s in segments
            if merged_clip.start <= s.start <= merged_clip.end and s.transcript_text)
        score_dict = {}
        for sc in scores_list:
            if merged_clip.start <= sc.start <= merged_clip.end:
                for d in ["highlight_score","hype","surprise","humor","skill","narrative","virality"]:
                    score_dict[d] = max(score_dict.get(d,0), getattr(sc,d,0))
        meta = ClipMetadata(clip_id=cid, start=merged_clip.start, end=merged_clip.end,
            duration=merged_clip.duration, forced=merged_clip.forced,
            created_at=datetime.now().isoformat(), scores=score_dict)
        meta.title = self.title_gen.generate(transcript, score_dict, merged_clip.forced)
        meta.description = self.desc_gen.generate(transcript, score_dict, meta)
        meta.hashtags = self.hash_gen.generate(score_dict)
        meta.captions = transcript
        clip_dir = os.path.join(self.output_dir, vod_id or "default")
        os.makedirs(clip_dir, exist_ok=True)
        meta.output_path = os.path.join(clip_dir, f"clip_{cid}.mp4")
        meta.thumbnail_path = os.path.join(clip_dir, f"thumb_{cid}.jpg")
        meta.download_url = f"/api/clips/{cid}/download"
        meta.share_urls = {"twitter":f"https://twitter.com/intent/tweet?text={meta.title}",
            "reddit":f"https://reddit.com/submit?title={meta.title}",
            "tiktok":"https://www.tiktok.com/upload"}
        self.render_vertical(vod_path, meta.start, meta.end, meta.output_path)
        self.generate_thumbnail(vod_path, meta.start+meta.duration/2, meta.thumbnail_path)
        json_path = os.path.join(clip_dir, f"clip_{cid}.json")
        with open(json_path,'w') as f: json.dump(meta.to_dict(), f, indent=2)
        logger.info(f"Created clip output: {meta.title} [{meta.duration:.0f}s]")
        return meta
    def batch_create(self, merged_clips, vod_path, segments, scores, vod_id="") -> List[ClipMetadata]:
        results = [self.create_clip_output(mc, vod_path, segments, scores, vod_id) for mc in merged_clips]
        logger.info(f"Generated {len(results)} clip outputs")
        return results