"""Mask personal data, send the masked text to an LLM, put the real values back.

    python 01-quickstart/quickstart.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from heimdal import llm_client, mask, restore, show  # noqa: E402

message = (
    "Guten Tag, ich bin Lukas Schmidt, Steuer-ID 12 345 678 901. Meine Karte 4925 0000 1234 5678 wurde zweimal "
    "belastet. Bitte erstatten Sie den Betrag auf DE89 3704 0044 0532 0130 00 und rufen Sie mich unter "
    "+49 151 23456789 an. Antworten Sie bitte auf Deutsch."
)

# 1. Mask. The LLM will only ever see placeholders.
masked = mask(message)
show("What you send", message)
show("What the LLM sees", masked["text"])
show("What stays with you (the mapping)", masked["mapping"])

# 2. Ask any LLM. Here: a model on the Bineric API. Set LLM_* in .env to use OpenAI, Azure or others.
client, model = llm_client()
answer = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "You are a friendly support agent. Keep placeholders like [PERSON_1] exactly as they are."},
        {"role": "user", "content": masked["text"]},
    ],
).choices[0].message.content
show(f"What {model} answered", answer)

# 3. Restore. Free, and the mapping never left your side until now.
show("What your user gets", restore(answer, masked["mapping"]))
show("Cost of masking", f"${masked['usage']['cost']:.6f} for {masked['usage']['characters']} characters")
