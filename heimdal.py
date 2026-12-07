"""A small client for Bineric Heimdal, the privacy filter for LLMs.

Heimdal finds personal data in text, swaps it for placeholders such as [PERSON_1] before the text
reaches an LLM, and puts the real values back in the answer.

    from heimdal import mask, restore
    masked = mask("Hei, jeg heter Kari Nordmann, tlf 912 34 567.")
    masked["text"]      # 'Hei, jeg heter [PERSON_1], tlf [PHONE_1].'  -> send this to any LLM
    masked["mapping"]   # {'[PERSON_1]': 'Kari Nordmann', '[PHONE_1]': '912 34 567'}  -> keep this on your side
    restore(answer, masked["mapping"])

Every function here is one HTTP call to https://api.bineric.com. Docs: https://bineric.com/platform/docs#privacy
"""

import base64
import os
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"

# Settings from .env in the repo root (see .env.example). Values already in the environment win.
if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        name, sep, value = line.strip().partition("=")
        if sep and not name.startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip("\"'"))

BASE_URL = os.environ.get("BINERIC_BASE_URL", "https://api.bineric.com").rstrip("/")
API = f"{BASE_URL}/v1"

GET_KEY = """You need a Bineric API key. It takes a minute:
  1. Sign up at https://platform.bineric.com/signup
  2. Open "API keys" in the dashboard and click "Generate Key"
  3. Paste it below (it is saved to .env in this repo, which git ignores)"""

_session = requests.Session()


def get_key():
    """The API key from .env or the environment. If there is none, ask once and save it to .env."""
    key = os.environ.get("BINERIC_API_KEY", "")
    if key and key != "paste-your-key-here":
        return key
    if not sys.stdin.isatty():
        sys.exit(GET_KEY.split("\n  3.")[0] + "\n  3. Put it in .env as BINERIC_API_KEY=your-key")
    import getpass

    print(GET_KEY)
    key = getpass.getpass("API key: ").strip()
    if not key:
        sys.exit("No key entered.")
    gap = "\n" if ENV_FILE.exists() and not ENV_FILE.read_text().endswith("\n") else ""
    with open(ENV_FILE, "a") as f:
        f.write(f"{gap}BINERIC_API_KEY={key}\n")
    os.environ["BINERIC_API_KEY"] = key
    print(f"Saved to {ENV_FILE}.\n")
    return key


def _post(path, **kwargs):
    kwargs.setdefault("timeout", 60)
    response = _session.post(f"{API}{path}", headers={"Authorization": f"Bearer {get_key()}"}, **kwargs)
    if not response.ok:
        try:
            error = response.json()["error"]
            message = f"{response.status_code} {error.get('code')}: {error.get('message')}"
        except Exception:
            message = f"{response.status_code}: {response.text[:300]}"
        raise RuntimeError(f"Heimdal API error {message}")
    return response.json()


def mask(input, policy="standard", **options):
    """Replace personal data with placeholders.

    input:   one string, or a list of strings (a conversation). All strings in one call share one set
             of placeholders, so the same person is [PERSON_1] in every message.
    policy:  "strict", "standard" (default) or "minimal".
    options: mask=[labels], keep=[labels], allow=[terms never masked], custom=[your own patterns].

    Returns the API answer: "text" (for a string input), "data" (one item per string), "mapping"
    (placeholder -> real value) and "usage" (characters and cost in USD).
    """
    return _post("/privacy/mask", json={"input": input, "policy": policy, **options})


def detect(input, policy="standard", **options):
    """Find personal data without changing the text: label, start, end, text, score and masked."""
    return _post("/privacy/detect", json={"input": input, "policy": policy, **options})


def mask_file(path, policy="standard", **options):
    """Mask a PDF, Word, PowerPoint, Excel, OpenDocument or text file. Returns the masked text, not a file."""
    path = Path(path)
    data = base64.b64encode(path.read_bytes()).decode()
    return _post("/privacy/mask", json={"file": {"name": path.name, "data": data}, "policy": policy, **options})


def restore(text, mapping):
    """Put the real values back. Free. Placeholders that are not in the mapping are left as they are."""
    return _post("/privacy/restore", json={"input": text, "mapping": mapping})["text"]


def restore_locally(text, mapping):
    """The same as restore(), without a network call: the mapping is all you need."""
    if not mapping:
        return text
    pattern = re.compile("|".join(re.escape(p) for p in sorted(mapping, key=len, reverse=True)))
    return pattern.sub(lambda m: mapping[m.group(0)], text)


class StreamRestorer:
    """Put real values back into an answer while it streams in.

    A placeholder can be split across chunks ("[PERS" + "ON_1]"), so text that could still be the start
    of a placeholder is held back until the next chunk shows whether it is one.

        restorer = StreamRestorer(masked["mapping"])
        for chunk in stream:
            print(restorer.feed(chunk), end="")
        print(restorer.flush())
    """

    _LONGEST = 40  # placeholders look like [LABEL_N]; nothing longer is held back

    def __init__(self, mapping):
        self.mapping = mapping
        self.buffer = ""

    def feed(self, chunk):
        self.buffer += chunk
        cut = self.buffer.rfind("[")
        if cut != -1 and "]" not in self.buffer[cut:] and len(self.buffer) - cut < self._LONGEST:
            ready, self.buffer = self.buffer[:cut], self.buffer[cut:]
        else:
            ready, self.buffer = self.buffer, ""
        return restore_locally(ready, self.mapping)

    def flush(self):
        ready, self.buffer = self.buffer, ""
        return restore_locally(ready, self.mapping)


def llm_client():
    """An OpenAI-compatible client for the LLM the examples talk to, and the model to use.

    By default the Bineric API itself (same key, EU-hosted models). To send the masked text to another
    provider instead, set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL in .env, for example
    LLM_BASE_URL=https://api.openai.com/v1, LLM_API_KEY=sk-..., LLM_MODEL=gpt-5-mini.
    """
    from openai import OpenAI

    base_url = os.environ.get("LLM_BASE_URL") or API
    api_key = os.environ.get("LLM_API_KEY") or get_key()
    model = os.environ.get("LLM_MODEL") or "lynx-30b"
    return OpenAI(base_url=base_url, api_key=api_key), model


def show(title, text):
    """Print a labelled block, for the examples."""
    print(f"\n\033[1m{title}\033[0m\n{text}")
