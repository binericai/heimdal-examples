// Mask a message, stream an LLM's answer, and restore it as it arrives.
//   BINERIC_API_KEY=... node chat.mjs
// Set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL to use OpenAI or another OpenAI-compatible provider.
import OpenAI from "openai";
import { mask, StreamRestorer } from "./heimdal.mjs";

const message =
  "Bonjour, je m'appelle Léa Moreau. Mon numéro de sécurité sociale est 2 85 03 75 115 042 87 " +
  "et mon IBAN FR76 3000 6000 0112 3456 7890 189. Pouvez-vous confirmer mon remboursement ?";

const masked = await mask(message);
console.log("LLM sees:", masked.text, "\n");

const client = new OpenAI({
  baseURL: process.env.LLM_BASE_URL ?? "https://api.bineric.com/v1",
  apiKey: process.env.LLM_API_KEY ?? process.env.BINERIC_API_KEY,
});
const stream = await client.chat.completions.create({
  model: process.env.LLM_MODEL ?? "lynx-30b",
  stream: true,
  messages: [
    { role: "system", content: "You are a support agent at a French bank. Reply in French, greet the customer by name and confirm the refund to their account. Keep placeholders such as [PERSON_1] exactly as written." },
    { role: "user", content: masked.text },
  ],
});

const restorer = new StreamRestorer(masked.mapping);
process.stdout.write("User gets: ");
for await (const chunk of stream) process.stdout.write(restorer.feed(chunk.choices[0]?.delta?.content ?? ""));
process.stdout.write(restorer.flush() + "\n");
