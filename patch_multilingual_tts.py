
from pathlib import Path

p = Path("static/index.html")
s = p.read_text(encoding="utf-8")

old = "const u=new SpeechSynthesisUtterance(text);u.lang=lang==='hi'?'hi-IN':lang==='en'?'en-IN':'mr-IN';"

new = """const localeMap={
    mr:'mr-IN', hi:'hi-IN', en:'en-IN',
    kn:'kn-IN', ur:'ur-IN', gu:'gu-IN',
    ta:'ta-IN', te:'te-IN', bn:'bn-IN', pa:'pa-IN'
   };
   const targetLocale=localeMap[lang]||'mr-IN';
   const voices=window.speechSynthesis.getVoices();
   const voice=voices.find(v=>v.lang.toLowerCase()===targetLocale.toLowerCase())
     ||voices.find(v=>v.lang.toLowerCase().startsWith(targetLocale.split('-')[0].toLowerCase()+'-'))
     ||voices.find(v=>v.lang.toLowerCase()===targetLocale.split('-')[0].toLowerCase());

   if(!voice){
    setStatus('No installed text-to-speech voice found for '+targetLocale+'. Please install its language voice in Windows.');
    return;
   }

   const u=new SpeechSynthesisUtterance(text);
   u.lang=targetLocale;
   u.voice=voice;"""

count = s.count(old)

if count != 1:
    print(f"STOP: Expected exactly 1 match, found {count}. No changes made.")
else:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("SUCCESS: Multilingual TTS voice selection updated.")
    print("Languages: Marathi, Hindi, English, Kannada, Urdu, Gujarati, Tamil, Telugu, Bengali, Punjabi")
