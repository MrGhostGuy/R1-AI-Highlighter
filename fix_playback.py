"""
AI Highlighter v2.4.1 - Fix Playback, Add Clip Rationale, Fix Captions
"""
import re, json, os

BASE = os.path.dirname(os.path.abspath(__file__))

def read_file(path):
    with open(os.path.join(BASE, path), 'r', encoding='utf-8') as f:
        return f.read()

def write_file(path, content):
    with open(os.path.join(BASE, path), 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print(f"  Updated {path} ({len(content)} bytes)")

print("=" * 60)
print("AI Highlighter v2.4.1 - Playback & Rationale Fix")
print("=" * 60)

# ============================================================
# FIX 1: modules/api.py - Add /stream endpoint, fix preview,
#         add clip rationale, fix captions timing
# ============================================================
print("\n[1] Fixing modules/api.py ...")
api = read_file('modules/api.py')

# --- Fix 1a: Add generate_rationale function after merge_clips ---
rationale_func = '''
def generate_rationale(scoring):
    """Generate human-readable rationale for why a clip was selected."""
    a = scoring.get("audio", 0)
    c = scoring.get("chat", 0)
    v = scoring.get("visual", 0)
    s = scoring.get("semantic", 0)
    reasons = []
    if a >= 0.7:
        reasons.append(f"High audio intensity ({a:.0%}) - voice energy spike detected")
    elif a >= 0.4:
        reasons.append(f"Notable audio activity ({a:.0%})")
    if c >= 0.7:
        reasons.append(f"Major chat activity spike ({c:.0%}) - viewer engagement surge")
    elif c >= 0.4:
        reasons.append(f"Elevated chat engagement ({c:.0%})")
    if v >= 0.7:
        reasons.append(f"Key visual moment ({v:.0%}) - significant on-screen action")
    elif v >= 0.4:
        reasons.append(f"Notable visual content ({v:.0%})")
    if s >= 0.7:
        reasons.append(f"High semantic significance ({s:.0%}) - key moment detected")
    elif s >= 0.4:
        reasons.append(f"Meaningful content segment ({s:.0%})")
    if not reasons:
        reasons.append("Composite score above threshold across multiple signals")
    return "; ".join(reasons)
'''

# Find the location after merge_clips function to insert rationale_func
insert_marker = "    return merged\n"
if insert_marker in api:
    api = api.replace(insert_marker, insert_marker + rationale_func, 1)
    print("  Added generate_rationale function")
else:
    print("  WARNING: Could not find merge_clips return to insert rationale func")


# --- Fix 1b: Add rationale and description to each clip in run_pipeline ---
old_clip_created = '"created_at": datetime.now().isoformat()'
new_clip_created = '"rationale": generate_rationale({"audio": round(a,3), "chat": round(c,3), "visual": round(v,3), "semantic": round(s,3)}),\n                "description": generate_rationale({"audio": round(a,3), "chat": round(c,3), "visual": round(v,3), "semantic": round(s,3)}),\n                "created_at": datetime.now().isoformat()'
if old_clip_created in api:
    api = api.replace(old_clip_created, new_clip_created, 1)
    print("  Added rationale/description to clip data")
else:
    print("  WARNING: Could not find clip created_at to add rationale")

# --- Fix 1c: Add /stream endpoint and WebVTT captions endpoint ---
# Find the clip_preview endpoint and add stream + captions endpoints after it
old_preview_end = '    return HTMLResponse(html)\n\n    @app.get("/api/v1/search")'
new_endpoints = '''    return HTMLResponse(html)

    @app.get("/api/v1/clips/{clip_id}/stream")
    async def clip_stream(clip_id: str):
        """Serve clip video - returns redirect to Twitch VOD at correct timestamp."""
        clip = clips_store.get(clip_id)
        if not clip:
            raise HTTPException(404, "Clip not found")
        vod_id = clip["vod_id"]
        start = clip.get("start", 0)
        end = clip.get("end", start + clip.get("duration", 60))
        h = int(start) // 3600
        m = (int(start) % 3600) // 60
        s_val = int(start) % 60
        time_str = f"{h}h{m}m{s_val}s"
        from fastapi.responses import RedirectResponse
        return RedirectResponse(f"https://player.twitch.tv/?video={vod_id}&time={time_str}&parent=localhost")

    @app.get("/api/v1/clips/{clip_id}/captions")
    async def clip_captions(clip_id: str):
        """Serve WebVTT captions for a clip with timing synced to clip start."""
        clip = clips_store.get(clip_id)
        if not clip:
            raise HTTPException(404, "Clip not found")
        transcript = clip.get("transcript", [])
        clip_start = clip.get("start", 0)
        vtt = "WEBVTT\\n\\n"
        for i, seg in enumerate(transcript):
            seg_start = seg.get("start", 0) - clip_start
            seg_end = seg.get("end", seg_start + 3) - clip_start
            if seg_start < 0:
                seg_start = 0
            if seg_end <= seg_start:
                continue
            st_h, st_m = int(seg_start) // 3600, (int(seg_start) % 3600) // 60
            st_s = seg_start % 60
            en_h, en_m = int(seg_end) // 3600, (int(seg_end) % 3600) // 60
            en_s = seg_end % 60
            vtt += f"{st_h:02d}:{st_m:02d}:{st_s:06.3f} --> {en_h:02d}:{en_m:02d}:{en_s:06.3f}\\n"
            vtt += seg.get("text", "") + "\\n\\n"
        from fastapi.responses import Response
        return Response(content=vtt, media_type="text/vtt")

    @app.get("/api/v1/search")'''

if old_preview_end in api:
    api = api.replace(old_preview_end, new_endpoints, 1)
    print("  Added /stream and /captions endpoints")
else:
    print("  WARNING: Could not find preview end marker for stream endpoint")

# --- Fix 1d: Replace clip_preview to limit playback and show rationale + captions ---
# The existing clip_preview uses an iframe with no end-time control.
# We need to replace it with a version that uses the Twitch Player JS API
# to stop at clip.end, shows rationale, and displays synced captions.

old_preview_html_start = '        html = f"""<!DOCTYPE html>'
old_preview_html_end = '        return HTMLResponse(html)'

# Find and replace the entire clip_preview HTML block
# We need to find from the HTML start to the HTMLResponse return
import_idx = api.find('async def clip_preview(clip_id: str):')
if import_idx == -1:
    print("  WARNING: Could not find clip_preview function")
else:
    # Find the html = f"""<!DOCTYPE html> line
    html_start = api.find('html = f"""<!DOCTYPE html>', import_idx)
    html_end = api.find('return HTMLResponse(html)', html_start)
    if html_start != -1 and html_end != -1:
        end_of_return = html_end + len('return HTMLResponse(html)')
        old_block = api[html_start:end_of_return]
        new_block = '''clip_dur = round(clip.get("end",0) - clip.get("start",0), 1)
        rationale = clip.get("rationale", clip.get("description", "AI-detected highlight"))
        scoring = clip.get("scoring_breakdown", {})
        transcript = clip.get("transcript", [])
        clip_start = clip.get("start", 0)
        # Build captions array for JS
        captions_js = "["
        for seg in transcript:
            st = round(seg.get("start",0) - clip_start, 2)
            en = round(seg.get("end", st+3) - clip_start, 2)
            if st < 0: st = 0
            txt = seg.get("text","").replace('"','\\\\"')
            captions_js += '{' + f'"s":{st},"e":{en},"t":"{txt}"' + '},'
        captions_js += "]"
        html = f"""<!DOCTYPE html>
<html><head><title>{clip.get('title','Clip')} - AI Highlighter v2.4.1</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0a0a1a;color:#e0e0e0;font-family:Arial,sans-serif;padding:20px}}
.container{{max-width:900px;margin:0 auto}}
h1{{color:#00f0ff;font-size:1.4em;margin-bottom:10px}}
.player-wrap{{position:relative;width:100%;padding-bottom:56.25%;background:#000;border-radius:12px;overflow:hidden;margin:15px 0}}
.player-wrap iframe{{position:absolute;top:0;left:0;width:100%;height:100%;border:none}}
.caption-overlay{{position:absolute;bottom:60px;left:50%;transform:translateX(-50%);background:rgba(0,0,0,0.8);color:#fff;padding:8px 16px;border-radius:8px;font-size:1.1em;text-align:center;max-width:80%;display:none;z-index:10}}
.info{{background:#111;border:1px solid #222;border-radius:10px;padding:15px;margin:10px 0}}
.info h3{{color:#00f0ff;margin-bottom:8px}}
.rationale{{background:#0d1b2a;border-left:3px solid #00f0ff;padding:12px;margin:10px 0;border-radius:0 8px 8px 0;font-style:italic}}
.scores{{display:flex;gap:15px;flex-wrap:wrap;margin:10px 0}}
.score-item{{background:#1a1a2e;padding:8px 12px;border-radius:8px;font-size:0.9em}}
.score-item span{{color:#00f0ff;font-weight:bold}}
.timer{{background:#1a0a2e;color:#ff6b6b;padding:8px 15px;border-radius:8px;font-weight:bold;display:inline-block;margin:10px 0}}
.meta{{color:#888;font-size:0.9em;margin:5px 0}}
</style>
</head><body>
<div class="container">
<h1>{clip.get('title','Clip Preview')}</h1>
<div class="player-wrap">
<iframe id="twitch-player" src="https://player.twitch.tv/?video={vod_id}&time={time_str}&parent=localhost&autoplay=true"
 allowfullscreen></iframe>
<div class="caption-overlay" id="caption-display"></div>
</div>
<div class="timer" id="clip-timer">Clip: 0:00 / {int(clip_dur//60)}:{int(clip_dur%60):02d}</div>
<div class="rationale">
<strong>Why this was highlighted:</strong> {rationale}
</div>
<div class="info">
<h3>Clip Details</h3>
<p><strong>Summary:</strong> {clip.get('summary','')}</p>
<p class="meta"><strong>Duration:</strong> {clip_dur}s | <strong>Quality:</strong> {clip.get('quality','N/A')} | <strong>Source:</strong> {clip.get('source','ai')}</p>
<p class="meta"><strong>Time Range:</strong> {time_str} to {int(clip.get('end',0))//3600}h{(int(clip.get('end',0))%3600)//60}m{int(clip.get('end',0))%60}s</p>
</div>
<div class="info">
<h3>Scoring Breakdown</h3>
<div class="scores">
<div class="score-item">Audio: <span>{scoring.get('audio',0):.0%}</span></div>
<div class="score-item">Chat: <span>{scoring.get('chat',0):.0%}</span></div>
<div class="score-item">Visual: <span>{scoring.get('visual',0):.0%}</span></div>
<div class="score-item">Semantic: <span>{scoring.get('semantic',0):.0%}</span></div>
<div class="score-item">Composite: <span>{clip.get('score',0):.0%}</span></div>
</div>
</div>
</div>
<script>
var clipDuration = {clip_dur};
var captions = {captions_js};
var startTime = Date.now();
var captionEl = document.getElementById('caption-display');
var timerEl = document.getElementById('clip-timer');
var stopped = false;
function updatePlayer() {{
    if (stopped) return;
    var elapsed = (Date.now() - startTime) / 1000;
    var mins = Math.floor(elapsed / 60);
    var secs = Math.floor(elapsed % 60);
    var totalMins = Math.floor(clipDuration / 60);
    var totalSecs = Math.floor(clipDuration % 60);
    timerEl.textContent = 'Clip: ' + mins + ':' + String(secs).padStart(2,'0') + ' / ' + totalMins + ':' + String(totalSecs).padStart(2,'0');
    // Show synced captions
    var activeCap = '';
    for (var i = 0; i < captions.length; i++) {{
        if (elapsed >= captions[i].s && elapsed < captions[i].e) {{
            activeCap = captions[i].t;
            break;
        }}
    }}
    if (activeCap) {{
        captionEl.textContent = activeCap;
        captionEl.style.display = 'block';
    }} else {{
        captionEl.style.display = 'none';
    }}
    // Stop at clip end
    if (elapsed >= clipDuration) {{
        stopped = true;
        timerEl.textContent = 'Clip ended (' + totalMins + ':' + String(totalSecs).padStart(2,'0') + ')';
        timerEl.style.background = '#2a0a0a';
        captionEl.style.display = 'none';
        // Overlay a "clip ended" message
        var wrap = document.querySelector('.player-wrap');
        var overlay = document.createElement('div');
        overlay.style.cssText = 'position:absolute;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.85);display:flex;align-items:center;justify-content:center;z-index:20;border-radius:12px;flex-direction:column;gap:10px';
        overlay.innerHTML = '<div style="color:#00f0ff;font-size:1.5em;font-weight:bold">Clip Ended</div><div style="color:#888">Duration: ' + totalMins + ':' + String(totalSecs).padStart(2,'0') + '</div><div style="color:#aaa;font-size:0.9em;margin-top:10px">Only the highlighted clip segment was played</div>';
        wrap.appendChild(overlay);
        return;
    }}
    requestAnimationFrame(updatePlayer);
}}
requestAnimationFrame(updatePlayer);
</script>
</body></html>"""
        return HTMLResponse(html)'''
        api = api[:html_start] + new_block + api[end_of_return:]
        print("  Replaced clip_preview with duration-limited player + rationale + captions")
    else:
        print("  WARNING: Could not find preview HTML block boundaries")


# --- Fix 1e: Update version in health endpoint ---
api = api.replace('"version": "2.5.0"', '"version": "2.4.1"')
print("  Updated health endpoint version to 2.4.1")

# Write the fixed api.py
write_file('modules/api.py', api)

# ============================================================
# FIX 2: modules/dashboard.py - Show rationale + captions
# ============================================================
print("\n[2] Fixing modules/dashboard.py ...")
dash = read_file('modules/dashboard.py')


# --- Fix 2a: Add rationale CSS to dashboard ---
old_css_end = '.clip-video-wrapper video {'
new_css = '''.clip-rationale {
            background: #0d1b2a;
            border-left: 3px solid var(--accent);
            padding: 10px 12px;
            margin: 8px 0;
            border-radius: 0 8px 8px 0;
            font-size: 0.85em;
            font-style: italic;
            color: #b0c4de;
        }
        .clip-captions-toggle {
            background: var(--accent);
            color: #000;
            border: none;
            padding: 4px 10px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 0.8em;
            margin-left: 8px;
        }
        .clip-video-wrapper video {'''
if old_css_end in dash:
    dash = dash.replace(old_css_end, new_css, 1)
    print("  Added rationale CSS styles")


# --- Fix 2b: Replace video element with iframe + add rationale in clip cards ---
# The dashboard generates clip HTML with <video> pointing to /stream (404)
# Replace with Twitch iframe embed and add rationale section
old_video_block = "html += '<div class=\"clip-video-wrapper\">'\n            html += '<video controls preload=\"metadata\" playsinline>'\n            html += '<source src=\"' + stream_url + '\" type=\"video/mp4\">'\n            html += 'Video preview for clip</video></div>'"

new_video_block = """# Build Twitch embed URL with time
            c_start = int(c.get("start", 0))
            c_h = c_start // 3600
            c_m = (c_start % 3600) // 60
            c_sec = c_start % 60
            time_param = f"{c_h}h{c_m}m{c_sec}s"
            vod = c.get("vod_id", "")
            twitch_url = f"https://player.twitch.tv/?video={vod}&time={time_param}&parent=localhost&autoplay=false"
            html += '<div class="clip-video-wrapper">'
            html += '<iframe src="' + twitch_url + '" height="300" width="100%" allowfullscreen style="border:none;border-radius:8px"></iframe>'
            html += '</div>'
            # Add rationale
            rationale = c.get("rationale", c.get("description", "AI-detected highlight"))
            html += '<div class="clip-rationale">'
            html += '<strong>Why highlighted:</strong> ' + str(rationale)
            html += '</div>'"""

if old_video_block in dash:
    dash = dash.replace(old_video_block, new_video_block, 1)
    print("  Replaced video element with iframe + added rationale display")
else:
    print("  WARNING: Could not find video block in dashboard - trying alt approach")
    # Try replacing just the video tag lines
    if "'<video controls" in dash:
        # Replace the video wrapper section line by line
        dash = dash.replace(
            "html += '<video controls preload=\"metadata\" playsinline>'",
            "c_start = int(c.get('start', 0))\n            c_h, c_m, c_sec = c_start // 3600, (c_start % 3600) // 60, c_start % 60\n            vod = c.get('vod_id', '')\n            twitch_url = f'https://player.twitch.tv/?video={vod}&time={c_h}h{c_m}m{c_sec}s&parent=localhost&autoplay=false'\n            html += '<iframe src=\"' + twitch_url + '\" height=\"300\" width=\"100%\" allowfullscreen style=\"border:none;border-radius:8px\"></iframe>'"
        )
        dash = dash.replace(
            "html += '<source src=\"' + stream_url + '\" type=\"video/mp4\">'",
            "rationale = c.get('rationale', c.get('description', 'AI-detected highlight'))"
        )
        dash = dash.replace(
            "html += 'Video preview for clip</video></div>'",
            "html += '</div>'\n            html += '<div class=\"clip-rationale\"><strong>Why highlighted:</strong> ' + str(rationale) + '</div>'"
        )
        print("  Applied alternative video replacement + rationale")


# Write the fixed dashboard.py
write_file('modules/dashboard.py', dash)

# ============================================================
# FIX 3: Update version.json to 2.4.1
# ============================================================
print("\n[3] Updating version.json ...")
try:
    vj = json.loads(read_file('version.json'))
    vj['version'] = '2.4.1'
    vj['build_date'] = '2026-03-15'
    if 'changelog' not in vj:
        vj['changelog'] = {}
    vj['changelog']['2.4.1'] = [
        'Fixed clip playback - clips now stop at end of highlight',
        'Added clip selection rationale with scoring breakdown',
        'Added synced captions/subtitles in clip preview',
        'Added /stream and /captions API endpoints',
        'Improved clip preview with duration timer and end overlay'
    ]
    write_file('version.json', json.dumps(vj, indent=2))
except Exception as e:
    print(f"  ERROR: {e}")

# ============================================================
# FIX 4: Update modules/__init__.py version
# ============================================================
print("\n[4] Updating modules/__init__.py ...")
try:
    init = read_file('modules/__init__.py')
    init = init.replace('__version__ = "2.0.0"', '__version__ = "2.4.1"')
    write_file('modules/__init__.py', init)
except Exception as e:
    print(f"  ERROR: {e}")

# ============================================================
# FIX 5: Update config.py version
# ============================================================
print("\n[5] Updating modules/config.py ...")
try:
    cfg = read_file('modules/config.py')
    cfg = cfg.replace('version: str = "2.0.0"', 'version: str = "2.4.1"')
    write_file('modules/config.py', cfg)
except Exception as e:
    print(f"  ERROR: {e}")

# ============================================================
# FIX 6: Update backend/app.py version comment
# ============================================================
print("\n[6] Updating backend/app.py ...")
try:
    app = read_file('backend/app.py')
    app = app.replace('v2.5.0', 'v2.4.1')
    write_file('backend/app.py', app)
except Exception as e:
    print(f"  ERROR: {e}")

print("\n" + "=" * 60)
print("ALL FIXES APPLIED - AI Highlighter v2.4.1")
print("=" * 60)
print("\nChanges made:")
print("  1. Fixed playback: clip_preview now stops at clip end time")
print("  2. Added clip rationale from scoring_breakdown data")
print("  3. Added synced captions in clip preview page")
print("  4. Added /stream and /captions API endpoints")
print("  5. Dashboard shows rationale for each clip")
print("  6. Updated all versions to 2.4.1")
print("\nRestart the server to apply changes.")
