import json, re

# Fix modules/api.py
with open('modules/api.py', 'r') as f:
    api = f.read()

# Add hardcoded credential fallbacks
api = api.replace(
    'self.client_id = os.environ.get("TWITCH_CLIENT_ID", "")',
    'self.client_id = os.environ.get("TWITCH_CLIENT_ID", "") or "n3jqhzq5ye261vht5g8ptwdky0v784"'
)
api = api.replace(
    'self.client_secret = os.environ.get("TWITCH_CLIENT_SECRET", "")',
    'self.client_secret = os.environ.get("TWITCH_CLIENT_SECRET", "") or "aipim3pe84kem0r9e989ncpyg7i4ni"'
)

# Update version
api = api.replace('version="2.2.0"', 'version="2.4.0"')
api = api.replace('"version": "2.2.0"', '"version": "2.4.0"')

with open('modules/api.py', 'w') as f:
    f.write(api)
print('Fixed modules/api.py')

# Fix update_dashboard.py
with open('update_dashboard.py', 'r') as f:
    dash = f.read()
dash = dash.replace('AI HIGHLIGHTER 2.2', 'AI HIGHLIGHTER 2.4')
with open('update_dashboard.py', 'w') as f:
    f.write(dash)
print('Fixed update_dashboard.py')

# Fix version.json
with open('version.json', 'r') as f:
    vj = json.load(f)
vj['version'] = '2.4.0'
with open('version.json', 'w') as f:
    json.dump(vj, f, indent=2)
print('Fixed version.json')

print('All fixes applied!')
