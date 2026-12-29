
from pathlib import Path

app = Path("app.py")
html_file = Path("static/index.html")

s = app.read_text(encoding="utf-8")
h = html_file.read_text(encoding="utf-8")

# Report labels: add translation identifiers
report_replacements = {
    '<html lang="en">': '<html lang="en" id="report-document">',
    '<h1>Compliance & Activity Report</h1>':
        '<h1 data-i18n="title">Compliance & Activity Report</h1>',
    '<p class="subtitle">Account activity and message approval summary</p>':
        '<p class="subtitle" data-i18n="subtitle">Account activity and message approval summary</p>',
    '<strong>Account:</strong>':
        '<strong data-i18n="account">Account:</strong>',
    '<strong>Report date:</strong>':
        '<strong data-i18n="reportDate">Report date:</strong>',
    '<strong>Report type:</strong>':
        '<strong data-i18n="reportType">Report type:</strong>',
    'Account-wise</span>':
        '<span data-i18n="accountWise">Account-wise</span></span>',
    'Print / Save as PDF</button>':
        '<span data-i18n="print">Print / Save as PDF</span></button>',
    '<div class="stat-label">Total Messages</div>':
        '<div class="stat-label" data-i18n="total">Total Messages</div>',
    '<div class="stat-label">Approved / Scheduled</div>':
        '<div class="stat-label" data-i18n="approved">Approved / Scheduled</div>',
    '<div class="stat-label">Pending Approval</div>':
        '<div class="stat-label" data-i18n="pending">Pending Approval</div>',
    '<h2 class="section-title">Message Activity</h2>':
        '<h2 class="section-title" data-i18n="activity">Message Activity</h2>',
    '<th>Client Name</th>':
        '<th data-i18n="client">Client Name</th>',
    '<th>Message</th>':
        '<th data-i18n="message">Message</th>',
    '<th>Scheduled Date</th>':
        '<th data-i18n="scheduled">Scheduled Date</th>',
    '<th>Status</th>':
        '<th data-i18n="status">Status</th>',
    'This report is for record-keeping. Financial decisions require a qualified professional.':
        '<span data-i18n="disclaimer">This report is for record-keeping. Financial decisions require a qualified professional.</span>',
}

for old, new in report_replacements.items():
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"STOP: Report text not found exactly once: {old} (found {count})")
    s = s.replace(old, new, 1)

# Add the independent report translation script
script_tag = '<script src="/static/report_translations.js"></script>\n</body>'
if s.count('</body>') != 1:
    raise SystemExit("STOP: Could not identify report body ending.")
s = s.replace('</body>', script_tag, 1)

# Follow-up Tasks list: vertical + horizontal scrolling
old_scroll = '<div class="overflow-x-auto"><table class="w-full text-sm min-w-[650px]">'
new_scroll = '<div class="max-h-[420px] overflow-y-auto overflow-x-auto"><table class="w-full text-sm min-w-[650px]">'
if h.count(old_scroll) != 1:
    raise SystemExit("STOP: Follow-up task list wrapper not found exactly once.")
h = h.replace(old_scroll, new_scroll, 1)

# Sticky table headings while scrolling
old_head = '<thead class="bg-slate-50 text-slate-600">'
new_head = '<thead class="sticky top-0 z-10 bg-slate-50 text-slate-600">'
if h.count(old_head) < 1:
    raise SystemExit("STOP: Follow-up table heading not found.")
h = h.replace(old_head, new_head, 1)

js = r"""
(() => {
  const lang = localStorage.getItem('niveshLang') || 'mr';
  const T = {
    en: {
      title:"Compliance & Activity Report", subtitle:"Account activity and message approval summary",
      account:"Account:", reportDate:"Report date:", reportType:"Report type:", accountWise:"Account-wise",
      print:"Print / Save as PDF", total:"Total Messages", approved:"Approved / Scheduled",
      pending:"Pending Approval", activity:"Message Activity", client:"Client Name",
      message:"Message", scheduled:"Scheduled Date", status:"Status",
      disclaimer:"This report is for record-keeping. Financial decisions require a qualified professional.",
      approvedStatus:"Approved / Scheduled", pendingStatus:"Pending Approval", rejected:"Rejected"
    },
    mr: {
      title:"अनुपालन आणि कामकाज अहवाल", subtitle:"खाते कामकाज आणि संदेश मंजुरीचा सारांश",
      account:"खाते:", reportDate:"अहवाल दिनांक:", reportType:"अहवाल प्रकार:", accountWise:"खात्यानुसार",
      print:"प्रिंट / PDF म्हणून जतन करा", total:"एकूण संदेश", approved:"मंजूर / नियोजित",
      pending:"मंजुरी प्रलंबित", activity:"संदेश कामकाज", client:"ग्राहकाचे नाव",
      message:"संदेश", scheduled:"नियोजित तारीख", status:"स्थिती",
      disclaimer:"हा अहवाल नोंदीसाठी आहे. आर्थिक निर्णयांसाठी पात्र तज्ज्ञांचा सल्ला घ्या.",
      approvedStatus:"मंजूर / नियोजित", pendingStatus:"मंजुरी प्रलंबित", rejected:"नाकारले"
    },
    hi: {
      title:"अनुपालन और गतिविधि रिपोर्ट", subtitle:"खाता गतिविधि और संदेश अनुमोदन का सारांश",
      account:"खाता:", reportDate:"रिपोर्ट दिनांक:", reportType:"रिपोर्ट प्रकार:", accountWise:"खाता-वार",
      print:"प्रिंट / PDF के रूप में सहेजें", total:"कुल संदेश", approved:"स्वीकृत / निर्धारित",
      pending:"अनुमोदन लंबित", activity:"संदेश गतिविधि", client:"ग्राहक का नाम",
      message:"संदेश", scheduled:"निर्धारित तिथि", status:"स्थिति",
      disclaimer:"यह रिपोर्ट रिकॉर्ड के लिए है। वित्तीय निर्णयों के लिए योग्य विशेषज्ञ से सलाह लें।",
      approvedStatus:"स्वीकृत / निर्धारित", pendingStatus:"अनुमोदन लंबित", rejected:"अस्वीकृत"
    },
    kn: {
      title:"ಅನುಸರಣೆ ಮತ್ತು ಚಟುವಟಿಕೆ ವರದಿ", subtitle:"ಖಾತೆ ಚಟುವಟಿಕೆ ಮತ್ತು ಸಂದೇಶ ಅನುಮೋದನೆಯ ಸಾರಾಂಶ",
      account:"ಖಾತೆ:", reportDate:"ವರದಿ ದಿನಾಂಕ:", reportType:"ವರದಿ ಪ್ರಕಾರ:", accountWise:"ಖಾತೆ ಪ್ರಕಾರ",
      print:"ಮುದ್ರಿಸಿ / PDF ಆಗಿ ಉಳಿಸಿ", total:"ಒಟ್ಟು ಸಂದೇಶಗಳು", approved:"ಅನುಮೋದಿತ / ನಿಗದಿತ",
      pending:"ಅನುಮೋದನೆ ಬಾಕಿ", activity:"ಸಂದೇಶ ಚಟುವಟಿಕೆ", client:"ಗ್ರಾಹಕರ ಹೆಸರು",
      message:"ಸಂದೇಶ", scheduled:"ನಿಗದಿತ ದಿನಾಂಕ", status:"ಸ್ಥಿತಿ",
      disclaimer:"ಈ ವರದಿ ದಾಖಲೆಗಾಗಿ ಮಾತ್ರ. ಹಣಕಾಸು ನಿರ್ಧಾರಗಳಿಗೆ ಅರ್ಹ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
      approvedStatus:"ಅನುಮೋದಿತ / ನಿಗದಿತ", pendingStatus:"ಅನುಮೋದನೆ ಬಾಕಿ", rejected:"ತಿರಸ್ಕರಿಸಲಾಗಿದೆ"
    },
    ur: {
      title:"تعمیل اور سرگرمی کی رپورٹ", subtitle:"اکاؤنٹ کی سرگرمی اور پیغام کی منظوری کا خلاصہ",
      account:"اکاؤنٹ:", reportDate:"رپورٹ کی تاریخ:", reportType:"رپورٹ کی قسم:", accountWise:"اکاؤنٹ کے مطابق",
      print:"پرنٹ / PDF محفوظ کریں", total:"کل پیغامات", approved:"منظور شدہ / شیڈول",
      pending:"منظوری زیر التوا", activity:"پیغام کی سرگرمی", client:"کلائنٹ کا نام",
      message:"پیغام", scheduled:"طے شدہ تاریخ", status:"حیثیت",
      disclaimer:"یہ رپورٹ ریکارڈ کے لیے ہے۔ مالی فیصلوں کے لیے اہل ماہر سے مشورہ کریں۔",
      approvedStatus:"منظور شدہ / شیڈول", pendingStatus:"منظوری زیر التوا", rejected:"مسترد"
    },
    gu: {
      title:"અનુપાલન અને પ્રવૃત્તિ અહેવાલ", subtitle:"ખાતા પ્રવૃત્તિ અને સંદેશ મંજૂરીનો સારાંશ",
      account:"ખાતું:", reportDate:"અહેવાલ તારીખ:", reportType:"અહેવાલ પ્રકાર:", accountWise:"ખાતા મુજબ",
      print:"પ્રિન્ટ / PDF તરીકે સાચવો", total:"કુલ સંદેશા", approved:"મંજૂર / શેડ્યૂલ",
      pending:"મંજૂરી બાકી", activity:"સંદેશ પ્રવૃત્તિ", client:"ગ્રાહકનું નામ",
      message:"સંદેશ", scheduled:"નિયત તારીખ", status:"સ્થિતિ",
      disclaimer:"આ અહેવાલ નોંધ માટે છે. નાણાકીય નિર્ણયો માટે લાયક નિષ્ણાતની સલાહ લો.",
      approvedStatus:"મંજૂર / શેડ્યૂલ", pendingStatus:"મંજૂરી બાકી", rejected:"નકારેલ"
    },
    ta: {
      title:"இணக்கம் மற்றும் செயல்பாட்டு அறிக்கை", subtitle:"கணக்கு செயல்பாடு மற்றும் செய்தி ஒப்புதல் சுருக்கம்",
      account:"கணக்கு:", reportDate:"அறிக்கை தேதி:", reportType:"அறிக்கை வகை:", accountWise:"கணக்கு வாரியாக",
      print:"அச்சிடு / PDF ஆக சேமி", total:"மொத்த செய்திகள்", approved:"அங்கீகரிக்கப்பட்டது / திட்டமிடப்பட்டது",
      pending:"ஒப்புதல் நிலுவையில்", activity:"செய்தி செயல்பாடு", client:"வாடிக்கையாளர் பெயர்",
      message:"செய்தி", scheduled:"திட்டமிட்ட தேதி", status:"நிலை",
      disclaimer:"இந்த அறிக்கை பதிவுக்காக மட்டுமே. நிதி முடிவுகளுக்கு தகுதியான நிபுணரை அணுகவும்.",
      approvedStatus:"அங்கீகரிக்கப்பட்டது / திட்டமிடப்பட்டது", pendingStatus:"ஒப்புதல் நிலுவையில்", rejected:"நிராகரிக்கப்பட்டது"
    },
    te: {
      title:"అనుసరణ మరియు కార్యకలాపాల నివేదిక", subtitle:"ఖాతా కార్యకలాపాలు మరియు సందేశ ఆమోదం సారాంశం",
      account:"ఖాతా:", reportDate:"నివేదిక తేదీ:", reportType:"నివేదిక రకం:", accountWise:"ఖాతా వారీగా",
      print:"ప్రింట్ / PDFగా సేవ్ చేయండి", total:"మొత్తం సందేశాలు", approved:"ఆమోదించబడింది / షెడ్యూల్ చేయబడింది",
      pending:"ఆమోదం పెండింగ్‌లో ఉంది", activity:"సందేశ కార్యకలాపాలు", client:"క్లయింట్ పేరు",
      message:"సందేశం", scheduled:"షెడ్యూల్ తేదీ", status:"స్థితి",
      disclaimer:"ఈ నివేదిక రికార్డుల కోసం మాత్రమే. ఆర్థిక నిర్ణయాలకు అర్హత కలిగిన నిపుణుడిని సంప్రదించండి.",
      approvedStatus:"ఆమోదించబడింది / షెడ్యూల్ చేయబడింది", pendingStatus:"ఆమోదం పెండింగ్‌లో ఉంది", rejected:"తిరస్కరించబడింది"
    },
    bn: {
      title:"সম্মতি ও কার্যকলাপ প্রতিবেদন", subtitle:"অ্যাকাউন্ট কার্যকলাপ এবং বার্তা অনুমোদনের সারাংশ",
      account:"অ্যাকাউন্ট:", reportDate:"প্রতিবেদনের তারিখ:", reportType:"প্রতিবেদনের ধরন:", accountWise:"অ্যাকাউন্ট অনুযায়ী",
      print:"প্রিন্ট / PDF হিসেবে সংরক্ষণ", total:"মোট বার্তা", approved:"অনুমোদিত / নির্ধারিত",
      pending:"অনুমোদনের অপেক্ষায়", activity:"বার্তার কার্যকলাপ", client:"গ্রাহকের নাম",
      message:"বার্তা", scheduled:"নির্ধারিত তারিখ", status:"অবস্থা",
      disclaimer:"এই প্রতিবেদনটি রেকর্ডের জন্য। আর্থিক সিদ্ধান্তের জন্য যোগ্য বিশেষজ্ঞের পরামর্শ নিন।",
      approvedStatus:"অনুমোদিত / নির্ধারিত", pendingStatus:"অনুমোদনের অপেক্ষায়", rejected:"প্রত্যাখ্যাত"
    },
    pa: {
      title:"ਪਾਲਣਾ ਅਤੇ ਗਤੀਵਿਧੀ ਰਿਪੋਰਟ", subtitle:"ਖਾਤੇ ਦੀ ਗਤੀਵਿਧੀ ਅਤੇ ਸੁਨੇਹਾ ਮਨਜ਼ੂਰੀ ਦਾ ਸਾਰ",
      account:"ਖਾਤਾ:", reportDate:"ਰਿਪੋਰਟ ਮਿਤੀ:", reportType:"ਰਿਪੋਰਟ ਕਿਸਮ:", accountWise:"ਖਾਤੇ ਅਨੁਸਾਰ",
      print:"ਪ੍ਰਿੰਟ / PDF ਵਜੋਂ ਸੇਵ ਕਰੋ", total:"ਕੁੱਲ ਸੁਨੇਹੇ", approved:"ਮਨਜ਼ੂਰ / ਨਿਯਤ",
      pending:"ਮਨਜ਼ੂਰੀ ਬਕਾਇਆ", activity:"ਸੁਨੇਹਾ ਗਤੀਵਿਧੀ", client:"ਗਾਹਕ ਦਾ ਨਾਮ",
      message:"ਸੁਨੇਹਾ", scheduled:"ਨਿਯਤ ਮਿਤੀ", status:"ਸਥਿਤੀ",
      disclaimer:"ਇਹ ਰਿਪੋਰਟ ਰਿਕਾਰਡ ਲਈ ਹੈ। ਵਿੱਤੀ ਫੈਸਲਿਆਂ ਲਈ ਯੋਗ ਮਾਹਰ ਦੀ ਸਲਾਹ ਲਵੋ।",
      approvedStatus:"ਮਨਜ਼ੂਰ / ਨਿਯਤ", pendingStatus:"ਮਨਜ਼ੂਰੀ ਬਕਾਇਆ", rejected:"ਰੱਦ ਕੀਤਾ"
    }
  };

  const t = T[lang] || T.mr;
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === 'ur' ? 'rtl' : 'ltr';

  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (t[key]) el.textContent = t[key];
  });

  document.querySelectorAll('tbody tr td:last-child').forEach(el => {
    const value = el.textContent.trim();
    if (value === 'Approved / Scheduled') el.textContent = t.approvedStatus;
    else if (value === 'Pending Approval') el.textContent = t.pendingStatus;
    else if (value === 'Rejected') el.textContent = t.rejected;
  });
})();
"""

Path("static/report_translations.js").write_text(js, encoding="utf-8")
app.write_text(s, encoding="utf-8")
html_file.write_text(h, encoding="utf-8")

print("SUCCESS: Report language support added for all 10 dashboard languages.")
print("SUCCESS: Follow-up Tasks list now has a vertical scrollbar.")
print("Approval Queue and WhatsApp workflow were not changed.")
