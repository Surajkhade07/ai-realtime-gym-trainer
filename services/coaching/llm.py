import os
from services.config.workout_config import PROMPT

DEFAULT_MODEL = "openai/gpt-oss-120b"
FALLBACK_TEXT = "Keep your form steady and controlled."


class LLMCoach:
    def __init__(self, groq_client):
        self.client = groq_client
        self.history = []
        self.system_prompt = PROMPT
        self.model = os.getenv("GROQ_MODEL", DEFAULT_MODEL)

    def give_feedback(self, event, issue):
        prompt = f"Event: {event}"

        if issue:
            prompt += f" Form Issue: {issue}"

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-10:],
            {"role": "user", "content": prompt},
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.4,
            )
            text = (response.choices[0].message.content or "").strip()
        except Exception as e:
            print(f"LLM error: {e}")
            return FALLBACK_TEXT

        if not text:
            return FALLBACK_TEXT

        self.history.append({"role": "user", "content": prompt})
        self.history.append({"role": "assistant", "content": text})
        return text