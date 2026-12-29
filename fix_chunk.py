cur_path = r"static\index.html"
old_path = r"static\index.html.before_txt_multilang.bak"

def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read().splitlines(keepends=True)

def find(lines, text, start=0):
    for i in range(start, len(lines)):
        if text in lines[i]:
            return i
    raise SystemExit("Sapadla nahi: " + text)

cur, old = read(cur_path), read(old_path)

c1 = find(cur, "'Getting Started'")
c2 = find(cur, "setShowHistory(v=>!v)", c1)
o1 = find(old, "'Getting Started'")
o2 = find(old, "setShowHistory(v=>!v)", o1)

new = cur[:c1+1] + old[o1+1:o2] + cur[c2:]

with open(r"static\index_fixed.html", "w", encoding="utf-8", newline="") as f:
    f.writelines(new)

print("Juna tukda:", o2-o1-1, "lines | Aatacha:", c2-c1-1, "lines")