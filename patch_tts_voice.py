from pathlib import Path
import shutil

file = Path("static/index.html")
lines = file.read_text(encoding="utf-8").splitlines(keepends=True)

start = [i for i, line in enumerate(lines) if line.strip() == "const speak=text=>{"]
if len(start) != 1:
    raise SystemExit(f"STOP: Expected 1 exact function start, found {len(start)}")

a = start[0]

end = None
for i in range(a + 1, min(a + 20, len(lines))):
    if lines[i].strip() == "};":
        end = i
        break

if end is None:
    raise SystemExit("STOP: Function ending not found. No changes made.")

if "speechSynthesis" not in "".join(lines[a:end+1]):
    raise SystemExit("STOP: Not the Read Aloud function. No changes made.")

new_function = """  const speak=text=>{
   if(!('speechSynthesis' in window)){setStatus('Read aloud is not supported in this browser.');return;}
   if(speaking){window.speechSynthesis.cancel();setSpeaking(false);return;}

   const localeMap={mr:'mr-IN',hi:'hi-IN',en:'en-IN',kn:'kn-IN',ur:'ur-IN',gu:'gu-IN',ta:'ta-IN',te:'te-IN',bn:'bn-IN',pa:'pa-IN'};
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
   window.speechSynthesis.speak(u);
  };
"""

backup = file.with_name("index.html.before_specific_tts_voice.bak")
shutil.copy2(file, backup)

lines[a:end+1] = [new_function]
file.write_text("".join(lines), encoding="utf-8")

print("SUCCESS: Read Aloud voice selection updated.")
print("Backup:", backup)