from pathlib import Path

p = Path("static/index.html")
src = p.read_text(encoding="utf-8")

anchor = "function Safety({t, A}) {"
if src.count(anchor) != 1:
    raise SystemExit("STOP: Safety page anchor not unique. No changes made.")

ui = r'''
function ClientHub({lang}) {
  const words = {
    en: {title:"Client Hub",add:"Add New Client",find:"Find Existing Client",details:"Client Details",edit:"Edit Client",name:"Full Name",phone:"Mobile Number",language:"Preferred Language",type:"Product Type",product:"Product Name",amount:"Amount (₹)",date:"Renewal Date",days:"Days Since Last Contact",consent:"Client has explicitly given consent",save:"Save Client",update:"Update Client",search:"Search by name, mobile or Client ID",findBtn:"Search",newBtn:"New Client",loading:"Loading...",created:"Client added successfully",updated:"Client updated successfully",noResults:"No matching clients found",choose:"Select a client to view details",yes:"Consent Yes",no:"Consent No"},
    mr: {title:"क्लायंट हब",add:"नवीन क्लायंट जोडा",find:"विद्यमान क्लायंट शोधा",details:"क्लायंटची माहिती",edit:"क्लायंट संपादित करा",name:"पूर्ण नाव",phone:"मोबाईल नंबर",language:"पसंतीची भाषा",type:"प्रॉडक्ट प्रकार",product:"प्रॉडक्टचे नाव",amount:"रक्कम (₹)",date:"रिन्यूअल तारीख",days:"शेवटच्या संपर्कापासून दिवस",consent:"क्लायंटने स्पष्ट संमती दिली आहे",save:"क्लायंट सेव्ह करा",update:"माहिती अपडेट करा",search:"नाव, मोबाईल किंवा Client ID ने शोधा",findBtn:"शोधा",newBtn:"नवीन क्लायंट",loading:"लोड होत आहे...",created:"क्लायंट यशस्वीपणे जोडला",updated:"क्लायंटची माहिती अपडेट झाली",noResults:"क्लायंट सापडला नाही",choose:"माहिती पाहण्यासाठी क्लायंट निवडा",yes:"संमती होय",no:"संमती नाही"},
    hi: {title:"क्लाइंट हब",add:"नया क्लाइंट जोड़ें",find:"मौजूदा क्लाइंट खोजें",details:"क्लाइंट विवरण",edit:"क्लाइंट संपादित करें",name:"पूरा नाम",phone:"मोबाइल नंबर",language:"पसंदीदा भाषा",type:"प्रोडक्ट प्रकार",product:"प्रोडक्ट का नाम",amount:"राशि (₹)",date:"रिन्यूअल तारीख",days:"आखिरी संपर्क से दिन",consent:"क्लाइंट ने स्पष्ट सहमति दी है",save:"क्लाइंट सेव करें",update:"जानकारी अपडेट करें",search:"नाम, मोबाइल या Client ID से खोजें",findBtn:"खोजें",newBtn:"नया क्लाइंट",loading:"लोड हो रहा है...",created:"क्लाइंट सफलतापूर्वक जोड़ा गया",updated:"क्लाइंट अपडेट हुआ",noResults:"कोई क्लाइंट नहीं मिला",choose:"विवरण देखने के लिए क्लाइंट चुनें",yes:"सहमति हाँ",no:"सहमति नहीं"}
  };
  const w = words[lang] || words.en;
  const blank = {name:"",phone:"",language:lang || "mr",product_type:"SIP",product_name:"",amount:"",renewal_date:"",last_contacted_days_ago:"30",consent:false};
  const [form,setForm] = useState(blank);
  const [query,setQuery] = useState("");
  const [matches,setMatches] = useState([]);
  const [selected,setSelected] = useState(null);
  const [editing,setEditing] = useState(false);
  const [note,setNote] = useState("");
  const [busy,setBusy] = useState(false);

  const field = (key,value) => setForm(old => ({...old,[key]:value}));
  const loadClient = id => {
    setBusy(true); setNote("");
    J('/api/client-hub/'+id).then(d => {
      if (d.error) { setNote(d.error); return; }
      setSelected(d);
      setForm({
        name:d.name || "", phone:d.phone || "", language:d.language || "mr",
        product_type:d.product_type || "SIP", product_name:d.product_name || "",
        amount:String(d.amount ?? ""), renewal_date:d.renewal_date || "",
        last_contacted_days_ago:String(d.last_contacted_days_ago ?? 30),
        consent:!!d.consent
      });
      setEditing(false);
    }).catch(() => setNote("Could not load client details"))
      .finally(() => setBusy(false));
  };
  const searchClients = () => {
    if (!query.trim()) { setMatches([]); setNote("Enter a name, mobile number or Client ID"); return; }
    setBusy(true); setNote("");
    J('/api/client-hub/search?q='+encodeURIComponent(query.trim()))
      .then(d => { setMatches(Array.isArray(d)?d:[]); if (!d.length) setNote(w.noResults); })
      .catch(() => setNote("Search failed"))
      .finally(() => setBusy(false));
  };
  const resetForm = () => {
    setForm({...blank,language:lang || "mr"});
    setSelected(null); setEditing(false); setNote("");
  };
  const saveClient = isEdit => {
    if (!form.name.trim() || !form.phone.trim() || !form.renewal_date || !form.product_type) {
      setNote("Please complete name, mobile, product type and renewal date"); return;
    }
    setBusy(true); setNote("");
    const payload = {...form, amount:Number(form.amount || 0), last_contacted_days_ago:Number(form.last_contacted_days_ago || 0)};
    const request = isEdit
      ? J('/api/client-hub/'+selected.id,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})
      : post('/api/client-hub',payload);
    request.then(d => {
      if (d.error) { setNote(d.error); return; }
      setNote(isEdit ? w.updated : w.created);
      if (isEdit) loadClient(selected.id);
      else {
        const newId=d.client_id;
        setForm({...blank,language:lang || "mr"});
        setSelected(null); setEditing(false);
        setQuery(String(newId)); 
        J('/api/client-hub/search?q='+encodeURIComponent(String(newId))).then(setMatches);
      }
    }).catch(() => setNote("Could not save client"))
      .finally(() => setBusy(false));
  };

  const inputClass = "dv w-full h-11 px-3 border border-slate-300 rounded-xl bg-white text-slate-800";
  const labelClass = "dv block text-sm font-semibold text-slate-700 mb-1";
  const formFields = html`
    <div class="grid sm:grid-cols-2 gap-3">
      <label><span class=${labelClass}>${w.name} *</span><input class=${inputClass} value=${form.name} onInput=${e=>field('name',e.target.value)} /></label>
      <label><span class=${labelClass}>${w.phone} *</span><input class=${inputClass} type="tel" maxlength="15" value=${form.phone} onInput=${e=>field('phone',e.target.value)} /></label>
      <label><span class=${labelClass}>${w.language}</span><select class=${inputClass} value=${form.language} onChange=${e=>field('language',e.target.value)}>
        <option value="mr">मराठी</option><option value="hi">हिन्दी</option><option value="en">English</option><option value="kn">ಕನ್ನಡ</option><option value="ur">اردو</option><option value="gu">ગુજરાતી</option><option value="ta">தமிழ்</option><option value="te">తెలుగు</option><option value="bn">বাংলা</option><option value="pa">ਪੰਜਾਬੀ</option>
      </select></label>
      <label><span class=${labelClass}>${w.type} *</span><select class=${inputClass} value=${form.product_type} onChange=${e=>field('product_type',e.target.value)}>
        <option value="SIP">SIP</option><option value="Insurance">Insurance</option><option value="Other">Other</option>
      </select></label>
      <label><span class=${labelClass}>${w.product}</span><input class=${inputClass} value=${form.product_name} onInput=${e=>field('product_name',e.target.value)} /></label>
      <label><span class=${labelClass}>${w.amount}</span><input class=${inputClass} type="number" min="0" value=${form.amount} onInput=${e=>field('amount',e.target.value)} /></label>
      <label><span class=${labelClass}>${w.date} *</span><input class=${inputClass} type="date" value=${form.renewal_date} onInput=${e=>field('renewal_date',e.target.value)} /></label>
      <label><span class=${labelClass}>${w.days}</span><input class=${inputClass} type="number" min="0" value=${form.last_contacted_days_ago} onInput=${e=>field('last_contacted_days_ago',e.target.value)} /></label>
    </div>
    <label class="flex items-center gap-3 mt-4 p-3 rounded-xl bg-slate-50 border border-slate-200">
      <input type="checkbox" checked=${form.consent} onChange=${e=>field('consent',e.target.checked)} />
      <span class="dv text-sm font-semibold text-slate-700">${w.consent}</span>
    </label>
    <p class="dv text-xs text-slate-500 mt-2">Consent is not assumed. Keep unchecked unless the client has explicitly agreed.</p>
  `;

  return html`<div class="space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <h2 class="dv text-2xl font-bold text-[#102A56]">🧑‍🤝‍🧑 ${w.title}</h2>
      <button onClick=${resetForm} class="dv h-10 px-4 rounded-xl bg-[#102A56] text-white font-semibold">${w.newBtn}</button>
    </div>
    ${note && html`<div class="dv p-3 rounded-xl border border-blue-200 bg-blue-50 text-blue-800 text-sm">${note}</div>`}
    <section class="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
      <h3 class="dv text-lg font-bold text-[#102A56] mb-3">🔎 ${w.find}</h3>
      <div class="flex flex-wrap gap-2">
        <input class=${inputClass+" flex-1 min-w-[220px]"} placeholder=${w.search} value=${query} onInput=${e=>setQuery(e.target.value)} onKeyDown=${e=>{if(e.key==='Enter')searchClients();}} />
        <button onClick=${searchClients} disabled=${busy} class="dv px-5 h-11 rounded-xl bg-blue-600 text-white font-semibold">${w.findBtn}</button>
      </div>
      ${matches.length>0 && html`<div class="mt-3 divide-y divide-slate-100 border border-slate-200 rounded-xl overflow-hidden">
        ${matches.map(r=>html`<button onClick=${()=>loadClient(r.id)} class="dv w-full text-left p-3 hover:bg-blue-50 flex flex-wrap justify-between gap-2">
          <span><b>${r.name}</b><span class="block text-xs text-slate-500">${r.phone} · ID: ${r.id}</span></span>
          <span class="text-sm text-slate-600">${r.product_type || ''} · ₹${r.amount ?? 0}</span>
        </button>`)}
      </div>`}
    </section>
    <div class="grid lg:grid-cols-2 gap-4">
      <section class="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
        <h3 class="dv text-lg font-bold text-[#102A56] mb-4">＋ ${w.add}</h3>
        ${formFields}
        <button onClick=${()=>saveClient(false)} disabled=${busy} class="dv mt-4 w-full h-11 rounded-xl bg-blue-600 text-white font-bold disabled:opacity-50">${busy?w.loading:w.save}</button>
      </section>
      <section class="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
        <h3 class="dv text-lg font-bold text-[#102A56] mb-4">📋 ${w.details}</h3>
        ${selected ? html`
          <div class="dv mb-3 p-3 rounded-xl bg-slate-50 border border-slate-200">
            <div class="font-bold text-[#102A56]">${selected.name}</div>
            <div class="text-xs text-slate-500">Client ID: ${selected.id} · ${selected.phone}</div>
            <div class="text-sm mt-2">${selected.product_type} · ${selected.product_name || ''} · ₹${selected.amount}</div>
            <div class="text-sm mt-1">${w.date}: ${selected.renewal_date}</div>
            <div class="mt-2"><${Chip} c=${selected.consent?'g':'r'}>${selected.consent?w.yes:w.no}<//></div>
          </div>
          ${editing ? html`
            ${formFields}
            <button onClick=${()=>saveClient(true)} disabled=${busy} class="dv mt-4 w-full h-11 rounded-xl bg-blue-600 text-white font-bold">${busy?w.loading:w.update}</button>
            <button onClick=${()=>setEditing(false)} class="dv mt-2 w-full h-10 rounded-xl border border-slate-300 font-semibold">Cancel</button>
          ` : html`<button onClick=${()=>setEditing(true)} class="dv w-full h-11 rounded-xl bg-[#102A56] text-white font-bold">${w.edit}</button>`}
        ` : html`<p class="dv text-sm text-slate-500">${w.choose}</p>`}
      </section>
    </div>
  </div>`;
}

'''

src = src.replace(anchor, ui + anchor)

nav_anchor = " ['⚙️','Settings']"
if src.count(nav_anchor) != 1:
    raise SystemExit("STOP: Sidebar anchor not unique. UI function added only in memory; file unchanged.")
src = src.replace(nav_anchor, nav_anchor + ",\n ['🧑‍🤝‍🧑','Client Hub']")

page_anchor = """ :html`<${SettingsPage}
    me=${me}"""
if src.count(page_anchor) != 1:
    raise SystemExit("STOP: Page mapping anchor not unique. No changes saved.")
src = src.replace(
    page_anchor,
    """  :tab===6?html`<${SettingsPage}
    me=${me}""",
    1
)

settings_end = """    setTheme=${setTheme}
  />`;"""
if src.count(settings_end) != 1:
    raise SystemExit("STOP: Settings page end anchor not unique. No changes saved.")
src = src.replace(
    settings_end,
    """     setTheme=${setTheme}
  />`
   :html`<${ClientHub} lang=${lang}/>`;""",
    1
)

p.write_text(src, encoding="utf-8")
print("SUCCESS: Client Hub UI and sidebar navigation added.")
