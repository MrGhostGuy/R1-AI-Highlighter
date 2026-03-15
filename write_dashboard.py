import os
p = os.path.join(r"C:\Users\kency\AI_Highlighter","modules","dashboard.py")
with open(p, "r") as f:
    dash = f.read()

# 1. Add CSS for video preview in clip cards
old_css = ".clip-card {"
new_css = """.clip-video-wrapper {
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
.clip-card {"""
dash = dash.replace(old_css, new_css, 1)

# 2. Replace generate_clip_html function
if "def generate_clip_html" in dash:
    idx = dash.index("def generate_clip_html")
    rest = dash[idx:]
    lines = rest.split('\n')
    func_lines = [lines[0]]
    for line in lines[1:]:
        if line.strip() and not line.startswith(' ') and not line.startswith('\t') and not line.startswith('#'):
            break
        func_lines.append(line)
    old_func = '\n'.join(func_lines)
    
    new_func = '''def generate_clip_html(clip):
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

'''
    dash = dash[:idx] + new_func + dash[idx + len(old_func):]

with open(p, "w") as f:
    f.write(dash)
print("dashboard.py updated")
