"""Find every piece of Czech text in index.html: HTML text/attributes and the static parts of JS strings.
Returns a list of (start, end, text) ranges; build.py swaps them for a translation."""
import re, json, sys
CZ = re.compile(r'[ěščřžýáíéůúňťďĚŠČŘŽÝÁÍÉŮÚŇŤĎ]')
WORD = re.compile(r'[A-Za-zÀ-ž]{2,}')

def js_segments(s, a, b, out):
    i = a
    while i < b:
        c = s[i]
        if c == '/' and s[i+1] == '/':            # line comment
            j = s.find('\n', i); i = b if j < 0 or j > b else j; continue
        if c == '/' and s[i+1] == '*':
            j = s.find('*/', i+2); i = j+2; continue
        if c in '"\'':
            j = i+1
            while s[j] != c:
                j += 2 if s[j] == '\\' else 1
            out.append((i+1, j, s[i+1:j])); i = j+1; continue
        if c == '`':
            i = template(s, i+1, out); continue
        i += 1

def template(s, i, out):
    start = i
    while True:
        c = s[i]
        if c == '\\': i += 2; continue
        if c == '`':
            out.append((start, i, s[start:i])); return i+1
        if c == '$' and s[i+1] == '{':
            out.append((start, i, s[start:i]))
            i = expr(s, i+2, out); start = i; continue
        i += 1

def expr(s, i, out):  # inside ${ ... } until the matching }
    depth = 1
    while True:
        c = s[i]
        if c in '"\'':
            j = i+1
            while s[j] != c: j += 2 if s[j] == '\\' else 1
            out.append((i+1, j, s[i+1:j])); i = j+1; continue
        if c == '`': i = template(s, i+1, out); continue
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return i+1
        i += 1

def html_segments(s, a, b, out):
    # text between tags
    for m in re.finditer(r'>([^<>]+)<', s[a:b]):
        t = m.group(1)
        if t.strip(): 
            st = a + m.start(1); lead = len(t) - len(t.lstrip()); trail = len(t.rstrip())
            out.append((st+lead, st+trail, t.strip()))
    for m in re.finditer(r'\b(aria-label|title|alt|placeholder)="([^"]*)"', s[a:b]):
        out.append((a+m.start(2), a+m.end(2), m.group(2)))

def extract(s):
    out = []
    pos = 0
    for m in re.finditer(r'<script>(.*?)</script>|<style>.*?</style>', s, re.S):
        html_segments(s, pos, m.start(), out)
        if m.group(1) is not None: js_segments(s, m.start(1), m.end(1), out)
        pos = m.end()
    html_segments(s, pos, len(s), out)
    return out

def is_text(t, extra):
    if not WORD.search(t): return False
    if CZ.search(t): return True
    return t in extra

if __name__ == '__main__':
    s = open(sys.argv[1]).read()
    segs = extract(s)
    extra = set(json.load(open(sys.argv[2]))) if len(sys.argv) > 2 else set()
    keep = [t for _,_,t in segs if is_text(t, extra)]
    uniq = list(dict.fromkeys(keep))
    json.dump(uniq, open('/tmp/claude-0/-home-claude/94a8d85f-3c7d-5c57-bd32-95bb69ba2450/scratchpad/cz_strings.json','w'), ensure_ascii=False, indent=0)
    # candidates without diacritics, to review by eye
    nod = sorted(set(t for _,_,t in segs if WORD.search(t) and not CZ.search(t) and ' ' in t.strip() and not re.search(r'[{};=<>]|\b(px|rgba|var|translate|none|auto)\b', t)))
    json.dump(nod, open('/tmp/claude-0/-home-claude/94a8d85f-3c7d-5c57-bd32-95bb69ba2450/scratchpad/nodia.json','w'), ensure_ascii=False, indent=0)
    print(len(segs), len(uniq), sum(len(x) for x in uniq), len(nod))
