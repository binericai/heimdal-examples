"""A private chat: every message is masked before it reaches the LLM, and the answer streams back
with the real values already in place.

    python 02-chat-with-any-llm/chat.py          # type your own messages
    python 02-chat-with-any-llm/chat.py --demo   # a scripted three-turn conversation

The LLM is a model on the Bineric API by default. Put LLM_BASE_URL, LLM_API_KEY and LLM_MODEL in .env
to talk to OpenAI, Azure OpenAI, Mistral, a local vLLM or anything else that speaks the OpenAI API.
Personal data is masked in the EU before it goes anywhere.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from heimdal import StreamRestorer, llm_client, mask  # noqa: E402

SYSTEM = (
    "You are a helpful assistant for a Scandinavian bank. Some details are replaced by placeholders such as "
    "[PERSON_1] or [ACCOUNT_1]. Use them exactly as written when you refer to those details."
)

DEMO = [
    "Hej, jag heter Anna Lindqvist och mitt personnummer är 19850312-2398. Jag vill byta adress till Storgatan 12, 114 51 Stockholm.",
    "Can you also send the confirmation to anna.lindqvist@example.se? And remind me what my new address is.",
    "Takk! Kan du skrive et kort sammendrag av saken min på norsk, med navnet mitt?",
]


def main():
    client, model = llm_client()
    history = []  # the real conversation: what the user typed and what they were shown
    print(f"Private chat with {model}. Personal data is masked before every call. Ctrl+C to stop.\n")
    turns = iter(DEMO) if "--demo" in sys.argv else None

    while True:
        try:
            text = next(turns) if turns else input("you> ").strip()
        except (StopIteration, KeyboardInterrupt, EOFError):
            print()
            break
        if turns:
            print(f"you> {text}")
        if not text:
            continue
        history.append({"role": "user", "content": text})

        # Mask the whole conversation in one call, so every message shares one set of placeholders:
        # Anna Lindqvist is [PERSON_1] in turn 1 and still [PERSON_1] in turn 3.
        masked = mask([m["content"] for m in history])
        messages = [{"role": "system", "content": SYSTEM}] + [
            {"role": m["role"], "content": item["text"]} for m, item in zip(history, masked["data"])
        ]
        print(f"\033[2m   LLM sees: {masked['data'][-1]['text']}\033[0m")

        # Stream the answer and put the real values back as it arrives.
        restorer = StreamRestorer(masked["mapping"])
        print("bot> ", end="", flush=True)
        reply = ""
        for chunk in client.chat.completions.create(model=model, messages=messages, stream=True):
            if chunk.choices and chunk.choices[0].delta.content:
                piece = restorer.feed(chunk.choices[0].delta.content)
                reply += piece
                print(piece, end="", flush=True)
        reply += restorer.flush()
        print("\n")
        history.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
