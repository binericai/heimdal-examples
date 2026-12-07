"""A support inbox in eight languages. Each ticket is masked, an LLM writes a short summary and a reply,
and the real names and numbers are put back only for your agents.

    python 03-support-inbox/inbox.py            # mask, summarise, draft replies
    python 03-support-inbox/inbox.py --route    # also sort each masked ticket with Zuse, Bineric's decision model

The LLM never sees a name, ID number, IBAN, card, phone or email. Neither does Zuse, with --route.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from heimdal import API, get_key, llm_client, mask, restore_locally  # noqa: E402

HERE = Path(__file__).resolve().parent
TICKETS = [json.loads(line) for line in (HERE / "tickets.jsonl").read_text().splitlines() if line.strip()]

PROMPT = """Here is a customer support ticket. Some details are replaced by placeholders like [PERSON_1];
keep them exactly as written.

Ticket:
{ticket}

Answer in JSON with two keys:
"summary": one English sentence for the support agent,
"reply": a short, polite reply to the customer in the customer's own language, addressed by name."""


def handle(ticket, client, model):
    masked = mask(ticket["text"])
    answer = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": PROMPT.format(ticket=masked["text"])}],
    ).choices[0].message.content
    answer = json.loads(answer[answer.find("{"): answer.rfind("}") + 1])  # the JSON object, without any text around it
    return {
        **ticket,
        "llm_saw": masked["text"],
        "summary": restore_locally(answer["summary"], masked["mapping"]),
        "reply": restore_locally(answer["reply"], masked["mapping"]),
        "cost": masked["usage"]["cost"],
        "team": route(masked["text"]) if "--route" in sys.argv else None,
    }


def route(masked_text):
    """Ask Zuse which team should take the ticket. It reads only the masked text."""
    response = requests.post(
        f"{API}/zuse",
        headers={"Authorization": f"Bearer {get_key()}"},
        json={
            "model": "zuse-9b",
            "state": masked_text,
            "questions": {
                "team": {
                    "type": "choice",
                    "instructions": "Which team should handle this ticket?",
                    "criteria": {
                        "billing": "Payments, refunds, invoices",
                        "fraud": "Stolen cards, account takeover, payments the customer did not make",
                        "account": "Personal details, address, phone, login",
                        "delivery": "Orders and shipping",
                    },
                }
            },
        },
        timeout=60,
    )
    response.raise_for_status()
    team = response.json()["answers"]["team"]
    return f"{team['choice']} ({team['probabilities'][team['choice']]:.0%})"


def main():
    client, model = llm_client()
    get_key()
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda t: handle(t, client, model), TICKETS))
    for r in results:
        print(f"\n\033[1m{r['id']} · {r['lang']}\033[0m" + (f"  → team: {r['team']}" if r["team"] else ""))
        print(f"\033[2m  LLM saw:  {r['llm_saw']}\033[0m")
        print(f"  Summary:  {r['summary']}")
        print(f"  Reply:    {r['reply']}")
    total = sum(r["cost"] for r in results)
    print(f"\nMasked {len(results)} tickets for ${total:.5f}. At this size, 100,000 tickets cost about ${total / len(results) * 100_000:.0f}.")


if __name__ == "__main__":
    main()
