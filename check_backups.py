from pathlib import Path
from tree_sitter import Language, Parser
import tree_sitter_javascript as tsjs
parser=Parser(Language(tsjs.language()))
files=["static/index.html","static/index.html.before_urdu_rtl.bak","static/index.html.before_header_dropdown_fix.bak","static/index.html.before_multilang.bak","static/index.html.before_txt_multilang.bak"]
for f in files:
    s=Path(f).read_text(encoding="utf-8")
    tree=parser.parse(s.encode("utf-8"))
    errors=[]; stack=[tree.root_node]; exec("while stack:\n n=stack.pop()\n if n.type=='ERROR' or n.is_missing: errors.append((n.type,n.start_point,n.end_point))\n stack.extend(n.children)")
    print(f"{f}: {len(errors)} errors - {errors[:8]}")
