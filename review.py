import py_compile, os, json, re, ast
base = r'C:\Users\kency\AI_Highlighter'
errors = []
warnings = []
print('='*70)
print('AI HIGHLIGHTER - COMPREHENSIVE CODEBASE REVIEW')
print('='*70)

# 1. Syntax check all Python files
print('\n[1] SYNTAX CHECK')
print('-'*50)
py_files = []
for root, dirs, files in os.walk(base):
    for f in files:
        if f.endswith('.py'):
            py_files.append(os.path.join(root, f))
ok = fail = 0
for fp in sorted(py_files):
    rel = os.path.relpath(fp, base)
    try:
        py_compile.compile(fp, doraise=True)
        ok += 1
    except py_compile.PyCompileError as e:
        fail += 1
        errors.append(f'SYNTAX: {rel}: {e}')
        print(f'  FAIL: {rel}')
print(f'  {ok} OK, {fail} FAIL out of {len(py_files)} files')

# 2. Version consistency
print('\n[2] VERSION CONSISTENCY')
print('-'*50)
vj = os.path.join(base, 'version.json')
if os.path.exists(vj):
    with open(vj) as f:
        vd = json.load(f)
    print(f'  version.json: {json.dumps(vd)}')
versions = {}
for fp in py_files:
    rel = os.path.relpath(fp, base)
    with open(fp, 'r', errors='replace') as f:
        c = f.read()
    for m in re.finditer(r'["\'](\d+\.\d+\.\d+)["\']', c):
        v = m.group(1)
        if v.startswith(('1.','2.')):
            versions.setdefault(rel, []).append(v)
for k,v in sorted(versions.items()):
    print(f'  {k}: {", ".join(set(v))}')


# 3. Key files existence
print('\n[3] KEY FILES')
print('-'*50)
key_files = ['main.py','run_server.py','version.json','backend/app.py',
    'modules/api.py','modules/config.py','modules/dashboard.py',
    'modules/feature_extraction.py','modules/pipeline.py',
    'modules/rendering.py','modules/scoring.py','modules/transcription.py',
    'modules/voice_clipping.py','modules/embedding_generator.py',
    'modules/build_system.py','modules/update_dashboard.py']
for kf in key_files:
    fp = os.path.join(base, kf)
    if os.path.exists(fp):
        sz = os.path.getsize(fp)
        print(f'  OK {kf} ({sz:,}b)')
    else:
        errors.append(f'MISSING: {kf}')
        print(f'  MISSING {kf}')

# 4. Detailed content checks
print('\n[4] CONTENT CHECKS')
print('-'*50)

# Check config.py
cf = os.path.join(base,'modules','config.py')
if os.path.exists(cf):
    with open(cf,'r',errors='replace') as f: cc=f.read()
    m = re.search(r'score_threshold.*?(\d+\.\d+)', cc)
    if m:
        t = float(m.group(1))
        print(f'  config.py score_threshold: {t}')
        if t < 0.65: warnings.append(f'score_threshold={t}, should be >=0.65')
    m = re.search(r'min_length.*?(\d+)', cc)
    if m: print(f'  config.py min_length: {m.group(1)}')
    m = re.search(r'max_length.*?(\d+)', cc)
    if m: print(f'  config.py max_length: {m.group(1)}')

# Check rendering.py
rf = os.path.join(base,'modules','rendering.py')
if os.path.exists(rf):
    with open(rf,'r',errors='replace') as f: rc=f.read()
    checks = [('ffmpeg','ffmpeg' in rc.lower()),
              ('captions','caption' in rc.lower() or 'subtitle' in rc.lower()),
              ('1080x1920','1080' in rc and '1920' in rc),
              ('libx264','libx264' in rc),('aac','aac' in rc.lower())]
    for n,ok in checks:
        print(f'  rendering.py {n}: {"OK" if ok else "MISSING"}')
        if not ok: warnings.append(f'rendering.py missing {n}')
    if '-ss' in rc and '-to' in rc:
        print('  rendering.py clip trim: uses -ss/-to')
    if '-t' in rc:
        print('  rendering.py clip trim: uses -t duration')


# Check api.py
af = os.path.join(base,'modules','api.py')
if os.path.exists(af):
    with open(af,'r',errors='replace') as f: ac=f.read()
    checks = [('FastAPI','FastAPI' in ac),('CORS','CORSMiddleware' in ac),
              ('health','/health' in ac),('analyze','analyze' in ac),
              ('twitch','twitch' in ac.lower()),('dashboard','dashboard' in ac.lower())]
    for n,ok in checks:
        print(f'  api.py {n}: {"OK" if ok else "MISSING"}')
    # Check version in health endpoint
    m = re.search(r'version.*?["\'](\d+\.\d+\.\d+)["\']', ac)
    if m: print(f'  api.py health version: {m.group(1)}')

# Check dashboard.py
df = os.path.join(base,'modules','dashboard.py')
if os.path.exists(df):
    with open(df,'r',errors='replace') as f: dc=f.read()
    checks = [('CSS','css' in dc.lower() or 'style' in dc.lower()),
              ('HTML','html' in dc.lower()),('clips','clip' in dc.lower()),
              ('scores','score' in dc.lower())]
    for n,ok in checks:
        print(f'  dashboard.py {n}: {"OK" if ok else "MISSING"}')

# Check backend/app.py
bf = os.path.join(base,'backend','app.py')
if os.path.exists(bf):
    with open(bf,'r',errors='replace') as f: bc=f.read()
    print(f'  backend/app.py: {len(bc)} chars')
    if 'modules.api' in bc: print('    imports modules.api: OK')
    if 'FastAPI' in bc: print('    FastAPI: OK')
    m = re.search(r'version.*?["\'](\d+\.\d+\.\d+)["\']', bc)
    if m: print(f'    version: {m.group(1)}')

# Check main.py
mf = os.path.join(base,'main.py')
if os.path.exists(mf):
    with open(mf,'r',errors='replace') as f: mc=f.read()
    print(f'  main.py: {len(mc)} chars')
    if 'uvicorn' in mc: print('    uvicorn: OK')

# Check run_server.py
sf = os.path.join(base,'run_server.py')
if os.path.exists(sf):
    with open(sf,'r',errors='replace') as f: sc=f.read()
    print(f'  run_server.py: {len(sc)} chars')
    if 'uvicorn' in sc: print('    uvicorn: OK')

# 5. Check other modules
print('\n[5] OTHER MODULES')
print('-'*50)
other_mods = ['scoring.py','transcription.py','pipeline.py',
    'feature_extraction.py','voice_clipping.py','embedding_generator.py',
    'build_system.py','update_dashboard.py']
for mod in other_mods:
    mf = os.path.join(base,'modules',mod)
    if os.path.exists(mf):
        with open(mf,'r',errors='replace') as f: mc=f.read()
        print(f'  {mod}: {len(mc)} chars OK')
    else:
        print(f'  {mod}: MISSING')

# 6. Import check
print('\n[6] IMPORT CHECK')
print('-'*50)
for fp in py_files:
    rel = os.path.relpath(fp, base)
    with open(fp,'r',errors='replace') as f:
        try:
            tree = ast.parse(f.read())
        except SyntaxError:
            continue
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module.startswith('modules.'):
                mod_file = node.module.replace('.', '/') + '.py'
                if not os.path.exists(os.path.join(base, mod_file)):
                    errors.append(f'{rel}: imports {node.module} but file not found')
                    print(f'  BROKEN: {rel} -> {node.module}')
print('  Import check complete')

# 7. Summary
print('\n' + '='*70)
print('SUMMARY')
print('='*70)
print(f'Python files: {len(py_files)}')
print(f'Syntax errors: {fail}')
print(f'Errors: {len(errors)}')
print(f'Warnings: {len(warnings)}')
if errors:
    print('\nERRORS:')
    for e in errors: print(f'  [E] {e}')
if warnings:
    print('\nWARNINGS:')
    for w in warnings: print(f'  [W] {w}')
if not errors and not warnings:
    print('\nALL CHECKS PASSED!')
print('='*70)
