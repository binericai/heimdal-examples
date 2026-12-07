"""Summarise a Word or PDF document with an LLM, without the LLM seeing who it is about.

    python 04-documents/summarize.py                                  # the sample employment contract
    python 04-documents/summarize.py path/to/file.pdf --policy strict

Heimdal reads PDF (with a text layer), Word, PowerPoint, Excel, OpenDocument and text files, and returns
the masked text. The "strict" policy also hides health data, beliefs, union membership, sexuality,
criminal records and organisations: the right choice for HR, health and legal documents.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from heimdal import llm_client, mask_file, restore_locally, show  # noqa: E402

HERE = Path(__file__).resolve().parent

parser = argparse.ArgumentParser()
parser.add_argument("file", nargs="?", default=HERE / "samples" / "arbeidsavtale.docx")
parser.add_argument("--policy", default="strict", choices=["strict", "standard", "minimal"])
args = parser.parse_args()

masked = mask_file(args.file, policy=args.policy)
info = masked["file"]
show(f"Masked {info['format']} file, {info['characters']} characters, policy {args.policy}", masked["text"])

client, model = llm_client()
summary = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "user",
            "content": "Summarise this document in five short bullet points in English. "
            "Keep placeholders like [PERSON_1] exactly as written.\n\n" + masked["text"],
        }
    ],
).choices[0].message.content
show(f"Summary from {model}, restored on your side", restore_locally(summary, masked["mapping"]))
show("Cost of masking", f"${masked['usage']['cost']:.6f}")
