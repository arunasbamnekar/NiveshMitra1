import re

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def names(text):
    return set(re.findall(r"\b(?:function|const|let)\s+([A-Za-z_$][\w$]*)", text))

cur = names(read(r"static\index.html"))

for p in [r"static\index.html.before_txt_multilang.bak",
          r"static\index.html.before_header_dropdown_fix.bak"]:
    print("\n", p)
    print("Gayab:", sorted(names(read(p)) - cur))

print()
for i, line in enumerate(read(r"static\index.html").splitlines(), 1):
    if "HomeDashboard" in line:
        print(i, line.strip()[:120])