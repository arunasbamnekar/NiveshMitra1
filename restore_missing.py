import re

cur_path = r"static\index.html"
old_path = r"static\index.html.before_txt_multilang.bak"

def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read().splitlines(keepends=True)

top = re.compile(r"^(?:(?:async\s+)?function\s+|const\s+|let\s+)([A-Za-z_$][\w$]*)")
stop = re.compile(r"^(?:(?:async\s+)?function\b|const\b|let\b|class\b|render\(|</script>)")

cur, old = read(cur_path), read(old_path)
have = {m.group(1) for l in cur if (m := top.match(l))}

added = []
for i, line in enumerate(old):
    m = top.match(line)
    if m and m.group(1) not in have:
        j = i + 1
        while j < len(old) and not stop.match(old[j]):
            j += 1
        added += old[i:j]
        print("Add:", m.group(1), j - i, "lines")

pos = next(i for i, l in enumerate(cur) if re.match(r"^(async\s+)?function\s+App\b", l))

with open(r"static\index_fixed2.html", "w", encoding="utf-8", newline="") as f:
    f.writelines(cur[:pos] + added + cur[pos:])