
from pathlib import Path
import re
import sys

ours_path = Path("static/index.html")
team_path = Path(
    r"C:\Users\Admin\Downloads\NiveshMitra-backup"
    r"\NiveshMitra-backup\static\index.html"
)

if not ours_path.exists() or not team_path.exists():
    sys.exit("FAIL: Required index.html file not found.")

ours = ours_path.read_text(encoding="utf-8")
team = team_path.read_text(encoding="utf-8")

settings_match = re.search(
    r"function SettingsPage\(.*?\n(?=function App\(\) \{)",
    team,
    re.S
)
if not settings_match:
    sys.exit("FAIL: Team SettingsPage component not found.")

team_app_start = team.find("function App() {")
team_render = team.find(
    "render(html`<${App}/>",
    team_app_start
)
our_app_start = ours.find("function App() {")
our_render = ours.find(
    "render(html`<${App}/>",
    our_app_start
)

if min(team_app_start, team_render, our_app_start, our_render) < 0:
    sys.exit("FAIL: App boundaries could not be identified.")

settings = settings_match.group(0)
team_app = team[team_app_start:team_render].rstrip()

# Preserve the user's voice command state.
state_anchor = (
    "const [tab,setTab]=useState(0),[mode,setMode]=useState(''),"
    "[me,setMe]=useState(null),[authView,setAuthView]=useState('login');"
)
if state_anchor not in team_app:
    sys.exit("FAIL: Team App state anchor not found.")

team_app = team_app.replace(
    state_anchor,
    state_anchor + "\n const [voiceCommand,setVoiceCommand]=useState('');",
    1
)

# Switch Account must return to this project's Login screen.
team_app = team_app.replace(
    "setAuthView('welcome')",
    "setAuthView('login')"
)

# Keep the original AssistantSupport voice-command callback.
team_app = team_app.replace(
    "onRunCommand=${()=>setTab(0)}",
    "onRunCommand=${cmd=>{setVoiceCommand(cmd);setTab(0);}}"
)

# Keep the existing ChatAssistant and its voice command props.
chat = (
    '<${ChatAssistant} lang=${lang} setMode=${setMode} '
    'voiceCommand=${voiceCommand} setVoiceCommand=${setVoiceCommand}/>'
)
if chat not in ours:
    sys.exit("FAIL: Existing ChatAssistant invocation not found.")

page_anchor = "${page}"
if page_anchor not in team_app:
    sys.exit("FAIL: Team page insertion point not found.")

team_app = team_app.replace(
    page_anchor,
    page_anchor + "\n      " + chat,
    1
)

# Preserve the existing provider status footer.
footer_pattern = re.compile(
    r'<footer class="dv text-xs text-slate-400 text-center py-2">'
    r'.*?</footer>',
    re.S
)
provider_footer = (
    '<footer class="dv text-xs text-slate-400 text-center py-2">'
    "Provider: ${mode==='llm'?'Gemini AI · Primary':"
    "mode==='groq'?'Groq AI · Backup':"
    "mode==='offline'?'Offline mode · Local features available':"
    "'Checking AI status...'}"
    "</footer>"
)
team_app, footer_count = footer_pattern.subn(
    provider_footer, team_app, count=1
)
if footer_count != 1:
    sys.exit("FAIL: Team footer replacement failed.")

# Check essential features before writing.
required = [
    "SettingsPage",
    "sidebarCollapsed",
    "profileMenuOpen",
    "switchAccount",
    "setTheme",
    "voiceCommand",
    "ChatAssistant",
    "Provider:",
    "setAuthView('login')"
]
for item in required:
    if item not in team_app:
        sys.exit("FAIL: Required feature missing: " + item)

new_content = (
    ours[:our_app_start]
    + settings
    + "\n\n"
    + team_app
    + "\n"
    + ours[our_render:]
)

# Ensure the existing ChatAssistant component remains untouched.
if new_content.count("function ChatAssistant(") != ours.count(
    "function ChatAssistant("
):
    sys.exit("FAIL: ChatAssistant component count changed.")

ours_path.write_text(new_content, encoding="utf-8")
print("PASS: Team Sidebar, Profile Dropdown and Settings integrated.")
print("PASS: Switch Account returns to Login.")
print("PASS: Existing ChatAssistant and voiceCommand preserved.")
print("PASS: Existing Login flow and Provider footer preserved.")
