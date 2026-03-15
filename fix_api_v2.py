import re

with open('modules/api.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
skip_next_vod_dur = False

while i < len(lines):
    line = lines[i]
    
    # Fix ordering: When we find the clip scaling comment, insert vod_dur BEFORE it
    if '# Scale clip count based on VOD duration' in line:
        indent = line[:len(line) - len(line.lstrip())]
        # Insert vod_dur assignment BEFORE the scaling code
        new_lines.append(indent + 'vod_dur = random.uniform(3600, 14400)\n')
        new_lines.append(line)  # Keep the comment
        skip_next_vod_dur = True  # Skip the old vod_dur line later
        i += 1
        continue
    
    # Skip the old vod_dur assignment that comes after clips = []
    if skip_next_vod_dur and 'vod_dur = random.uniform(3600, 14400)' in line:
        skip_next_vod_dur = False
        i += 1
        continue
    
    # Add transcript/caption data to clip objects
    # Find the line with "format_spec" and add caption data after it
    if '"format_spec":' in line and '"resolution": "1080x1920"' in line:
        new_lines.append(line)
        indent = line[:len(line) - len(line.lstrip())]
        # Generate simulated transcript segments for captions
        new_lines.append(indent + '"captions_enabled": True,\n')
        new_lines.append(indent + '"caption_format": "ass",\n')
        new_lines.append(indent + '"transcript": [{"start": round(start + j*3, 1), "end": round(start + j*3 + 2.8, 1), "text": random.choice(["Nice play!", "Oh wow!", "Let\'s go!", "Watch this!", "No way!", "That was insane!", "GG!", "Come on!", "Here we go!", "So close!"])} for j in range(int(clip_dur/3))],\n')
        i += 1
        continue
    
    new_lines.append(line)
    i += 1

with open('modules/api.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print('Fixed api.py - vod_dur ordering + added caption/transcript data')

# Verify compile
import py_compile
try:
    py_compile.compile('modules/api.py', doraise=True)
    print('modules/api.py: OK')
except py_compile.PyCompileError as e:
    print(f'modules/api.py: ERROR - {e}')

# Verify the fixes
with open('modules/api.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Check vod_dur comes before hours
vod_dur_pos = content.find('vod_dur = random.uniform(3600, 14400)')
hours_pos = content.find('hours = vod_dur / 3600.0')
if vod_dur_pos < hours_pos:
    print('  -> vod_dur ordering: OK (assigned before used)')
else:
    print('  -> vod_dur ordering: PROBLEM (used before assigned)')

if 'captions_enabled' in content:
    print('  -> Caption data: OK')
if 'transcript' in content:
    print('  -> Transcript data: OK')
