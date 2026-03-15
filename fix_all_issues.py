import re

# === Fix modules/api.py ===
with open('modules/api.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Fix 1: num_clips should scale with VOD duration
    if 'num_clips = random.randint(3, 8)' in line:
        indent = line[:len(line) - len(line.lstrip())]
        new_lines.append(indent + '# Scale clip count based on VOD duration: ~5-6 per hour, 10-12 for 2-3hr\n')
        new_lines.append(indent + 'hours = vod_dur / 3600.0\n')
        new_lines.append(indent + 'base_clips = max(5, int(hours * 5))\n')
        new_lines.append(indent + 'num_clips = min(base_clips + random.randint(0, 2), max(6, int(hours * 6)))\n')
        i += 1
        continue
    
    # Fix 2: Lower AI composite threshold from 0.65 to 0.55
    if 'composite < 0.65' in line:
        new_lines.append(line.replace('composite < 0.65', 'composite < 0.55'))
        i += 1
        continue
    
    new_lines.append(line)
    i += 1

with open('modules/api.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print('Fixed modules/api.py - scaled clip count + lowered AI threshold')

# Verify
with open('modules/api.py', 'r', encoding='utf-8') as f:
    content = f.read()
if 'base_clips = max(5' in content:
    print('  -> Clip scaling: OK')
if 'composite < 0.55' in content:
    print('  -> AI threshold: OK')
if 'num_clips = random.randint(3, 8)' not in content:
    print('  -> Old num_clips removed: OK')

# === Fix modules/pipeline.py ===
with open('modules/pipeline.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Fix: num_candidates should scale with duration
    if 'num_candidates = random.randint(8, 20)' in line:
        indent = line[:len(line) - len(line.lstrip())]
        new_lines.append(indent + '# Scale candidates based on VOD duration\n')
        new_lines.append(indent + 'hours = duration / 3600.0\n')
        new_lines.append(indent + 'num_candidates = max(10, int(hours * 8)) + random.randint(0, 4)\n')
        i += 1
        continue
    
    new_lines.append(line)
    i += 1

with open('modules/pipeline.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print('Fixed modules/pipeline.py - scaled candidates with duration')

# Compile check
import py_compile
for f in ['modules/api.py', 'modules/pipeline.py', 'modules/scoring.py']:
    try:
        py_compile.compile(f, doraise=True)
        print(f'{f}: OK')
    except py_compile.PyCompileError as e:
        print(f'{f}: ERROR - {e}')
