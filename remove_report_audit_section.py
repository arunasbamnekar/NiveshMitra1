from pathlib import Path

p = Path("app.py")
s = p.read_text(encoding="utf-8")

old = '''    <section class="card">
        <h2 class="section-title">Compliance & Audit Activity</h2>
        <div class="activity-list">
            {ev}
        </div>
    </section>
'''

if old not in s:
    print("ERROR: Exact section not found. No changes made.")
else:
    s = s.replace(old, "", 1)
    p.write_text(s, encoding="utf-8")
    print("SUCCESS: Compliance & Audit Activity section removed.")
    print("PDF Print / Save as PDF and Message Activity preserved.")