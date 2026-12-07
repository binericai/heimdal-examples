// A small Heimdal client for Node.js 18+ (built-in fetch). Docs: https://bineric.com/platform/docs#privacy
const API = (process.env.BINERIC_BASE_URL ?? "https://api.bineric.com").replace(/\/$/, "") + "/v1";

async function post(path, body) {
  const response = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${process.env.BINERIC_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const json = await response.json();
  if (!response.ok) throw new Error(`Heimdal ${response.status}: ${json.error?.message ?? JSON.stringify(json)}`);
  return json;
}

/** Replace personal data with placeholders. input: a string or an array of strings. */
export const mask = (input, options = {}) => post("/privacy/mask", { input, ...options });

/** Find personal data without changing the text. */
export const detect = (input, options = {}) => post("/privacy/detect", { input, ...options });

/** Put the values back without a network call. */
export function restore(text, mapping) {
  const keys = Object.keys(mapping).sort((a, b) => b.length - a.length);
  if (!keys.length) return text;
  const pattern = new RegExp(keys.map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|"), "g");
  return text.replace(pattern, (m) => mapping[m]);
}

/** Restores a streamed answer, holding back text that may be the start of a split placeholder. */
export class StreamRestorer {
  constructor(mapping) { this.mapping = mapping; this.buffer = ""; }
  feed(chunk) {
    this.buffer += chunk;
    const cut = this.buffer.lastIndexOf("[");
    let ready = this.buffer;
    if (cut !== -1 && !this.buffer.slice(cut).includes("]") && this.buffer.length - cut < 40) {
      ready = this.buffer.slice(0, cut);
      this.buffer = this.buffer.slice(cut);
    } else this.buffer = "";
    return restore(ready, this.mapping);
  }
  flush() { const ready = this.buffer; this.buffer = ""; return restore(ready, this.mapping); }
}
