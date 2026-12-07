# Heimdal examples

> **Use any LLM without sending it personal data.**
> Heimdal swaps names, national ID numbers, IBANs, cards, phone numbers, emails and secrets for placeholders
> before your text reaches the model, and puts the real values back in the answer.
> 25 European languages. Masked in the EU. Nothing stored.

Runnable examples for **Bineric Heimdal**, the privacy filter for LLMs. Each one is a single short file.

```text
What your user writes   Hei! Jeg heter Kari Nordmann (fnr 01019012399). Kortet mitt 4925 0000 1234 5678 ble belastet to ganger.
What the LLM sees       Hei! Jeg heter [PERSON_1] (fnr [FNR_1]). Kortet mitt [CARD_1] ble belastet to ganger.
What the LLM answers    Hei [PERSON_1], beklager at kortet [CARD_1] ble belastet to ganger ...
What your user gets     Hei Kari Nordmann, beklager at kortet 4925 0000 1234 5678 ble belastet to ganger ...
```

| Example | What it shows |
|---|---|
| [01-quickstart](01-quickstart/) | The three calls: mask, ask any LLM, restore. In Python and in curl. |
| [02-chat-with-any-llm](02-chat-with-any-llm/chat.py) | A multi-turn chat that streams the answer with real values put back as it arrives. A person keeps the same placeholder for the whole conversation, across Swedish, English and Norwegian. |
| [03-support-inbox](03-support-inbox/inbox.py) | Eight support tickets in eight languages: summaries and draft replies by an LLM that never sees a name, ID number, IBAN or card. Add `--route` to sort them with [Zuse](https://bineric.com/zuse), reading only the masked text. |
| [04-documents](04-documents/summarize.py) | Summarise a Word or PDF file. The `strict` policy also hides health data and organisations, for HR, health and legal documents. |
| [05-your-own-rules](05-your-own-rules/rules.py) | The three policies, your own identifiers (customer numbers, project code names), and an allow list for words that must stay. |
| [06-drop-in-openai](06-drop-in-openai/private_openai.py) | `PrivateOpenAI`: change one line in code that already uses the OpenAI SDK, and every chat completion is masked on the way out and restored on the way back, streaming included. |
| [07-node](07-node/) | The same in Node.js: mask, stream from an LLM, restore as it arrives. |

## Setup

**1. Get an API key.** Sign up at [platform.bineric.com](https://platform.bineric.com/signup), open
**API keys** and click **Generate Key**. Or try Heimdal first in the
[free playground](https://platform.bineric.com/dashboard/heimdal).

**2. Run an example.**

```bash
git clone https://github.com/binericai/heimdal-examples.git
cd heimdal-examples
pip install -r requirements.txt
python 01-quickstart/quickstart.py
```

The first time, it asks for your key and saves it in `.env` (git ignores it). Or `cp .env.example .env` and fill it in.

**Which LLM?** By default the examples send the masked text to a model on the Bineric API, so one key is
all you need. To use OpenAI, Azure OpenAI, Mistral, a local model or anything else that speaks the OpenAI API,
set `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` in `.env`. That is the point: Heimdal sits in front of
whatever model you already use.

## The API in one call

```bash
curl https://api.bineric.com/v1/privacy/mask \
  -H "Authorization: Bearer $BINERIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"input": "Hallo, ich bin Lukas Schmidt, IBAN DE89 3704 0044 0532 0130 00."}'
```

```json
{
  "text": "Hallo, ich bin [PERSON_1], IBAN [ACCOUNT_1].",
  "mapping": {"[PERSON_1]": "Lukas Schmidt", "[ACCOUNT_1]": "DE89 3704 0044 0532 0130 00"},
  "usage": {"characters": 61, "cost": 0.000061}
}
```

Send `text` to your LLM. Keep `mapping` on your side and use it to put the values back, yourself or with
`POST /v1/privacy/restore` (free). Docs: [bineric.com/platform/docs#privacy](https://bineric.com/platform/docs#privacy)

## What it hides

| | |
|---|---|
| **People** | names, dates of birth, usernames |
| **National IDs** | Norwegian fødselsnummer, Swedish personnummer, Danish CPR, Finnish henkilötunnus, Polish PESEL, Dutch BSN, Spanish DNI, Italian codice fiscale, French NIR and more; passport, tax and social security numbers |
| **Contact and location** | phone numbers, emails, addresses, IP addresses, licence plates |
| **Money** | IBANs, account and card numbers, CVV codes |
| **Secrets** | passwords, one-time codes, API keys, tokens |
| **With `strict`** | also health, beliefs, union membership, sexuality, criminal records and organisations |

Plus your own patterns, and an allow list of words that are never masked.

## Price

**$1.00 per million characters** for mask and detect: about $0.006 for a 1,000-word document. Restore is free.
The [playground](https://platform.bineric.com/dashboard/heimdal) is free, 200 tries a day.

## Good to know

- **Nothing is stored.** Neither your texts nor the mapping is kept after the response, and texts are never logged.
- **If a text can't be masked, you get an error,** never the text unmasked.
- **Masked text is pseudonymised, not anonymous.** Other details can still point to a person. Use `strict` for health, HR and legal text.
- Languages: Bulgarian, Croatian, Czech, Danish, Dutch, English, Estonian, Finnish, French, German, Greek, Hungarian,
  Italian, Latvian, Lithuanian, Norwegian Bokmål, Norwegian Nynorsk, Polish, Portuguese, Romanian, Serbian, Slovak,
  Slovenian, Spanish and Swedish.

All people, numbers and companies in these examples are made up.

More: [bineric.com/heimdal](https://bineric.com/heimdal) · Built by [Bineric AI](https://bineric.com) in Oslo, Norway.
