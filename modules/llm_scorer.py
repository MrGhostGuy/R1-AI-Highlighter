"""LLM Scoring - Score segments across multiple dimensions."""
import json, logging, os, re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
logger = logging.getLogger(__name__)

SCORE_DIMENSIONS = ["highlight_score","hype","surprise","humor","skill","narrative","virality"]

@dataclass
class SegmentScores:
    segment_index: int
    start: float
    end: float
    highlight_score: float = 0.0
    hype: float = 0.0
    surprise: float = 0.0
    humor: float = 0.0
    skill: float = 0.0
    narrative: float = 0.0
    virality: float = 0.0
    raw_llm_response: str = ""
    @property
    def composite_score(self) -> float:
        w = {"highlight_score":0.25,"hype":0.15,"surprise":0.15,"humor":0.1,"skill":0.1,"narrative":0.1,"virality":0.15}
        return sum(getattr(self,d)*w[d] for d in SCORE_DIMENSIONS)
    def to_dict(self) -> Dict[str,Any]:
        d = asdict(self); d["composite_score"] = self.composite_score; return d

class LLMScorer:
    def __init__(self, api_key: str = "", model: str = "gpt-4", base_url: str = ""):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY","")
        self.model = model; self.base_url = base_url
    def _build_prompt(self, summary_json: str) -> str:
        return f"""Analyze this stream segment and score it 0-10 on each dimension.
Segment data: {summary_json}
Return ONLY valid JSON: {{"highlight_score":N,"hype":N,"surprise":N,"humor":N,"skill":N,"narrative":N,"virality":N}}
- highlight_score: overall highlight-worthy (0=boring,10=incredible)
- hype: audience excitement level
- surprise: unexpected moments
- humor: funny moments
- skill: impressive gameplay/performance
- narrative: story/plot significance
- virality: social media share potential"""
    def _parse_scores(self, response: str) -> Dict[str,float]:
        try:
            m = re.search(r'\{[^{}]+\}', response)
            if m: return {k:float(v) for k,v in json.loads(m.group()).items() if k in SCORE_DIMENSIONS}
        except: pass
        return {}
    def _call_llm(self, prompt: str) -> str:
        if self.api_key:
            try:
                import openai
                client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url or None)
                resp = client.chat.completions.create(model=self.model,
                    messages=[{"role":"system","content":"You are a stream highlight analyst."},
                              {"role":"user","content":prompt}], temperature=0.3, max_tokens=200)
                return resp.choices[0].message.content
            except Exception as e:
                logger.error(f"LLM call failed: {e}")
        return self._simulate_response(prompt)
    def _simulate_response(self, prompt: str) -> str:
        import hashlib
        h = int(hashlib.md5(prompt.encode()).hexdigest()[:8],16)
        scores = {}
        for i,d in enumerate(SCORE_DIMENSIONS):
            base = ((h >> (i*4)) % 10) + 1; scores[d] = min(10.0, base + (h%3)*0.5)
        return json.dumps(scores)
    def score_segment(self, summary) -> SegmentScores:
        sj = summary.to_json() if hasattr(summary,'to_json') else json.dumps(summary)
        prompt = self._build_prompt(sj)
        response = self._call_llm(prompt)
        parsed = self._parse_scores(response)
        return SegmentScores(
            segment_index=summary.segment_index if hasattr(summary,'segment_index') else 0,
            start=summary.start if hasattr(summary,'start') else 0,
            end=summary.end if hasattr(summary,'end') else 0,
            raw_llm_response=response, **{k:v for k,v in parsed.items()})
    def batch_score(self, summaries) -> List[SegmentScores]:
        results = [self.score_segment(s) for s in summaries]
        logger.info(f"Scored {len(results)} segments, avg composite: {sum(r.composite_score for r in results)/max(len(results),1):.2f}")
        return results