
from pathlib import Path

p = Path("static/index.html")
s = p.read_text(encoding="utf-8")

old_j = "const J = (u, o) => fetch(u, o).then(r => { if (r.status === 401) location.reload(); return r.json(); });"
new_j = "const J = (u, o) => fetch(u, {...(o || {}), ...((!o || !o.method || o.method.toUpperCase() === 'GET') ? {cache: 'no-store'} : {})}).then(r => { if (r.status === 401) location.reload(); return r.json(); });"

old_note = '<p class="dv text-[11px] text-slate-500">Approval queue मध्ये जाईल. WhatsApp/SMS आपोआप पाठवले जात नाही.</p>'
old_message = "${m.role==='assistant'?html`<button type=\"button\" onClick=${()=>speak(m.content)} class=\"block text-[11px] text-blue-700 mt-2\">${speaking?'⏹ Stop reading':'🔊 Read aloud'}</button>`:''}"

new_message = "${m.role==='assistant'?html`<div class=\"flex items-center gap-3 mt-2\"><button type=\"button\" onClick=${()=>navigator.clipboard.writeText(String(m.content||'')).then(()=>setStatus('Copied to clipboard.')).catch(()=>setStatus('Copy failed. Please copy manually.'))} class=\"text-[11px] text-blue-700\">📋 Copy</button><button type=\"button\" onClick=${()=>speak(m.content)} class=\"text-[11px] text-blue-700\">${speaking?'⏹ Stop reading':'🔊 Read aloud'}</button></div>`:''}"

checks = [
    (old_j, new_j, "API GET cache"),
    (old_note, "", "Work note"),
    (old_message, new_message, "Chat Copy button"),
]

for old, new, label in checks:
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"STOP: {label}: expected 1 match, found {count}. No changes saved.")
    s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("SUCCESS: All 3 changes applied.")
