# Created by Jeff Hollaway

import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

FUTURISTIC_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;500;700&display=swap');
:root {
    --bg-primary: #0a0a1a;
    --bg-secondary: #12122a;
    --bg-card: #1a1a3e;
    --accent: #00f0ff;
    --accent-glow: rgba(0,240,255,0.3);
    --text-primary: #e0e0ff;
    --text-secondary: #8888aa;
    --success: #00ff88;
    --warning: #ffaa00;
    --danger: #ff4466;
    --gradient: linear-gradient(135deg, #00f0ff, #7b2fff);
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    font-family: 'Rajdhani', sans-serif;
    background: var(--bg-primary);
    color: var(--text-primary);
    min-height: 100vh;
    overflow-x: hidden;
}
.glow-text { text-shadow: 0 0 10px var(--accent-glow), 0 0 20px var(--accent-glow); }
.header {
    background: var(--bg-secondary);
    border-bottom: 2px solid var(--accent);
    padding: 1rem 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 4px 30px var(--accent-glow);
}
.header h1 {
    font-family: 'Orbitron', sans-serif;
    font-size: 1.8rem;
    background: var(--gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.status-badge {
    padding: 0.3rem 1rem;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.status-live { background: var(--success); color: #000; animation: pulse 2s infinite; }
.status-processing { background: var(--warning); color: #000; }
.status-idle { background: var(--text-secondary); color: #000; }
@keyframes pulse { 0%,100% { opacity:1; } 50% { opacity:0.7; } }
.container { max-width: 1400px; margin: 0 auto; padding: 2rem; }
.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1.5rem;
    margin-bottom: 2rem;
}
.stat-card {
    background: var(--bg-card);
    border: 1px solid rgba(0,240,255,0.15);
    border-radius: 12px;
    padding: 1.5rem;
    position: relative;
    overflow: hidden;
    transition: all 0.3s ease;
}
.stat-card:hover {
    border-color: var(--accent);
    box-shadow: 0 0 25px var(--accent-glow);
    transform: translateY(-2px);
}
.stat-card h3 { font-family:'Orbitron',sans-serif; font-size:0.8rem; color:var(--text-secondary); margin-bottom:0.5rem; text-transform:uppercase; letter-spacing:2px; }
.stat-card .value { font-family:'Orbitron',sans-serif; font-size:2.5rem; font-weight:900; color:var(--accent); }
.stat-card .sub { font-size:0.85rem; color:var(--text-secondary); margin-top:0.3rem; }
.clips-section { margin-top: 2rem; }
.clips-section h2 { font-family:'Orbitron',sans-serif; font-size:1.4rem; margin-bottom:1rem; border-left:3px solid var(--accent); padding-left:1rem; }
.clip-video-wrapper {
    margin-bottom: 12px;
    border-radius: 8px;
    overflow: hidden;
    background: #000;
}
.clip-video-wrapper video {
    width: 100%;
    max-height: 280px;
    display: block;
    background: #000;
    border-radius: 8px;
}
.score-bars {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
    margin-top: 10px;
}
.score-bar-item { text-align: center; }
.score-bar-label { font-size: 0.7em; color: #adadb8; margin-bottom: 3px; }
.score-bar-track { height: 6px; background: #2f2f35; border-radius: 3px; overflow: hidden; }
.score-bar-fill { height: 100%; border-radius: 3px; background: #bf94ff; }
.clip-card {
    background: var(--bg-card);
    border: 1px solid rgba(0,240,255,0.1);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 1rem;
    align-items: center;
    transition: all 0.3s ease;
}
.clip-card:hover { border-color:var(--accent); box-shadow:0 0 15px var(--accent-glow); }
.clip-title { font-family:'Orbitron',sans-serif; font-size:1.1rem; margin-bottom:0.3rem; }
.clip-meta { color:var(--text-secondary); font-size:0.85rem; }
.clip-score {
    font-family:'Orbitron',sans-serif;
    font-size:1.5rem;
    font-weight:900;
    color: var(--accent);
    text-align: center;
}
.btn {
    font-family:'Rajdhani',sans-serif;
    font-weight:700;
    padding:0.6rem 1.5rem;
    border:2px solid var(--accent);
    background:transparent;
    color:var(--accent);
    border-radius:8px;
    cursor:pointer;
    text-transform:uppercase;
    letter-spacing:1px;
    transition:all 0.3s ease;
    text-decoration:none;
    display:inline-block;
}
.btn:hover { background:var(--accent); color:var(--bg-primary); box-shadow:0 0 20px var(--accent-glow); }
.btn-download { border-color:var(--success); color:var(--success); }
.btn-download:hover { background:var(--success); }
.btn-share { border-color:#7b2fff; color:#7b2fff; }
.btn-share:hover { background:#7b2fff; color:#fff; }
.qr-section { text-align:center; padding:2rem; }
.qr-section img { border:2px solid var(--accent); border-radius:12px; padding:10px; background:var(--bg-card); }
.mobile-note { font-size:0.9rem; color:var(--text-secondary); margin-top:1rem; }
@media (max-width: 768px) {
    .header h1 { font-size:1.2rem; }
    .stats-grid { grid-template-columns:1fr 1fr; }
    .stat-card .value { font-size:1.8rem; }
    .clip-card { grid-template-columns:1fr; }
    .container { padding:1rem; }
}
@media (max-width: 480px) {
    .stats-grid { grid-template-columns:1fr; }
    .header { flex-direction:column; gap:0.5rem; }
}
"""

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Highlighter Dashboard</title>
    <style>{css}</style>
</head>
<body>
    <div class="header">
        <h1 class="glow-text">AI HIGHLIGHTER</h1>
        <span class="status-badge status-{status}" id="statusBadge">{status_text}</span>
    </div>
    <div class="container">
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Clips</h3>
                <div class="value" id="totalClips">{total_clips}</div>
                <div class="sub">Generated highlights</div>
            </div>
            <div class="stat-card">
                <h3>Avg Score</h3>
                <div class="value" id="avgScore">{avg_score}</div>
                <div class="sub">Quality metric</div>
            </div>
            <div class="stat-card">
                <h3>VODs Processed</h3>
                <div class="value" id="vodsProcessed">{vods_processed}</div>
                <div class="sub">Analyzed streams</div>
            </div>
            <div class="stat-card">
                <h3>Voice Triggers</h3>
                <div class="value" id="voiceTriggers">{voice_triggers}</div>
                <div class="sub">Clip-that commands</div>
            </div>
        </div>
        <div class="clips-section">
            <h2>Recent Highlights</h2>
            {clips_html}
        </div>
        <div class="qr-section">
            <h2 style="margin-bottom:1rem; font-family:Orbitron,sans-serif;">Mobile Access</h2>
            <p class="mobile-note">Scan to view clips on your phone</p>
            <img src="data:image/png;base64,{qr_code}" alt="QR Code" style="margin-top:1rem;" />
            <p class="mobile-note" style="margin-top:0.5rem;">Dashboard URL: {dashboard_url}</p>
        </div>
    </div>
    <script>
        setInterval(async () => {{
            try {{
                const r = await fetch('/api/v1/health');
                const d = await r.json();
                document.getElementById('statusBadge').textContent = d.status;
            }} catch(e) {{ console.log('Health check failed'); }}
        }}, {refresh_interval}000);
    </script>
</body>
</html>"""

class DashboardGenerator:
    def __init__(self, config=None):
        self.config = config
        self.css = FUTURISTIC_CSS

    def generate_clip_html(clip):
        c = clip
        cid = c.get("clip_id", "unknown")
        scores = c.get("scores", {})
        audio_pct = int(scores.get("audio", 0) * 100)
        chat_pct = int(scores.get("chat", 0) * 100)
        visual_pct = int(scores.get("visual", 0) * 100)
        semantic_pct = int(scores.get("semantic", 0) * 100)
        quality = c.get("quality", "low")
        qcolor = "#00c853" if quality == "high" else "#ffd600" if quality == "medium" else "#ff5252"
        qtxt = "#000" if quality != "low" else "#fff"
        preview_url = c.get("url", "/api/v1/clips/" + cid + "/preview")
        stream_url = "/api/v1/clips/" + cid + "/stream"
        html = '<div class="clip-card">'
        html += '<div class="clip-video-wrapper">'
        html += '<video controls preload="metadata" playsinline>'
        html += '<source src="' + stream_url + '" type="video/mp4">'
        html += 'Video preview for clip</video></div>'
        html += '<h3>' + c.get("title", "Untitled") + '</h3>'
        html += '<p style="color:#adadb8;font-size:0.9em;margin:4px 0;">' + c.get("summary", "") + '</p>'
        html += '<p style="color:#adadb8;font-size:0.85em;">'
        html += '<strong>Time:</strong> ' + str(round(c.get("start",0),1)) + 's - '
        html += str(round(c.get("end",0),1)) + 's (' + str(round(c.get("duration",0),1)) + 's) | '
        html += '<strong>Source:</strong> ' + c.get("source","ai") + ' | '
        html += '<span style="padding:2px 8px;border-radius:3px;font-weight:bold;'
        html += 'background:' + qcolor + ';color:' + qtxt + ';">' + quality.upper() + '</span></p>'
        html += '<div class="score-bars">'
        html += '<div class="score-bar-item"><div class="score-bar-label">Audio</div>'
        html += '<div class="score-bar-track"><div class="score-bar-fill" style="width:' + str(audio_pct) + '%"></div></div></div>'
        html += '<div class="score-bar-item"><div class="score-bar-label">Chat</div>'
        html += '<div class="score-bar-track"><div class="score-bar-fill" style="width:' + str(chat_pct) + '%"></div></div></div>'
        html += '<div class="score-bar-item"><div class="score-bar-label">Visual</div>'
        html += '<div class="score-bar-track"><div class="score-bar-fill" style="width:' + str(visual_pct) + '%"></div></div></div>'
        html += '<div class="score-bar-item"><div class="score-bar-label">Semantic</div>'
        html += '<div class="score-bar-track"><div class="score-bar-fill" style="width:' + str(semantic_pct) + '%"></div></div></div>'
        html += '</div>'
        html += '<div style="margin-top:10px;display:flex;gap:8px;align-items:center;">'
        html += '<span style="font-size:1.1em;font-weight:bold;color:#bf94ff;">Score: ' + str(round(c.get("score",0),3)) + '</span>'
        html += '<a href="' + preview_url + '" target="_blank" style="margin-left:auto;color:#bf94ff;text-decoration:none;padding:6px 14px;border:1px solid #bf94ff;border-radius:6px;font-size:0.85em;">Full Preview</a>'
        html += '</div></div>'
        return html

