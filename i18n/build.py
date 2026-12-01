"""Build a translated copy of index.html: every Czech piece found by extract.py is swapped for its translation."""
import json, glob, importlib.util, sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
from extract import extract, CZ
here = os.path.dirname(__file__)
def load(lang):
    d = {}
    for f in sorted(glob.glob(f"{here}/{lang}_*.json")): d.update(json.load(open(f)))
    long = {}
    for f in sorted(glob.glob(f"{here}/{lang}_long*.py")):
        spec = importlib.util.spec_from_file_location("m", f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        long.update(m.L)
    return d, long
# the long note sheets are matched by how their Czech text starts (stable when the file changes)
LONG_KEYS = {600:'\n    <p class="d">Na rodinné fotce', 551:'<svg viewBox="0 0 320 236" class="tri"', 553:'\n    <p class="d">Foťák ti někdo rozházel', 555:'\n    <p><b>1 · Všechno ostré</b>',
  557:'\n    <p class="d">Perspektivu (tvar', 559:'\n    <p class="d">V tomhle levelu máš', 561:'\n    <p class="d">Světla ovládáš',
  563:'\n    <p class="d">Máš 3 minuty', 564:'\n    <p class="d">Pohled <b>2 · Nastavit</b>', 566:'\n    <p>Světlo do snímku',
  567:'\n    <p class="mono">f/1,4', 569:'\n    <p class="mono">1/8000', 571:'\n    <p class="mono">ISO 100', 573:'\n    <p>Světlo má barvu',
  575:'\n    <p><b>Expozimetr</b>', 576:'\n    <ul>\n      <li><b>14–24 mm</b>', 577:'\n    <p><b>AF / MF</b>', 578:'\n    <ul>\n      <li><b>Třetiny:',
  580:'\n    <p><b>Pohledy</b>'}
def build(src, lang):
    d, long = load(lang); s = open(src).read()
    segs = sorted(extract(s), key=lambda x: -x[0])
    missing = []
    for a, b, t in segs:
        lk = next((k for k, pre in LONG_KEYS.items() if t.startswith(pre.encode().decode("unicode_escape").encode("latin-1").decode("utf-8") if False else pre.replace("\\n", "\n"))), None)
        if lk is not None and lk in long: s = s[:a] + long[lk] + s[b:]
        elif t in d: s = s[:a] + d[t] + s[b:]
        elif CZ.search(t): missing.append(t)
    # numbers: decimal point instead of the Czech comma
    s = s.replace('.replace(".",",")', '').replace('.replace(".", ",")', '')
    s = s.replace('const LANG = "cs";', f'const LANG = "{lang}";')
    return s, missing
if __name__ == "__main__":
    out, miss = build(sys.argv[1], sys.argv[2])
    open(sys.argv[3], "w").write(out)
    print("missing:", len(miss)); [print(" ", repr(m[:120])) for m in dict.fromkeys(miss)]
