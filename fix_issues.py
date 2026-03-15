import re

# === Fix 1: modules/scoring.py ===
with open('modules/scoring.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('SCORE_THRESHOLD = 0.65', 'SCORE_THRESHOLD = 0.55')
content = content.replace('MEDIUM_QUALITY_THRESHOLD = 0.65', 'MEDIUM_QUALITY_THRESHOLD = 0.55')

with open('modules/scoring.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed modules/scoring.py - lowered thresholds to 0.55')
