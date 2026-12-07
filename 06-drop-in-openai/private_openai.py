"""Add Heimdal to code that already uses the OpenAI SDK, by changing one line.

    from private_openai import PrivateOpenAI
    client = PrivateOpenAI(api_key=..., base_url=...)     # was: OpenAI(...)
    client.chat.completions.create(model=..., messages=...)  # unchanged: masked on the way out, restored on the way back

Works with any OpenAI-compatible provider (OpenAI, Azure OpenAI, Mistral, vLLM, the Bineric API) and with
stream=True. Every message's text is masked in one Heimdal call, so a person keeps the same placeholder
across the whole conversation; the answer is restored before your code sees it.

Run it:  python 06-drop-in-openai/private_openai.py
"""

import sys
from pathlib import Path

from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from heimdal import StreamRestorer, mask, restore_locally  # noqa: E402

HINT = "Some details are replaced by placeholders such as [PERSON_1]. Write them exactly as they are."


class _Completions:
    def __init__(self, inner, policy, options):
        self._inner, self._policy, self._options = inner, policy, options

    def create(self, *, messages, stream=False, **kwargs):
        # Mask the text of every message in one call (string contents only; other parts pass through).
        texts = [m["content"] for m in messages if isinstance(m.get("content"), str)]
        masked = mask(texts, policy=self._policy, **self._options) if texts else {"data": [], "mapping": {}}
        out, items = [], iter(masked["data"])
        for m in messages:
            out.append({**m, "content": next(items)["text"]} if isinstance(m.get("content"), str) else m)
        if not any(m["role"] == "system" for m in out):
            out.insert(0, {"role": "system", "content": HINT})
        mapping = masked["mapping"]

        response = self._inner.create(messages=out, stream=stream, **kwargs)
        if stream:
            return self._restore_stream(response, mapping)
        for choice in response.choices:
            if choice.message.content:
                choice.message.content = restore_locally(choice.message.content, mapping)
        return response

    @staticmethod
    def _restore_stream(stream, mapping):
        restorers = {}
        for chunk in stream:
            for choice in chunk.choices:
                restorer = restorers.setdefault(choice.index, StreamRestorer(mapping))
                if choice.delta.content:
                    choice.delta.content = restorer.feed(choice.delta.content)
                if choice.finish_reason:
                    choice.delta.content = (choice.delta.content or "") + restorer.flush()
            yield chunk


class _Chat:
    def __init__(self, completions):
        self.completions = completions


class PrivateOpenAI:
    """An OpenAI client whose chat completions never send personal data to the model."""

    def __init__(self, *, policy="standard", allow=None, custom=None, **openai_kwargs):
        self._client = OpenAI(**openai_kwargs)
        options = {k: v for k, v in {"allow": allow, "custom": custom}.items() if v}
        self.chat = _Chat(_Completions(self._client.chat.completions, policy, options))

    def __getattr__(self, name):  # everything else (models, embeddings, ...) is the normal client
        return getattr(self._client, name)


if __name__ == "__main__":
    import os

    from heimdal import API, get_key

    client = PrivateOpenAI(
        base_url=os.environ.get("LLM_BASE_URL") or API,
        api_key=os.environ.get("LLM_API_KEY") or get_key(),
    )
    model = os.environ.get("LLM_MODEL") or "lynx-30b"
    question = "Write a two-line reminder to Sofia Nieminen (sofia.nieminen@example.fi) that invoice payment from FI21 1234 5600 0007 85 is due Friday."
    print("you>", question)
    print("bot> ", end="")
    for chunk in client.chat.completions.create(model=model, messages=[{"role": "user", "content": question}], stream=True):
        if chunk.choices and chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()
