from pathlib import Path

p = Path("static/index.html")
s = p.read_text(encoding="utf-8")

old = """   const localeMap={mr:'mr-IN',hi:'hi-IN',en:'en-IN',kn:'kn-IN',ur:'ur-IN',gu:'gu-IN',ta:'ta-IN',te:'te-IN',bn:'bn-IN',pa:'pa-IN'};
   const targetLocale=localeMap[lang]||'mr-IN';
   const voices=window.speechSynthesis.getVoices();
   const voice=voices.find(v=>v.lang.toLowerCase()===targetLocale.toLowerCase());

   if(!voice){setStatus('No voice available for '+targetLocale);return;}

   window.speechSynthesis.cancel();
   const u=new SpeechSynthesisUtterance(text);
   u.lang=targetLocale;
   u.voice=voice;
   u.onstart=()=>setSpeaking(true);
   u.onend=()=>setSpeaking(false);
   u.onerror=()=>setSpeaking(false);
   window.speechSynthesis.speak(u);"""

new = """   const localeMap={mr:'mr-IN',hi:'hi-IN',en:'en-IN',kn:'kn-IN',ur:'ur-IN',gu:'gu-IN',ta:'ta-IN',te:'te-IN',bn:'bn-IN',pa:'pa-IN'};
   const targetLocale=localeMap[lang]||'mr-IN';

   window.speechSynthesis.cancel();

   const speakWithVoice=(attempt=0)=>{
    const voices=window.speechSynthesis.getVoices();
    const voice=voices.find(v=>v.lang.toLowerCase()===targetLocale.toLowerCase());

    if(!voice){
     if(attempt<15){
      setTimeout(()=>speakWithVoice(attempt+1),200);
     }else{
      setStatus('No voice available for '+targetLocale);
     }
     return;
    }

    const u=new SpeechSynthesisUtterance(text);
    u.lang=targetLocale;
    u.voice=voice;
    u.onstart=()=>setSpeaking(true);
    u.onend=()=>setSpeaking(false);
    u.onerror=()=>setSpeaking(false);
    window.speechSynthesis.speak(u);
   };

   speakWithVoice();"""

if s.count(old) != 1:
    print("STOP: Expected exactly 1 matching Read Aloud block. No changes made.")
    print("Matches:", s.count(old))
    raise SystemExit(1)

backup = p.with_name("index.html.before_tts_wait.bak")
backup.write_text(s, encoding="utf-8")
p.write_text(s.replace(old, new), encoding="utf-8")

print("SUCCESS: Read Aloud now waits for voices to load.")
print("Backup:", backup)