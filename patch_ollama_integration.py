
from pathlib import Path

p = Path("app.py")
s = p.read_text(encoding="utf-8")

replacements = [
    (
        "from ai_service import groq_chat, groq_is_configured",
        "from ai_service import groq_chat, groq_is_configured, ollama_chat, ollama_is_configured"
    ),
    (
        '''    if groq_is_configured():
        return jsonify(mode="groq")

    return jsonify(mode="offline")''',
        '''    if groq_is_configured():
        return jsonify(mode="groq")

    if ollama_is_configured():
        return jsonify(mode="ollama")

    return jsonify(mode="offline")'''
    ),
    (
        '''    groq_configured = groq_is_configured()

    # No provider configured: keep chat history and clearly report offline mode.
    if not gemini_configured and not groq_configured:
        answer = (
            "Offline mode is active. AI chat is temporarily unavailable because "
            "neither Gemini nor Groq is configured. Your saved clients, records, "
            "and local dashboard features remain available while the app server is running."
        )''',
        '''    groq_configured = groq_is_configured()
    ollama_configured = ollama_is_configured()

    # Continue only when at least one AI provider is available.
    if not gemini_configured and not groq_configured and not ollama_configured:
        answer = (
            "AI chat is unavailable because Gemini, Groq, and local Ollama "
            "are all unavailable. Your saved local data remains unchanged."
        )'''
    ),
    (
        '''            if not groq_configured:
                answer = "Gemini is currently unavailable and Groq backup is not configured. Please try again later."
                _save_chat_reply(conversation_id, user_id, answer, actions)
                return jsonify(answer=answer, actions=actions, mode="offline", conversation_id=conversation_id)
            app.logger.warning("Trying Groq backup after Gemini failure; only repeat-safe tools may have run.")''',
        '''            if not groq_configured:
                app.logger.warning(
                    "Groq backup is not configured; proceeding to local fallback if safe."
                )
            else:
                app.logger.warning(
                    "Trying Groq backup after Gemini failure; only repeat-safe tools may have run."
                )'''
    ),
    (
        '''        answer = "Both AI providers are currently unavailable. Your saved local data is unchanged; please try AI chat again later."
        _save_chat_reply(conversation_id, user_id, answer, actions)
        return jsonify(answer=answer, actions=actions, mode="offline", conversation_id=conversation_id)''',
        '''        if ollama_configured:
            try:
                app.logger.warning("Trying local Ollama text-only fallback.")
                ollama_messages = [
                    {"role": "system", "content": CHAT_SYSTEM}
                ] + clean
                answer = ollama_chat(ollama_messages)
                _save_chat_reply(conversation_id, user_id, answer, actions)
                return jsonify(
                    answer=answer,
                    actions=actions,
                    mode="ollama",
                    conversation_id=conversation_id
                )
            except Exception:
                app.logger.exception("NiveshMitra Ollama fallback failure")

        answer = (
            "Gemini, Groq, and local Ollama are currently unavailable. "
            "Your saved local data is unchanged; please try again later."
        )
        _save_chat_reply(conversation_id, user_id, answer, actions)
        return jsonify(answer=answer, actions=actions, mode="offline", conversation_id=conversation_id)'''
    )
]

for old, new in replacements:
    count = s.count(old)
    if count != 1:
        raise SystemExit(
            f"PATCH STOPPED: expected exactly 1 match, found {count}.\n"
            f"Unmatched section starts: {old[:100]!r}"
        )
    s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("SUCCESS: Ollama fallback integrated.")
print("Gemini -> Groq -> Ollama order preserved.")
print("Ollama is text-only; no tools are passed to it.")
