import re

# Read the current api.py
with open('modules/api.py', 'r') as f:
    content = f.read()

# Find the line with "Generated Clips" and insert search section before it
search_section = """
        # Search section
        html += '<div style="margin:24px 0;">'
        html += '<h2 style="color:#bf94ff;">Search Twitch VODs</h2>'
        html += '<div style="display:flex;gap:12px;margin:12px 0;">'
        html += '<input id="username" type="text" placeholder="Enter Twitch username..." style="flex:1;padding:12px;border-radius:8px;border:1px solid #444;background:#1f1f23;color:#efeff1;font-size:1em;">'
        html += '<button onclick="searchVods()" style="padding:12px 24px;background:#bf94ff;color:#000;border:none;border-radius:8px;font-weight:bold;cursor:pointer;font-size:1em;">Search</button>'
        html += '</div>'
        html += '<div id="search-results"></div>'
        html += '</div>'
        # Search JavaScript
        html += '<script>'
        html += 'async function searchVods(){'
        html += 'var u=document.getElementById("username").value;'
        html += 'if(!u){alert("Enter a username");return;}'
        html += 'document.getElementById("search-results").innerHTML="<p style=\\'color:#adadb8\\'>Searching...</p>";'
        html += 'try{'
        html += 'var r=await fetch("/api/v1/twitch/search",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({username:u})});'
        html += 'var d=await r.json();'
        html += 'var h="<p style=\\'color:#adadb8\\'>Source: "+d.source+" | Found: "+d.vods.length+" VODs for "+d.username+"</p>";'
        html += 'd.vods.forEach(function(v){'
        html += 'var thumb=v.thumbnail_url?v.thumbnail_url.replace("%{width}","320").replace("%{height}","180"):"";'
        html += 'h+="<div style=\\'background:#1f1f23;border-radius:8px;padding:16px;margin:8px 0;display:flex;gap:16px;align-items:center\\'>";'
        html += 'if(thumb)h+="<img src=\\'"+thumb+"\\' style=\\'width:160px;border-radius:4px\\'>";'
        html += 'h+="<div>";'
        html += 'h+="<div style=\\'color:#efeff1;font-weight:bold;font-size:1.1em\\'>"+v.title+"</div>";'
        html += 'h+="<div style=\\'color:#adadb8;margin-top:4px\\'>VOD ID: "+v.id+" | Duration: "+v.duration+" | Views: "+v.view_count+"</div>";'
        html += 'h+="<div style=\\'color:#adadb8;margin-top:4px\\'>Created: "+v.created_at+"</div>";'
        html += 'if(v.url)h+="<a href=\\'"+v.url+"\\' target=\\'_blank\\' style=\\'color:#bf94ff;margin-top:4px;display:inline-block\\'>Watch on Twitch</a>";'
        html += 'h+="</div></div>";'
        html += '});'
        html += 'document.getElementById("search-results").innerHTML=h;'
        html += '}catch(e){document.getElementById("search-results").innerHTML="<p style=\\'color:red\\'>Error: "+e.message+"</p>";}'
        html += '}'
        html += 'document.getElementById("username").addEventListener("keydown",function(e){if(e.key=="Enter")searchVods();});'
        html += '</script>'
"""

# Insert before the "Generated Clips" line
old = "        html += '</div><h2>Generated Clips</h2>' + clips_html"
new = search_section + "\n" + old

if old in content:
    content = content.replace(old, new)
    print("Replaced using exact match")
else:
    # Try alternative pattern
    print("Exact match not found, trying line-by-line approach...")
    lines = content.split('\n')
    new_lines = []
    inserted = False
    for line in lines:
        if 'Generated Clips' in line and not inserted:
            new_lines.append(search_section)
            inserted = True
        new_lines.append(line)
    if inserted:
        content = '\n'.join(new_lines)
        print("Inserted before Generated Clips line")
    else:
        print("ERROR: Could not find insertion point")

with open('modules/api.py', 'w') as f:
    f.write(content)

print("Done - search form added")
