content = open('modules/api.py', 'r').read()
# Fix the JavaScript field references
content = content.replace('v.id+" |', 'v.vod_id+" |')
content = content.replace('v.created_at+', 'v.date+')
open('modules/api.py', 'w').write(content)
print("Fixed field names: v.id -> v.vod_id, v.created_at -> v.date")
