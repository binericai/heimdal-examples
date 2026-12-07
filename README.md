# Heimdal examples

> **Use any LLM without sending it personal data.**
> Heimdal swaps names, national ID numbers, IBANs, cards, phone numbers, emails and secrets for placeholders
> before your text reaches the model, and puts the real values back in the answer.
> 25 European languages. Masked in the EU. Nothing stored.

Runnable examples for **Bineric Heimdal**, the privacy filter for LLMs. Each one is a single short file.

```text
What your user writes   Hi, I'm Emma Clarke. My card 4111 1111 1111 1111 was charged twice. Call me on +44 7700 900123.
What the LLM sees       Hi, I'm [PERSON_1]. My card [CARD_1] was charged twice. Call me on [PHONE_1].
What the LLM answers    Dear [PERSON_1], we have refunded the second charge on card [CARD_1] ...
What your user gets     Dear Emma Clarke, we have refunded the second charge on card 4111 1111 1111 1111 ...
```

The same in any of 25 European languages, with each country's national ID format (real API output):

| Language | What your user writes | What the LLM sees |
|---|---|---|
| German | Guten Tag, ich bin Lukas Schmidt, Steuer-ID 12 345 678 901. Bitte überweisen Sie die Erstattung auf DE89 3704 0044 0532 0130 00. | Guten Tag, ich bin [PERSON_1], Steuer-ID [ID_CODE_1]. Bitte überweisen Sie die Erstattung auf [ACCOUNT_1]. |
| French | Bonjour, je suis Camille Dubois, née le 14/03/1988. Mon numéro de sécurité sociale est 2 88 03 75 115 042 87, appelez-moi au 06 12 34 56 78. | Bonjour, je suis [PERSON_1], née le [DATE_OF_BIRTH_1]. Mon numéro de sécurité sociale est [ID_CODE_1], appelez-moi au [PHONE_1]. |
| Spanish | Hola, soy Javier Martínez López, DNI 12345678Z. Vivo en Calle Mayor 15, 28013 Madrid. Mi tarjeta 4111 1111 1111 1111 fue cobrada dos veces. | Hola, soy [PERSON_1], DNI [ID_CODE_1]. Vivo en [ADDRESS_1]. Mi tarjeta [CARD_1] fue cobrada dos veces. |
| Italian | Buongiorno, sono Giulia Rossi, codice fiscale RSSGLI85M41H501Z. La mia email è giulia.rossi@example.it e il mio IBAN è IT60 X054 2811 1010 0000 0123 456. | Buongiorno, sono [PERSON_1], codice fiscale [ID_CODE_1]. La mia email è [EMAIL_1] e il mio IBAN è [ACCOUNT_1]. |
| Polish | Dzień dobry, nazywam się Piotr Kowalski, PESEL 85031207159. Proszę o kontakt pod numerem 501 234 567. | Dzień dobry, nazywam się [PERSON_1], PESEL [ID_CODE_1]. Proszę o kontakt pod numerem [PHONE_1]. |
| Swedish | Hej, jag heter Anna Lindqvist, personnummer 19850312-2398. Jag har flyttat till Storgatan 12, 114 51 Stockholm. | Hej, jag heter [PERSON_1], personnummer [ID_CODE_1]. Jag har flyttat till [ADDRESS_1]. |
| Greek | Καλημέρα, είμαι η Μαρία Παπαδοπούλου, ΑΜΚΑ 01018512345. Το τηλέφωνό μου είναι 694 123 4567. | Καλημέρα, είμαι η [PERSON_1], ΑΜΚΑ [ID_CODE_1]. Το τηλέφωνό μου είναι [PHONE_1]. |
| Czech | Dobrý den, jmenuji se Jan Novák, rodné číslo 736028/5163. Můj e-mail je jan.novak@example.cz. | Dobrý den, jmenuji se [PERSON_1], rodné číslo [ID_CODE_1]. Můj e-mail je [EMAIL_1]. |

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
| **National IDs** | German Steuer-ID, French NIR, Spanish DNI, Italian codice fiscale, Polish PESEL, Dutch BSN, Greek AMKA, Czech rodné číslo, Romanian CNP, Nordic personal ID numbers and more; passport, tax and social security numbers |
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
