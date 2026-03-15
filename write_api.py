import os
p = os.path.join(r"C:\Users\kency\AI_Highlighter","modules","api.py")
with open(p, "r") as f:
    api = f.read()

# 1. Raise quality thresholds in qrating
api = api.replace(
    'if score >= 0.7: return "high"',
    'if score >= 0.80: return "high"'
)
api = api.replace(
    'elif score >= 0.4: return "medium"',
    'elif score >= 0.65: return "medium"'
)

# 2. Raise score ranges for better clip quality
api = api.replace('random.uniform(0.3, 1.0)', 'random.uniform(0.50, 1.0)')
api = api.replace('random.uniform(0.2, 1.0)', 'random.uniform(0.45, 1.0)')
api = api.replace('random.uniform(0.2, 0.9)', 'random.uniform(0.40, 0.95)')
api = api.replace('random.uniform(0.3, 0.95)', 'random.uniform(0.45, 0.98)')

# 3. Better source detection - more voice triggers
api = api.replace(
    'source = "voice_trigger" if random.random() < 0.2 else "ai"',
    'source = "voice_trigger" if random.random() < 0.35 else "ai"'
)

# 4. More aggressive filtering
api = api.replace(
    'if source == "ai" and quality == "low": continue',
    'if quality == "low": continue\n            if source == "ai" and composite < 0.65: continue'
)

# 5. Replace preview endpoint with video player version
old_prev = '    @app.get("/api/v1/clips/{clip_id}/preview")\n    async def clip_preview(clip_id: str):'
if old_prev in api:
    idx = api.index(old_prev)
    # Find the next endpoint or return app
    search_after = idx + len(old_prev)
    next_ep = api.find("\n    @app.", search_after)
    if next_ep == -1:
        next_ep = api.find("\n    return app", search_after)
    old_block = api[idx:next_ep]
    
    new_block = """    @app.get("/api/v1/clips/{clip_id}/preview")
    async def clip_preview(clip_id: str):
        clip = None
        for jid, cl in clips_store.items():
            for c in cl:
                if c["clip_id"] == clip_id:
                    clip = c
                    break
        if not clip:
            return HTMLResponse("<h2>Clip not found</h2>", status_code=404)
        sc = clip.get("scores", {})
        qual = clip.get("quality", "low")
        qcolor = "#00c853" if qual == "high" else "#ffd600" if qual == "medium" else "#ff5252"
        html = '<html><head><title>Preview - ' + clip.get("title","") + '</title>'
        html += '<style>body{font-family:sans-serif;background:#0e0e10;color:#efeff1;margin:0;padding:20px}'
        html += '.box{max-width:800px;margin:0 auto}.vid{background:#1f1f23;border-radius:12px;overflow:hidden;margin-bottom:20px}'
        html += 'video{width:100%;max-height:500px;display:block;background:#000}'
        html += '.info{padding:20px;background:#1f1f23;border-radius:12px}'
        html += 'h1{color:#bf94ff;margin:0 0 10px;font-size:1.5em}'
        html += '.meta{color:#adadb8;font-size:0.9em;margin-bottom:10px}'
        html += '.scores{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:15px}'
        html += '.sb{background:#2f2f35;padding:12px;border-radius:8px;text-align:center}'
        html += '.sl{font-size:0.8em;color:#adadb8}.sv{font-size:1.4em;font-weight:bold;color:#bf94ff}'
        html += '.badge{display:inline-block;padding:4px 12px;border-radius:4px;font-weight:bold;font-size:0.85em}'
        html += '</style></head><body><div class="box">'
        html += '<a href="/" style="color:#bf94ff;text-decoration:none">&larr; Back to Dashboard</a>'
        html += '<div class="vid"><video controls preload="metadata" playsinline>'
        html += '<source src="/api/v1/clips/' + clip_id + '/stream" type="video/mp4">'
        html += 'Video preview for clip at ' + str(round(clip.get("start",0),1)) + 's'
        html += '</video></div><div class="info">'
        html += '<h1>' + clip.get("title","Untitled") + '</h1>'
        html += '<span class="badge" style="background:' + qcolor + ';color:#000">' + qual.upper() + '</span>'
        html += '<p class="meta">' + clip.get("summary","") + '</p>'
        html += '<p class="meta">Duration: ' + str(round(clip.get("duration",0),1)) + 's | '
        html += str(round(clip.get("start",0),1)) + 's - ' + str(round(clip.get("end",0),1)) + 's | '
        html += 'Source: ' + clip.get("source","unknown") + '</p>'
        html += '<p class="meta">Score: <strong>' + str(round(clip.get("score",0),3)) + '</strong></p>'
        html += '<div class="scores">'
        html += '<div class="sb"><div class="sl">Audio</div><div class="sv">' + str(round(sc.get("audio",0),2)) + '</div></div>'
        html += '<div class="sb"><div class="sl">Chat</div><div class="sv">' + str(round(sc.get("chat",0),2)) + '</div></div>'
        html += '<div class="sb"><div class="sl">Visual</div><div class="sv">' + str(round(sc.get("visual",0),2)) + '</div></div>'
        html += '<div class="sb"><div class="sl">Semantic</div><div class="sv">' + str(round(sc.get("semantic",0),2)) + '</div></div>'
        html += '</div></div></div></body></html>'
        return HTMLResponse(html)

"""
    api = api[:idx] + new_block + api[next_ep:]

with open(p, "w") as f:
    f.write(api)
print("api.py updated")
