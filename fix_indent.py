import os
p = os.path.join(r"C:\Users\kency\AI_Highlighter","modules","dashboard.py")
with open(p, "r") as f:
    lines = f.readlines()

# Find generate_clip_html and fix indentation
in_func = False
new_lines = []
for i, line in enumerate(lines):
    if "def generate_clip_html(clip):" in line:
        in_func = True
        new_lines.append(line)
        continue
    if in_func:
        stripped = line.rstrip('\n')
        # Check if we've left the function
        if stripped and not stripped.startswith(' ') and not stripped.startswith('\t'):
            in_func = False
            new_lines.append(line)
            continue
        # If it's a non-empty line with only 4-space indent, add 4 more
        if stripped.startswith('    ') and not stripped.startswith('        '):
            new_lines.append('    ' + line)
        else:
            new_lines.append(line)
    else:
        new_lines.append(line)

with open(p, "w") as f:
    f.writelines(new_lines)
print("dashboard.py indentation fixed")
