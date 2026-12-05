#!/usr/bin/env python3
"""AI BRAIN: one small tool that gives any codebase a memory an AI (or a new person) can use in seconds.

    python3 brain/brain.py init        set up this project (config, AI_GUIDE.md, STRUCTURE.md, CLAUDE.md, symbols.idx, hook)
    python3 brain/brain.py index       rebuild symbols.idx + the auto file-map block inside AI_GUIDE.md
    python3 brain/brain.py find NAME   where is this symbol?  (reads symbols.idx; prefix match, case-insensitive)
    python3 brain/brain.py structure   check STRUCTURE.md lists every file (and nothing that is gone); --draft adds missing files
    python3 brain/brain.py inventory   write docs/ALL_FEATURES.md: every file with lines, size, purpose + totals
    python3 brain/brain.py start       branch, is the base behind origin, next unchecked item of the plan(s)
    python3 brain/brain.py check       index + structure + the build/syntax/test commands from brain.json
    python3 brain/brain.py hooks       install the git pre-commit hook (keeps the index and STRUCTURE.md honest)

Pure Python 3.8+ standard library. No network. Works in any language: it indexes Python, JS/TS, Go, Rust, Java/Kotlin/C#,
Ruby, PHP, C/C++, Swift, Dart, shell, SQL, HTML ids and CSS classes by simple line patterns (fast, forgiving, never executes your code).
Config lives in brain/brain.json (created by `init`; edit it freely).
"""
import datetime, fnmatch, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_NAME = 'brain.json'

DEFAULT_CFG = {
    "project": "",
    "root_note": "",
    "ignore_dirs": [".git", "node_modules", "dist", "build", "out", "target", "vendor", "__pycache__", ".venv", "venv", ".next",
                    ".nuxt", ".cache", "coverage", ".idea", ".vscode", ".gradle", "Pods", "bin", "obj", ".terraform", ".pytest_cache"],
    "ignore_globs": ["*.pyc", "*.min.js", "*.min.css", "*.map", "*.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
                     "*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp", "*.ico", "*.svg", "*.woff", "*.woff2", "*.ttf", "*.pdf", "*.zip",
                     "*.mp3", "*.mp4", "*.mov", "*.sqlite", "*.db", ".DS_Store"],
    "structure_ignore": ["symbols.idx", "brain/*", ".claude/*", ".githooks/*", "AI_GUIDE.md", "STRUCTURE.md", "CLAUDE.md", "docs/ALL_FEATURES.md"],
    "index_ignore_globs": ["brain/*", ".claude/*"],
    "max_index_file_kb": 1500,
    "commands": {"build": "", "syntax": "", "tests": []},
    "plans_glob": "docs/*PLAN*.md",
    "main_branch": "main",
    "work_branches": [],
}

# ------------------------------------------------------------------ helpers
def sh(cmd, cwd=None):
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout or '').strip(), (r.stderr or '').strip()

def find_root():
    """brain/ lives at the project root, so the project root is the folder above this file (works in a monorepo subfolder too)."""
    return os.path.dirname(HERE)

ROOT = find_root()

def cfg():
    p = os.path.join(HERE, CFG_NAME)
    c = json.loads(json.dumps(DEFAULT_CFG))
    if os.path.exists(p):
        try:
            c.update(json.load(open(p, encoding='utf-8')))
        except Exception as e:
            print('brain.json is not valid JSON:', e); sys.exit(2)
    return c

def read(p):
    try:
        return open(os.path.join(ROOT, p), encoding='utf-8', errors='replace').read()
    except Exception:
        return ''

def is_binary(path):
    try:
        with open(path, 'rb') as f:
            return b'\0' in f.read(2048)
    except Exception:
        return True

def project_files(c):
    """Every project file (git-tracked + untracked-not-ignored when git exists, else a directory walk), relative paths."""
    files = []
    rc, out, _ = sh('git ls-files -co --exclude-standard', ROOT)
    if rc == 0 and out:
        files = [f for f in out.split('\n') if f]
    else:
        for d, ds, fs in os.walk(ROOT):
            ds[:] = [x for x in sorted(ds) if x not in c['ignore_dirs']]
            for f in sorted(fs):
                files.append(os.path.relpath(os.path.join(d, f), ROOT))
    keep = []
    for f in files:
        parts = f.replace('\\', '/').split('/')
        if any(p in c['ignore_dirs'] for p in parts[:-1]):
            continue
        if any(fnmatch.fnmatch(parts[-1], g) or fnmatch.fnmatch(f, g) for g in c['ignore_globs']):
            continue
        if not os.path.isfile(os.path.join(ROOT, f)):
            continue
        keep.append(f.replace('\\', '/'))
    return sorted(set(keep))

def lines_bytes(rel):
    p = os.path.join(ROOT, rel)
    if is_binary(p):
        return 0, os.path.getsize(p)
    b = open(p, 'rb').read()
    return b.count(b'\n') + (1 if b and not b.endswith(b'\n') else 0), len(b)

def kb(b):
    return '%.1f KB' % (b / 1024) if b < 1048576 else '%.2f MB' % (b / 1048576)

# ------------------------------------------------------------------ symbol index
P = re.compile
LANG = {
    'py':   [('class', P(r'^\s{0,8}class\s+([A-Za-z_]\w*)')), ('fn', P(r'^\s{0,8}(?:async\s+)?def\s+([A-Za-z_]\w*)')), ('const', P(r'^([A-Z][A-Z0-9_]{2,})\s*[:=]'))],
    'js':   [('class', P(r'^\s{0,4}(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+([A-Za-z_$][\w$]*)')),
             ('fn', P(r'^\s{0,4}(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)')),
             ('fn', P(r'^\s{0,4}(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>')),
             ('fn', P(r'^\s{0,4}(?:window|globalThis|exports|module\.exports)\.([A-Za-z_$][\w$]*)\s*=\s*(?:async\s+)?function')),
             ('const', P(r'^\s{0,4}(?:export\s+)?(?:const|let|var)\s+([A-Z][A-Z0-9_]{2,})\s*=')),
             ('type', P(r'^\s{0,4}(?:export\s+)?(?:interface|type|enum)\s+([A-Za-z_$][\w$]*)'))],
    'go':   [('fn', P(r'^func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)')), ('type', P(r'^type\s+([A-Za-z_]\w*)\s+(?:struct|interface)'))],
    'rs':   [('fn', P(r'^\s{0,8}(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+([A-Za-z_]\w*)')),
             ('type', P(r'^\s{0,4}(?:pub(?:\([^)]*\))?\s+)?(?:struct|enum|trait|union)\s+([A-Za-z_]\w*)'))],
    'jvm':  [('class', P(r'^\s{0,4}(?:public\s+|private\s+|protected\s+|internal\s+|abstract\s+|final\s+|open\s+|sealed\s+|data\s+|static\s+)*(?:class|interface|enum|object|record)\s+([A-Za-z_]\w*)')),
             ('fn', P(r'^\s{0,8}(?:public|private|protected|internal)?\s*(?:static\s+)?(?:suspend\s+)?(?:fun|void|[A-Z][\w<>\[\],? ]*)\s+([a-z_]\w*)\s*\([^;]*\)\s*(?:\{|:|=|throws)'))],
    'rb':   [('class', P(r'^\s{0,6}(?:class|module)\s+([A-Z]\w*)')), ('fn', P(r'^\s{0,8}def\s+(?:self\.)?([a-z_]\w*[?!=]?)'))],
    'php':  [('class', P(r'^\s{0,4}(?:abstract\s+|final\s+)?(?:class|interface|trait)\s+([A-Za-z_]\w*)')), ('fn', P(r'^\s{0,8}(?:public\s+|private\s+|protected\s+|static\s+)*function\s+&?([A-Za-z_]\w*)'))],
    'c':    [('type', P(r'^\s{0,2}(?:typedef\s+)?(?:struct|enum|union|class|namespace)\s+([A-Za-z_]\w*)')),
             ('fn', P(r'^[A-Za-z_][\w \t\*&:<>,]*?[ \t\*&]([A-Za-z_]\w*)\s*\([^;{]*\)\s*(?:const\s*)?\{?\s*$')), ('const', P(r'^#define\s+([A-Z][A-Z0-9_]{2,})'))],
    'swift': [('class', P(r'^\s{0,4}(?:public\s+|private\s+|internal\s+|final\s+|open\s+)*(?:class|struct|enum|protocol|extension|actor)\s+([A-Za-z_]\w*)')),
              ('fn', P(r'^\s{0,8}(?:public\s+|private\s+|internal\s+|static\s+|override\s+|@\w+\s+)*func\s+([A-Za-z_]\w*)'))],
    'dart': [('class', P(r'^\s{0,2}(?:abstract\s+)?(?:class|mixin|enum|extension)\s+([A-Za-z_]\w*)')), ('fn', P(r'^\s{0,2}[A-Za-z_<>?,\[\] ]+\s+([a-zA-Z_]\w*)\s*\([^;]*\)\s*(?:async\s*)?\{'))],
    'sh':   [('fn', P(r'^\s{0,2}(?:function\s+)?([A-Za-z_][\w-]*)\s*\(\)\s*\{?'))],
    'sql':  [('fn', P(r'^\s*create\s+(?:or\s+replace\s+)?(?:table|view|function|procedure|index|trigger)\s+(?:if\s+not\s+exists\s+)?([\w."]+)', re.I))],
    'html': [('id', P(r'''\bid=["']([A-Za-z][\w:-]*)["']'''))],
    'css':  [('class', P(r'^\s*\.([A-Za-z_][\w-]*)\s*[{,:\s]'))],
    'md':   [('heading', P(r'^#{1,3}\s+(.+?)\s*$'))],
}
EXT = {'.py': 'py', '.js': 'js', '.jsx': 'js', '.mjs': 'js', '.cjs': 'js', '.ts': 'js', '.tsx': 'js', '.vue': 'js', '.svelte': 'js', '.go': 'go', '.rs': 'rs',
       '.java': 'jvm', '.kt': 'jvm', '.kts': 'jvm', '.cs': 'jvm', '.scala': 'jvm', '.rb': 'rb', '.php': 'php', '.c': 'c', '.h': 'c', '.cc': 'c', '.cpp': 'c',
       '.hpp': 'c', '.swift': 'swift', '.dart': 'dart', '.sh': 'sh', '.bash': 'sh', '.sql': 'sql', '.html': 'html', '.htm': 'html', '.css': 'css', '.scss': 'css',
       '.md': None}  # md headings are not symbols; listed so `find` of a doc title is possible only for files you opt in

def index_file(rel, c):
    ext = os.path.splitext(rel)[1].lower()
    lang = EXT.get(ext)
    if not lang:
        return []
    p = os.path.join(ROOT, rel)
    if os.path.getsize(p) > c['max_index_file_kb'] * 1024 or is_binary(p):
        return []
    out, seen = [], set()
    text = open(p, encoding='utf-8', errors='replace').read().split('\n')
    for i, line in enumerate(text, 1):
        if len(line) > 400:
            continue
        for kind, rx in LANG[lang]:
            m = rx.search(line)
            if m:
                name = m.group(1)
                if (name, kind) in seen and kind in ('class', 'fn'):
                    break
                seen.add((name, kind))
                out.append((name, kind, '%s:%d' % (rel, i)))
                break
    return out

def area_of(rel):
    parts = rel.split('/')
    if len(parts) == 1:
        return '(root)'
    if parts[0] in ('apps', 'packages', 'services', 'modules', 'libs', 'src') and len(parts) > 2:
        return '/'.join(parts[:2])
    return parts[0]

def cmd_index(c=None):
    c = c or cfg()
    files = project_files(c)
    rows, by_area = [], {}
    for rel in files:
        n, b = lines_bytes(rel)
        by_area.setdefault(area_of(rel), []).append((rel, n, b))
        if any(fnmatch.fnmatch(rel, g) for g in c['index_ignore_globs']):
            continue
        rows += index_file(rel, c)
    with open(os.path.join(ROOT, 'symbols.idx'), 'w', encoding='utf-8') as f:
        f.write('# AUTO-GENERATED by brain/brain.py - do not edit. Format: name<TAB>kind<TAB>file:line\n'
                '# Use: grep -n "^name" symbols.idx   (never read this file whole)   or   python3 brain/brain.py find name\n')
        for n, k, w in sorted(rows, key=lambda r: (r[0].lower(), r[2])):
            f.write('%s\t%s\t%s\n' % (n, k, w))
    auto = ['<!-- AUTO:START (rewritten by `python3 brain/brain.py index`; do not edit by hand) -->',
            '_Generated %s - %d files, %d symbols in `symbols.idx`._' % (datetime.date.today().isoformat(), len(files), len(rows)), '',
            '### File map (lines / KB)']
    for a in sorted(by_area):
        items = by_area[a]
        auto += ['', '**%s** - %d files, %s lines, %d KB' % (a, len(items), format(sum(i[1] for i in items), ','), sum(i[2] for i in items) // 1024), '```']
        for rel, n, b in items[:400]:
            auto.append('%-60s %6d lines %5d KB' % (rel[-60:], n, max(1, b // 1024) if b else 0))
        if len(items) > 400:
            auto.append('... and %d more files' % (len(items) - 400))
        auto.append('```')
    auto.append('<!-- AUTO:END -->')
    block = '\n'.join(auto)
    gp = os.path.join(ROOT, 'AI_GUIDE.md')
    g = open(gp, encoding='utf-8').read() if os.path.exists(gp) else '# AI_GUIDE.md\n\n<!-- AUTO:START -->\n<!-- AUTO:END -->\n'
    if 'AUTO:START' in g:
        g = re.sub(r'<!-- AUTO:START.*?<!-- AUTO:END -->', lambda m: block, g, flags=re.S)
    else:
        g = g.rstrip('\n') + '\n\n## Auto-generated map (do not edit)\n' + block + '\n'
    open(gp, 'w', encoding='utf-8').write(g)
    print('index: %d files, %d symbols -> symbols.idx + AI_GUIDE.md auto block' % (len(files), len(rows)))

def cmd_find(args):
    if not args:
        print('usage: brain.py find NAME'); return 2
    p = os.path.join(ROOT, 'symbols.idx')
    if not os.path.exists(p):
        print('no symbols.idx yet: run `python3 brain/brain.py index`'); return 2
    q = args[0].lower(); hits = 0
    for ln in open(p, encoding='utf-8'):
        if ln.startswith('#'):
            continue
        name = ln.split('\t', 1)[0]
        if name.lower().startswith(q) or (len(q) > 3 and q in name.lower()):
            print(ln.rstrip()); hits += 1
            if hits >= 40:
                print('... (more; narrow the name)'); break
    if not hits:
        print('no symbol starts with "%s"; try a shorter name, or grep the folder' % args[0])
    return 0

# ------------------------------------------------------------------ STRUCTURE.md
LISTED = re.compile(r'^- `([^`]+)` — (.*)$', re.M)

def first_comment(rel):
    """A best-effort one-line purpose from the file's first comment / docstring / heading / <title>."""
    p = os.path.join(ROOT, rel)
    if is_binary(p) or os.path.getsize(p) > 2_000_000:
        return ''
    txt = open(p, encoding='utf-8', errors='replace').read(3000)
    pats = [r'^\s*(?:"""|\'\'\')\s*(.+?)\s*(?:"""|\'\'\'|$)', r'^\s*/\*+\s*[=*-]*\s*\n?\s*\*?\s*(.+?)\s*(?:\*/|$)', r'^\s*(?://|#|--)\s*(?!!)(.{12,})$',
            r'^\s*<!--\s*(.+?)\s*(?:-->|$)', r'^#\s+(.+)$', r'<title>\s*(.+?)\s*</title>']
    for line in txt.split('\n')[:25]:
        s = line.strip()
        if not s or s.startswith(('#!', '<?', '<!doctype', '<!DOCTYPE', 'import ', 'from ', 'use ', 'package ', '"use strict', "'use strict")):
            continue
        for rx in pats:
            m = re.match(rx, line)
            if m and len(m.group(1).strip(' =*-/#')) >= 8:
                return m.group(1).strip(' =*-/#"\'')[:160]
    m = re.search(pats[-1], txt, re.I | re.S)
    return (m.group(1).strip()[:160] if m else '')

def guess_purpose(rel):
    d = first_comment(rel)
    if d:
        return d
    name = os.path.basename(rel)
    base = re.sub(r'^\d+[-_.]', '', os.path.splitext(name)[0]).replace('-', ' ').replace('_', ' ')
    return ('%s (describe me)' % base).strip()

def parse_structure():
    txt = read('STRUCTURE.md')
    return {m.group(1): m.group(2) for m in LISTED.finditer(txt)}

def cmd_structure(args):
    c = cfg()
    draft = '--draft' in args
    actual = [f for f in project_files(c) if not any(fnmatch.fnmatch(f, g) for g in c['structure_ignore'])]
    listed = parse_structure()
    missing = [f for f in actual if f not in listed]
    ghost = [p for p in listed if not os.path.exists(os.path.join(ROOT, p)) and not p.endswith('/')]
    if draft and missing:
        sp = os.path.join(ROOT, 'STRUCTURE.md')
        txt = open(sp, encoding='utf-8').read() if os.path.exists(sp) else '# STRUCTURE.md - every file and what it does\n\n'
        add = ['', '### Added %s (check the descriptions marked "describe me")' % datetime.date.today().isoformat()]
        for f in missing:
            add.append('- `%s` — %s' % (f, guess_purpose(f)))
        open(sp, 'w', encoding='utf-8').write(txt.rstrip('\n') + '\n' + '\n'.join(add) + '\n')
        print('structure: added %d files to STRUCTURE.md (edit the "describe me" lines)' % len(missing))
        missing = []; listed = parse_structure()
    for f in missing:
        print('NOT IN STRUCTURE.md:', f)
    for g in ghost:
        print('IN STRUCTURE.md BUT MISSING ON DISK:', g)
    if missing or ghost:
        print('-> fix STRUCTURE.md (`- `path` — what it does`), or run `python3 brain/brain.py structure --draft` to add missing files.')
        return 1
    print('structure: OK (%d files listed)' % len(listed))
    return 0

# ------------------------------------------------------------------ inventory (the "all features" file)
def cmd_inventory():
    c = cfg()
    files = [f for f in project_files(c) if f != 'docs/ALL_FEATURES.md']
    listed = parse_structure()
    rows = [(f,) + lines_bytes(f) + (listed.get(f, ''),) for f in files]
    tl, tb = sum(r[1] for r in rows), sum(r[2] for r in rows)
    by_area, by_ext = {}, {}
    for r in rows:
        a = by_area.setdefault(area_of(r[0]), [0, 0, 0]); a[0] += 1; a[1] += r[1]; a[2] += r[2]
        e = by_ext.setdefault(os.path.splitext(r[0])[1].lower() or '(none)', [0, 0, 0]); e[0] += 1; e[1] += r[1]; e[2] += r[2]
    W = ['# %s - everything inside (one-file inventory)' % (c['project'] or os.path.basename(ROOT)), '',
         '> Generated %s by `python3 brain/brain.py inventory`. Do not hand-edit. Purposes come from STRUCTURE.md.' % datetime.date.today().isoformat(), '',
         '- Files: **%d** - Lines: **%s** - Size: **%s**' % (len(rows), format(tl, ','), kb(tb)), '', '## By area', '',
         '| Area | Files | Lines | Size |', '|---|---:|---:|---:|']
    for a, v in sorted(by_area.items(), key=lambda kv: -kv[1][1]):
        W.append('| `%s` | %d | %s | %s |' % (a, v[0], format(v[1], ','), kb(v[2])))
    W += ['', '## By file type', '', '| Type | Files | Lines | Size |', '|---|---:|---:|---:|']
    for e, v in sorted(by_ext.items(), key=lambda kv: -kv[1][1]):
        W.append('| `%s` | %d | %s | %s |' % (e, v[0], format(v[1], ','), kb(v[2])))
    W += ['', '## Every file', '']
    grp = {}
    for r in rows:
        grp.setdefault(os.path.dirname(r[0]) or '(root)', []).append(r)
    for g, rs in sorted(grp.items()):
        W += ['### `%s/` - %d files, %s lines' % (g, len(rs), format(sum(x[1] for x in rs), ',')), '', '| File | Lines | Size | Purpose |', '|---|---:|---:|---|']
        for r in rs:
            W.append('| `%s` | %s | %s | %s |' % (os.path.basename(r[0]), format(r[1], ','), kb(r[2]), (r[3] or '').replace('|', '\\|')))
        W.append('')
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    open(os.path.join(ROOT, 'docs', 'ALL_FEATURES.md'), 'w', encoding='utf-8').write('\n'.join(W))
    print('inventory: docs/ALL_FEATURES.md (%d files, %s lines)' % (len(rows), format(tl, ',')))

# ------------------------------------------------------------------ session helpers
def cmd_start():
    c = cfg()
    _, br, _ = sh('git rev-parse --abbrev-ref HEAD', ROOT)
    _, head, _ = sh('git rev-parse --short HEAD', ROOT)
    sh('git fetch -q origin', ROOT)
    main = c['main_branch']
    rc, behind, _ = sh('git rev-list --count HEAD..origin/%s' % main, ROOT)
    print('branch: %s @ %s | commits behind origin/%s: %s' % (br or '?', head or '?', main, behind if rc == 0 else 'unknown (no remote?)'))
    if rc == 0 and behind not in ('0', ''):
        print('-> BEHIND: run `git fetch origin %s && git rebase origin/%s` before you change anything' % (main, main))
    _, st, _ = sh('git status --short', ROOT)
    print('working tree: %s' % ('clean' if not st else '%d changed files' % len(st.split('\n'))))
    import glob
    for p in sorted(glob.glob(os.path.join(ROOT, c['plans_glob']))):
        for ln in open(p, encoding='utf-8', errors='replace'):
            if re.match(r'^\s*- \[( |~)\]', ln):
                print('[%s] next unchecked: %s' % (os.path.relpath(p, ROOT), ln.strip()[:180])); break
    print('read AI_GUIDE.md (rules + router), then STRUCTURE.md once; find code with: python3 brain/brain.py find NAME')

def run_cmds(label, cmds):
    ok = True
    for cmd in ([cmds] if isinstance(cmds, str) else cmds):
        if not cmd:
            continue
        rc, out, err = sh(cmd, ROOT)
        tail = (out + '\n' + err).strip().split('\n')[-2:]
        print('%s: %s  [%s]' % (label, 'ok' if rc == 0 else 'FAILED', cmd[:70]))
        if rc != 0:
            print('\n'.join('   ' + t[:200] for t in tail)); ok = False
    return ok

def cmd_check():
    c = cfg(); ok = True
    cmd_index(c)
    ok &= cmd_structure([]) == 0
    ok &= run_cmds('build', c['commands'].get('build', ''))
    ok &= run_cmds('syntax', c['commands'].get('syntax', ''))
    for t in c['commands'].get('tests', []):
        ok &= run_cmds('test', t)
    print('CHECK:', 'ALL GOOD' if ok else 'PROBLEMS ABOVE')
    return 0 if ok else 1

HOOK = '''#!/bin/sh
# AI BRAIN pre-commit: keeps symbols.idx / AI_GUIDE.md fresh and refuses a commit when STRUCTURE.md is out of date.
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 0
python3 brain/brain.py index >/dev/null 2>&1 && git add symbols.idx AI_GUIDE.md 2>/dev/null
python3 brain/brain.py structure || { echo "commit blocked: update STRUCTURE.md (python3 brain/brain.py structure --draft adds missing files)"; exit 1; }
exit 0
'''

def cmd_hooks():
    hp = os.path.join(ROOT, '.githooks')
    os.makedirs(hp, exist_ok=True)
    p = os.path.join(hp, 'pre-commit')
    open(p, 'w', encoding='utf-8').write(HOOK)
    os.chmod(p, 0o755)
    rc, _, err = sh('git config core.hooksPath .githooks', ROOT)
    print('hooks: installed .githooks/pre-commit' + ('' if rc == 0 else ' (git config failed: %s)' % err))

# ------------------------------------------------------------------ init
def detect(files):
    exts = {}
    for f in files:
        e = os.path.splitext(f)[1].lower(); exts[e] = exts.get(e, 0) + 1
    names = set(os.path.basename(f) for f in files)
    cmds = {"build": "", "syntax": "", "tests": []}
    if 'package.json' in names:
        try:
            scripts = json.load(open(os.path.join(ROOT, 'package.json'))).get('scripts', {})
        except Exception:
            scripts = {}
        if 'build' in scripts: cmds['build'] = 'npm run build'
        if 'lint' in scripts: cmds['syntax'] = 'npm run lint'
        if 'test' in scripts: cmds['tests'] = ['npm test']
    elif any(n in names for n in ('pyproject.toml', 'setup.py', 'requirements.txt')):
        cmds['syntax'] = 'python3 -m compileall -q .'
        if any(f.startswith('tests/') or f.startswith('test_') for f in files): cmds['tests'] = ['python3 -m pytest -q']
    elif 'go.mod' in names:
        cmds['build'] = 'go build ./...'; cmds['tests'] = ['go test ./...']
    elif 'Cargo.toml' in names:
        cmds['build'] = 'cargo build'; cmds['tests'] = ['cargo test']
    elif 'Makefile' in names:
        cmds['build'] = 'make'
    return cmds, sorted(exts.items(), key=lambda kv: -kv[1])[:6]

def cmd_init(args):
    c = cfg()
    p = os.path.join(HERE, CFG_NAME)
    files = project_files(c)
    cmds, top = detect(files)
    if not os.path.exists(p):
        c['project'] = os.path.basename(ROOT)
        c['commands'] = cmds
        json.dump(c, open(p, 'w', encoding='utf-8'), indent=2); print('init: wrote brain/brain.json (project=%s)' % c['project'])
    tpl = os.path.join(HERE, 'templates')
    for src, dst in (('AI_GUIDE.md', 'AI_GUIDE.md'), ('CLAUDE.md', 'CLAUDE.md')):
        d = os.path.join(ROOT, dst)
        if not os.path.exists(d) and os.path.exists(os.path.join(tpl, src)):
            t = open(os.path.join(tpl, src), encoding='utf-8').read().replace('{{PROJECT}}', c['project'] or os.path.basename(ROOT))
            t = t.replace('{{TOP_TYPES}}', ', '.join('%s x%d' % (e or 'none', n) for e, n in top))
            open(d, 'w', encoding='utf-8').write(t); print('init: wrote', dst)
        elif os.path.exists(d):
            print('init: kept existing', dst)
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    for src in ('PLAN_TEMPLATE.md', 'AI_START_HERE.md'):
        d = os.path.join(ROOT, 'docs', src)
        s = os.path.join(tpl, src)
        if not os.path.exists(d) and os.path.exists(s):
            open(d, 'w', encoding='utf-8').write(open(s, encoding='utf-8').read().replace('{{PROJECT}}', c['project'])); print('init: wrote docs/' + src)
    if not os.path.exists(os.path.join(ROOT, 'STRUCTURE.md')):
        open(os.path.join(ROOT, 'STRUCTURE.md'), 'w', encoding='utf-8').write(
            '# STRUCTURE.md - every file and what it does\n\nOne line per file: ``- `path` — what it does``. `python3 brain/brain.py structure` fails if a file is missing here.\n'
            'Rule: add/rename/move/delete a file => update this file in the same change.\n')
        cmd_structure(['--draft'])
    cmd_index(c)
    if '--no-hooks' not in args:
        cmd_hooks()
    print('\ninit done. Next: open AI_GUIDE.md, fill section "Project in 10 lines" and "Router", fix "describe me" lines in STRUCTURE.md.')

def main():
    a = sys.argv[1:]
    cmd = a[0] if a else 'help'
    if cmd == 'init': return cmd_init(a[1:])
    if cmd == 'index': return cmd_index()
    if cmd == 'find': return cmd_find(a[1:])
    if cmd == 'structure': return cmd_structure(a[1:])
    if cmd == 'inventory': return cmd_inventory()
    if cmd == 'start': return cmd_start()
    if cmd == 'check': return cmd_check()
    if cmd == 'hooks': return cmd_hooks()
    print(__doc__); return 0

if __name__ == '__main__':
    sys.exit(main() or 0)
