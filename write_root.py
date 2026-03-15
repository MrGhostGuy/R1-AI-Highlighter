import os
p = os.path.join(r"C:\Users\kency\AI_Highlighter","modules","api.py")
with open(p, "r") as f:
    api = f.read()

# Replace the root endpoint to dynamically build dashboard with clips and video previews
old_root = '''    @app.get("/", response_class=HTMLResponse)
    async def root():
        dash = Path("output/dashboard.html")
        if dash.exists(): return HTMLResponse(dash.read_text(encoding="utf-8"))
        return HTMLResponse("<h1>AI Highlighter</h1><p>Dashboard not found</p>")'''

new_root = '''    @app.get("/", response_class=HTMLResponse)
    async def root():
        clips_html = ""
        total = 0
        for jid, cl in clips_store.items():
            for c in cl:
                total += 1
                cid = c.get("clip_id", "unknown")
                sc = c.get("scores", {})
                qual = c.get("quality", "low")
                qcolor = "#00c853" if qual == "high" else "#ffd600" if qual == "medium" else "#ff5252"
                qtxt = "#000" if qual != "low" else "#fff"
                apct = int(sc.get("audio", 0) * 100)
                cpct = int(sc.get("chat", 0) * 100)
                vpct = int(sc.get("visual", 0) * 100)
                spct = int(sc.get("semantic", 0) * 100)
                stream_url = "/api/v1/clips/" + cid + "/stream"
                preview_url = "/api/v1/clips/" + cid + "/preview"
                clips_html += '<div style="background:#1f1f23;border-radius:12px;padding:16px;margin-bottom:16px;">'
                clips_html += '<div style="margin-bottom:12px;border-radius:8px;overflow:hidden;background:#000;">'
                clips_html += '<video controls preload="metadata" playsinline style="width:100%;max-height:280px;display:block;background:#000;">'
                clips_html += '<source src="' + stream_url + '" type="video/mp4">'
                clips_html += 'Video preview</video></div>'
                clips_html += '<h3 style="color:#efeff1;margin:0 0 6px 0;">' + c.get("title", "Untitled") + '</h3>'
                clips_html += '<p style="color:#adadb8;font-size:0.9em;margin:4px 0;">' + c.get("summary", "") + '</p>'
                clips_html += '<p style="color:#adadb8;font-size:0.85em;">'
                clips_html += '<b>Time:</b> ' + str(round(c.get("start",0),1)) + 's - '
                clips_html += str(round(c.get("end",0),1)) + 's (' + str(round(c.get("duration",0),1)) + 's) | '
                clips_html += '<b>Source:</b> ' + c.get("source","ai") + ' | '
                clips_html += '<span style="padding:2px 8px;border-radius:3px;font-weight:bold;'
                clips_html += 'background:' + qcolor + ';color:' + qtxt + ';">' + qual.upper() + '</span></p>'
                clips_html += '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:10px;">'
                for label, pct in [("Audio", apct), ("Chat", cpct), ("Visual", vpct), ("Semantic", spct)]:
                    clips_html += '<div style="text-align:center;"><div style="font-size:0.7em;color:#adadb8;">' + label + '</div>'
                    clips_html += '<div style="height:6px;background:#2f2f35;border-radius:3px;overflow:hidden;">'
                    clips_html += '<div style="height:100%;width:' + str(pct) + '%;background:#bf94ff;border-radius:3px;"></div></div></div>'
                clips_html += '</div>'
                clips_html += '<div style="margin-top:10px;display:flex;gap:8px;align-items:center;">'
                clips_html += '<span style="font-size:1.1em;font-weight:bold;color:#bf94ff;">Score: ' + str(round(c.get("score",0),3)) + '</span>'
                clips_html += '<a href="' + preview_url + '" target="_blank" style="margin-left:auto;color:#bf94ff;text-decoration:none;padding:6px 14px;border:1px solid #bf94ff;border-radius:6px;font-size:0.85em;">Full Preview</a>'
                clips_html += '</div></div>'
        if not clips_html:
            clips_html = '<p style="color:#adadb8;text-align:center;padding:40px;">No clips generated yet. Use the API to analyze a VOD first.</p>'
        active = sum(1 for j in jobs.values() if j["status"] == "processing")
        html = '<html><head><title>AI Highlighter Dashboard</title>'
        html += '<style>body{font-family:-apple-system,BlinkMacSystemFont,sans-serif;background:#0e0e10;color:#efeff1;margin:0;padding:20px;}'
        html += '.container{max-width:900px;margin:0 auto;}'
        html += '.header{text-align:center;padding:20px 0;border-bottom:1px solid #2f2f35;margin-bottom:24px;}'
        html += '.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:24px;}'
        html += '.stat{background:#1f1f23;border-radius:8px;padding:16px;text-align:center;}'
        html += '.stat-val{font-size:2em;font-weight:bold;color:#bf94ff;}'
        html += '.stat-label{font-size:0.85em;color:#adadb8;}'
        html += 'h2{color:#bf94ff;}</style></head>'
        html += '<body><div class="container">'
        html += '<div class="header"><h1 style="color:#bf94ff;margin:0;">AI Highlighter v2.5</h1>'
        html += '<p style="color:#adadb8;">Enhanced clip analysis with video previews</p></div>'
        html += '<div class="stats">'
        html += '<div class="stat"><div class="stat-val">' + str(total) + '</div><div class="stat-label">Total Clips</div></div>'
        html += '<div class="stat"><div class="stat-val">' + str(len(jobs)) + '</div><div class="stat-label">Jobs</div></div>'
        html += '<div class="stat"><div class="stat-val">' + str(active) + '</div><div class="stat-label">Active</div></div>'
        html += '</div><h2>Generated Clips</h2>' + clips_html
        html += '</div></body></html>'
        return HTMLResponse(html)'''

api = api.replace(old_root, new_root)

with open(p, "w") as f:
    f.write(api)
print("api.py root endpoint updated with dynamic dashboard")
