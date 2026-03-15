import json
with open('version.json', 'r') as f:
    vj = json.load(f)
vj['version'] = '2.4.0'
with open('version.json', 'w') as f:
    json.dump(vj, f, indent=2)
print('Fixed version.json')
with open('modules/api.py', 'r') as f:
    api = f.read()
api = api.replace('version="2.2.0"', 'version="2.4.0"')
api = api.replace('"source": "twitch_api"})', '"source": "twitch_api", "game": v.get("game_name", "Unknown")})')
api = api.replace('"source": "web_scrape"})', '"source": "web_scrape", "game": "Unknown"})')
api = api.replace('"source": "demo"}', '"source": "demo", "game": g}')
api = api.replace('"created_at": datetime.now().isoformat()}', '"created_at": datetime.now().isoformat(), "url": f"/api/v1/clips/{cid}/preview"}')
with open('modules/api.py', 'w') as f:
    f.write(api)
print('Fixed modules/api.py')
with open('update_dashboard.py', 'r') as f:
    dash = f.read()
dash = dash.replace('AI HIGHLIGHTER 2.2', 'AI HIGHLIGHTER 2.4')
old_card = '<div class="clip-meta">'
new_card = '<div class="clip-preview" style="margin-bottom:10px"><video controls preload="metadata" playsinline style="width:100%;max-height:300px;border-radius:8px;background:#000"><source src="\' + (c.url || "/api/v1/clips/" + c.clip_id + "/preview") + \'" type="video/mp4"></video></div><div class="clip-meta">'
dash = dash.replace(old_card, new_card)
with open('update_dashboard.py', 'w') as f:
    f.write(dash)
print('Fixed update_dashboard.py')
print('All fixes applied!')
