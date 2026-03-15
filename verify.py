import py_compile, sys
files = [
    'modules/vod_segmenter.py',
    'modules/embedding_generator.py',
    'modules/segment_summarizer.py',
    'modules/llm_scorer.py',
    'modules/clip_merger.py',
    'modules/clip_output.py',
    'modules/pipeline.py',
    'modules/scoring.py',
    'modules/models.py',
]
ok = 0
for f in files:
    try:
        py_compile.compile(f, doraise=True)
        print(f'{f}: OK')
        ok += 1
    except py_compile.PyCompileError as e:
        print(f'{f}: FAIL - {e}')
print(f'\n{ok}/{len(files)} files passed')