from pathlib import Path
import shutil

p = Path("static/index.html")
s = p.read_text(encoding="utf-8")

# Backup first
backup = Path("static/index.html.before_approve_whatsapp.bak")
shutil.copy2(p, backup)

old_wa = """  const wa = m => { if (m.phone.startsWith('90000') && !confirm(t.fake)) return; window.open('https://wa.me/91' + m.phone.slice(-10) + '?text=' + encodeURIComponent(m.message), '_blank'); };"""

new_wa = r"""  const wa = m => { if (m.phone.startsWith('90000') && !confirm(t.fake)) return; window.open('https://wa.me/91' + m.phone.slice(-10) + '?text=' + encodeURIComponent(m.message), '_blank'); };
  const approveAndWa = m => {
    if ((m.phone || '').startsWith('90000') && !confirm(t.fake)) return;
    const waWindow = window.open('about:blank', '_blank');
    post('/api/approve', {id: m.id}).then(r => {
      if (r.status === 'approved_scheduled') {
        setOk(o => ({...o, [m.id]: 1}));
        const phone = String(m.phone || '').replace(/\D/g, '').slice(-10);
        if (!phone) {
          if (waWindow) waWindow.close();
          alert('Client phone number is missing.');
          return;
        }
        const url = 'https://wa.me/91' + phone + '?text=' + encodeURIComponent(m.message);
        if (waWindow) waWindow.location.href = url;
        else window.open(url, '_blank');
      } else {
        if (waWindow) waWindow.close();
        alert('Approval failed: ' + (r.reason || r.status || 'Please try again.'));
      }
    }).catch(() => {
      if (waWindow) waWindow.close();
      alert('Approval failed. Please try again.');
    });
  };"""

old_button = """<button onClick=${() => approve(m.id)} class="dv rounded-lg bg-blue-600 text-white text-sm font-semibold px-4 h-10">${ok[m.id] ? t.done : t.ok}</button>"""
new_button = """<button onClick=${() => approveAndWa(m)} class="dv rounded-lg bg-emerald-600 text-white text-sm font-semibold px-4 h-10">Approve &amp; Send on WhatsApp</button>"""

old_wa_button = None
old_limit = "q.slice(0, 6).map"
old_tail = """${t.none}</p>`}<//></div></div></div>`;"""
new_tail = """${t.none}</p>`}</div><//></div></div></div>`;"""

checks = [
    (old_wa, new_wa, "WhatsApp handler"),
    (old_button, new_button, "Approval button"),

    (old_limit, "q.map", "Queue item limit"),
    (old_tail, new_tail, "Queue scrollbar closing")
]

for old, new, label in checks:
    count = s.count(old)
    if count != 1:
        print(f"STOP: {label} matched {count} times. No changes saved.")
        print("Backup:", backup)
        raise SystemExit(1)
    s = s.replace(old, new, 1)

marker = """<${Card} title=${t.queue} right=${html`<span class="dv text-xs text-slate-500">${q.length} ${t.wait}</span>`}>"""
replacement = marker + """<div class="max-h-[420px] overflow-y-auto pr-2">"""

if s.count(marker) != 1:
    print("STOP: Queue container marker not unique. No changes saved.")
    raise SystemExit(1)

s = s.replace(marker, replacement, 1)
p.write_text(s, encoding="utf-8")

print("SUCCESS: Work approval flow updated.")
print("Backup:", backup)
print("Queue: all pending messages + vertical scrollbar.")
print("Action: Approve & Send on WhatsApp.")