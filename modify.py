import json,os
files=['output/dashboard.html','update_dashboard.py','modules/dashboard.py']
css='.clip-video{margin:10px 0;border:1px solid #00ff4130;border-radius:4px;overflow:hidden;background:#000}.clip-video video{width:100%;display:block}.clip-placeholder{width:100%;height:180px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#0a0a0a,#1a1a2e);color:#00ff41;font-family:monospace;font-size:24px;cursor:pointer;transition:.3s}.clip-placeholder:hover{color:#00ff90}.clip-actions{display:flex;gap:8px;margin-top:10px;padding-top:10px;border-top:1px solid #00ff4120}.clip-btn{flex:1;padding:8px 12px;border:1px solid #00ff41;background:transparent;color:#00ff41;font-family:monospace;font-size:12px;cursor:pointer;border-radius:4px;transition:.3s;text-align:center;text-decoration:none;display:inline-flex;align-items:center;justify-content:center;gap:5px}.clip-btn:hover{background:#00ff4120;box-shadow:0 0 10px #00ff4140}.clip-btn.dl{border-color:#00ccff;color:#00ccff}.clip-btn.dl:hover{background:#00ccff20}.clip-btn.sh{border-color:#ff6600;color:#ff6600}.clip-btn.sh:hover{background:#ff660020}'
sharejs='function shareClip(t){var u=location.origin+"/clips/"+t.replace(/[^a-zA-Z0-9]/g,"_")+".mp4";navigator.clipboard?navigator.clipboard.writeText(u).then(()=>alert("Clip URL copied!")).catch(()=>prompt("Copy URL:",u)):prompt("Copy URL:",u)}'
vid_btns='<div class="clip-video"><div class="clip-placeholder" onclick="this.innerHTML=\\\'Loading...\\\'">&#9654; Play Clip</div></div><div class="clip-actions"><a class="clip-btn dl" href="#" onclick="alert(\\\'Download: \\\'+c.title);return false">&#11015; Download</a><button class="clip-btn sh" onclick="shareClip((c.title||\\\'clip\\\'))">&#128279; Share</button></div>'
for fp in files:
    if not os.path.exists(fp):
        print(f'SKIP {fp}')
        continue
    with open(fp,'r',encoding='utf-8') as f:
        t=f.read()
    t=t.replace('2.2','2.3')
    if '</style>' in t:
        t=t.replace('</style>',css+'\n</style>')
    if '</script>' in t:
        t=t.replace('</script>',sharejs+'\n</script>')
    if ";</div></div></div>';" in t:
        t=t.replace(";</div></div></div>';",";</div></div>"+vid_btns+"</div>';")
    elif "'></div></div></div>';" in t:
        t=t.replace("'></div></div></div>';","'>"+vid_btns+"</div></div></div>';")
    with open(fp,'w',encoding='utf-8') as f:
        f.write(t)
    print(f'Updated {fp}')
v=json.load(open('version.json'))
v['version']='2.3.0'
json.dump(v,open('version.json','w'),indent=4)
print('Version updated to 2.3.0')
