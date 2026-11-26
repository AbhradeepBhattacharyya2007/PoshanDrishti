import os, requests

def reply(user_message, records, history=None, card_profile=None, api_key=None):
    history = history or []
    roster = ", ".join(f"{r['name']} ({r['age']}m, {r['state']}, {r['status']}, Z={r['zScore']})" for r in records[:8])
    card_ctx = f"Uploaded Health Card: {card_profile}." if card_profile else ""
    system_prompt = (
        "You are Poshan Sahayak, a warm, knowledgeable AI pediatric & Anganwadi nutrition counselor for PoshanDrishti. "
        f"Answer any question naturally and thoroughly. Registry sample: {roster}. {card_ctx}"
    )
    messages = [{"role": "system", "content": system_prompt}] + [
        {"role": t["role"], "content": t["content"]} for t in history[-8:] if t.get("role") in ("user", "assistant")
    ] + [{"role": "user", "content": user_message}]

    key = api_key or os.environ.get("GROQ_API_KEY")
    if key:
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                              json={"model": "llama-3.3-70b-versatile", "messages": messages}, timeout=15)
            if r.ok:
                return r.json()["choices"][0]["message"]["content"]
        except Exception:
            pass

    try:
        r = requests.post("https://text.pollinations.ai/openai",
                          headers={"Content-Type": "application/json"},
                          json={"model": "openai", "messages": messages}, timeout=18)
        if r.ok:
            txt = r.json().get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            if txt:
                return txt
    except Exception:
        pass

    return "I'm currently in offline mode. Share a child's age, weight, height, or state and I can help guide their meal plan!"