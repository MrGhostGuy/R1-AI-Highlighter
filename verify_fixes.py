print("=== VERIFICATION OF ALL FIXES ===")
print()

# 1. Check scoring.py thresholds
with open('modules/scoring.py', 'r', encoding='utf-8') as f:
    sc = f.read()
print("1. modules/scoring.py:")
if 'SCORE_THRESHOLD = 0.55' in sc:
    print("   SCORE_THRESHOLD = 0.55  [OK]")
else:
    print("   SCORE_THRESHOLD  [PROBLEM]")
if 'MEDIUM_QUALITY_THRESHOLD = 0.55' in sc:
    print("   MEDIUM_QUALITY_THRESHOLD = 0.55  [OK]")
else:
    print("   MEDIUM_QUALITY_THRESHOLD  [PROBLEM]")

# 2. Check api.py
with open('modules/api.py', 'r', encoding='utf-8') as f:
    ap = f.read()
print()
print("2. modules/api.py:")
if 'elif score >= 0.50: return "medium"' in ap:
    print("   qrating medium threshold = 0.50  [OK]")
else:
    print("   qrating threshold  [PROBLEM]")
if 'base_clips = max(5' in ap:
    print("   Clip count scaling  [OK]")
else:
    print("   Clip count scaling  [PROBLEM]")
if 'composite < 0.55' in ap:
    print("   AI composite threshold = 0.55  [OK]")
else:
    print("   AI composite threshold  [PROBLEM]")
if 'captions_enabled' in ap:
    print("   Caption data in clips  [OK]")
else:
    print("   Caption data  [PROBLEM]")
if 'caption_format' in ap:
    print("   Caption format (ASS)  [OK]")
else:
    print("   Caption format  [PROBLEM]")
if '"transcript":' in ap:
    print("   Transcript data in clips  [OK]")
else:
    print("   Transcript data  [PROBLEM]")

# Check vod_dur ordering
vd = ap.find('vod_dur = random.uniform(3600, 14400)')
hr = ap.find('hours = vod_dur / 3600.0')
if vd < hr:
    print("   vod_dur ordering (before hours)  [OK]")
else:
    print("   vod_dur ordering  [PROBLEM]")

# 3. Check rendering.py
with open('modules/rendering.py', 'r', encoding='utf-8') as f:
    rn = f.read()
print()
print("3. modules/rendering.py:")
if 'WIDTH = 1080' in rn and 'HEIGHT = 1920' in rn:
    print("   Vertical resolution 1080x1920  [OK]")
else:
    print("   Vertical resolution  [PROBLEM]")
if 'crop=ih*9/16:ih' in rn or 'scale=1080:1920' in rn:
    print("   FFmpeg vertical crop/scale  [OK]")
else:
    print("   FFmpeg vertical crop/scale  [PROBLEM]")
if 'ass=' in rn:
    print("   ASS subtitle burning  [OK]")
else:
    print("   ASS subtitle burning  [PROBLEM]")
if 'generate_ass_subtitles' in rn:
    print("   ASS subtitle generation  [OK]")
else:
    print("   ASS subtitle generation  [PROBLEM]")

# 4. Check pipeline.py
with open('modules/pipeline.py', 'r', encoding='utf-8') as f:
    pp = f.read()
print()
print("4. modules/pipeline.py:")
if 'hours = duration / 3600.0' in pp:
    print("   Candidate scaling with duration  [OK]")
else:
    print("   Candidate scaling  [PROBLEM]")

# 5. Check config.py
with open('modules/config.py', 'r', encoding='utf-8') as f:
    cf = f.read()
print()
print("5. modules/config.py:")
if 'min_length: int = 30' in cf and 'max_length: int = 120' in cf:
    print("   Clip length 30-120s  [OK]")
else:
    print("   Clip length  [PROBLEM]")
if 'WIDTH: int = 1080' in cf and 'HEIGHT: int = 1920' in cf:
    print("   Vertical 1080x1920  [OK]")
else:
    print("   Vertical resolution  [PROBLEM]")

# 6. Compile all
import py_compile
print()
print("6. Compile checks:")
for f in ['modules/api.py', 'modules/scoring.py', 'modules/pipeline.py', 'modules/rendering.py', 'modules/config.py', 'modules/transcription.py']:
    try:
        py_compile.compile(f, doraise=True)
        print(f"   {f}: OK")
    except py_compile.PyCompileError as e:
        print(f"   {f}: ERROR - {e}")

print()
print("=== VERIFICATION COMPLETE ===")
