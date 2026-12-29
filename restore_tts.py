
from pathlib import Path
import shutil

p = Path("static/index.html")
s = p.read_text(encoding="utf-8")

old_block = """const localeMap={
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

original = "const u=new SpeechSynthesisUtterance(text);u.lang=lang==='hi'?'hi-IN':lang==='en'?'en-IN':'mr-IN';"

if s.count(old_block) != 1:
    print("STOP: Expected TTS patch not found exactly once. No changes made.")
else:
    backup = Path("static/index.html.before_tts_restore.bak")
    shutil.copy2(p, backup)
    s = s.replace(old_block, original, 1)
    p.write_text(s, encoding="utf-8")
    print("SUCCESS: Original Read Aloud code restored.")
    print("Backup:", backup)
