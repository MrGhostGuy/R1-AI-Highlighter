import os
files = [
    'backend/app.py',
    'modules/api.py',
    'modules/clip_merger.py',
    'modules/clip_output.py',
    'modules/config.py',
    'modules/dashboard.py',
    'modules/models.py',
    'modules/pipeline.py',
    'modules/rendering.py',
    'modules/scoring.py',
    'modules/voice_clipping.py',
    'modules/llm_scorer.py',
    'modules/llm_semantics.py',
    'output/dashboard.html',
]
for f in files:
    if os.path.exists(f):
        print(f'==== {f} ====')
        print(open(f, encoding='utf-8').read())
        print()
