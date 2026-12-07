"""Shape what is masked: your own identifiers, words that must stay, and the three policies.

    python 05-your-own-rules/rules.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from heimdal import mask  # noqa: E402

TEXT = (
    "Ticket from Emma Johansson (emma.j@example.se, +46 70 123 45 67) at Nordvik Logistics AB: "
    "the API key nvk_live_8f3a91c2d4e5 stopped working on Project Aurora. Customer no. KN-448812. "
    "She mentions she is on sick leave after surgery, so please call her colleague Lars Ek instead."
)


def run(title, **options):
    result = mask(TEXT, **options)
    print(f"\n\033[1m{title}\033[0m\n{result['text']}")


# The three policies.
run("minimal: numbers, contact details and secrets only; names stay", policy="minimal")
run("standard (the default): also names, addresses, usernames and more", policy="standard")
run("strict: also health, other special-category data and organisations", policy="strict")

# Your own identifiers, which no general model can know about.
run(
    "custom patterns: your customer numbers and project code names",
    custom=[
        {"type": "prefix", "prefix": "KN-", "chars": "0-9", "min": 4, "max": 12, "label": "ID_CODE"},
        {"type": "term", "value": "Project Aurora", "label": "CONFIDENTIAL"},
    ],
)

# Words that must never be masked, such as your own company name.
run("allow list: strict, but your own company name stays", policy="strict", allow=["Nordvik Logistics AB"])

# Mask only what you choose.
run("mask only some labels: just names and phone numbers", mask=["PERSON", "PHONE"])
