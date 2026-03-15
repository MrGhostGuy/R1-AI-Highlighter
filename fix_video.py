import re

# Fix 1: Update output/dashboard.html - replace broken <video> with Twitch iframe embeds
html = open('output/dashboard.html', 'r', encoding='utf-8').read()

# The old clip-preview code uses <video> with broken /preview source
# We need to replace it with a Twitch iframe embed
old_video = """clip-preview" style="margin-bottom:10px"><video controls preload="metadata" playsinline style="width:100%;max-height:300px;border-radius:8px;background:#000"><source src="' + (c.url || "/api/v1/clips/" + c.clip_id + "/preview") + '" type="video/mp4"></video>"""

new_video = """clip-preview" style="margin-bottom:10px"><iframe src="https://player.twitch.tv/?video=' + c.vod_id + '&time=' + (function(s){var h=Math.floor(s/3600);var m=Math.floor((s%3600)/60);var sec=Math.floor(s%60);return h+"h"+m+"m"+sec+"s"})(c.start) + '&parent=' + window.location.hostname + '&autoplay=false" style="width:100%;height:300px;border-radius:8px;border:none;background:#000" allowfullscreen></iframe>"""

if old_video in html:
    html = html.replace(old_video, new_video)
    print("Fixed: replaced <video> with Twitch iframe embed in dashboard.html")
else:
    print("Old video pattern not found exactly, trying regex...")
    # Try regex approach
    pattern = r'clip-preview"[^>]*>.*?<video[^>]*>.*?</video>'
    replacement = new_video
    html_new = re.sub(pattern, replacement, html, flags=re.DOTALL)
    if html_new != html:
        html = html_new
        print("Fixed via regex: replaced <video> with Twitch iframe embed")
    else:
        print("WARNING: Could not find video pattern to replace")

with open('output/dashboard.html', 'w', encoding='utf-8') as f:
    f.write(html)

print(f"Dashboard saved: {len(html)} bytes")

# Fix 2: Update api.py preview endpoint to return proper redirect or Twitch embed
api = open('modules/api.py', 'r', encoding='utf-8').read()

# Find the old preview endpoint and replace it with a Twitch VOD redirect
# The current preview endpoint returns HTML with a broken <video> pointing to /stream
old_preview_start = "    @app.get(\"/api/v1/clips/{clip_id}/preview\")"
if old_preview_start in api:
    # Find the full preview function
    idx = api.index(old_preview_start)
    # Find the next @app decorator or end of function
    next_decorator = api.find("    @app.", idx + len(old_preview_start))
    if next_decorator == -1:
        next_decorator = len(api)
    
    old_preview = api[idx:next_decorator]
    
    new_preview = '''    @app.get("/api/v1/clips/{clip_id}/preview")
    async def clip_preview(clip_id: str):
        clip = None
        for jid, clist in clips_store.items():
            for c in clist:
                if c.get("clip_id") == clip_id:
                    clip = c
                    break
        if not clip:
            return JSONResponse({"error": "Clip not found"}, status_code=404)
        
        vod_id = clip.get("vod_id", "")
        start = clip.get("start", 0)
        h = int(start // 3600)
        m = int((start % 3600) // 60)
        s = int(start % 60)
        time_str = f"{h}h{m}m{s}s"
        
        # Return an HTML page with Twitch embedded player at the clip timestamp
        html = f"""<!DOCTYPE html>
<html><head><title>Clip Preview - {clip.get('title','')}</title>
<style>body{{margin:0;background:#0e0e10;display:flex;flex-direction:column;align-items:center;font-family:sans-serif;color:#efeff1}}
.info{{max-width:800px;padding:20px}}h1{{color:#bf94ff}}
.meta{{color:#adadb8;margin:5px 0}}</style></head>
<body>
<div style="width:100%;max-width:854px;margin-top:20px">
<iframe src="https://player.twitch.tv/?video={vod_id}&time={time_str}&parent=localhost&autoplay=true"
    height="480" width="100%" allowfullscreen style="border:none;border-radius:12px"></iframe>
</div>
<div class="info">
<h1>{clip.get('title','Untitled')}</h1>
<p class="meta">{clip.get('summary','')}</p>
<p class="meta">Duration: {round(clip.get('duration',0),1)}s | {round(start,1)}s - {round(clip.get('end',0),1)}s | Score: <strong>{round(clip.get('score',0),3)}</strong></p>
</div></body></html>"""
        return HTMLResponse(html)

'''
    api = api[:idx] + new_preview + api[next_decorator:]
    print("Fixed: preview endpoint now uses Twitch iframe embed")
else:
    print("WARNING: Could not find preview endpoint in api.py")

with open('modules/api.py', 'w', encoding='utf-8') as f:
    f.write(api)

print("api.py saved")

# Verify syntax
import py_compile
try:
    py_compile.compile('modules/api.py', doraise=True)
    print("api.py syntax: OK")
except py_compile.PyCompileError as e:
    print(f"api.py syntax ERROR: {e}")

print("\nAll fixes applied! Restart server to take effect.")
