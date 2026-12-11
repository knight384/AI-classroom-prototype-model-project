import type { components } from "@/types/api.generated";

type Content = components["schemas"]["CardContent"];
export const maxCsvBytes = 1024 * 1024;
const header = ["kind", "prompt", "answer"];
const unsafeLead = /^[\s\uFEFF]*[=+@\-＝＋＠－]/u;

function protect(text: string) {
  return text.startsWith("'") || unsafeLead.test(text) || /^[\t\r\n]/.test(text) ? "'" + text : text;
}

function unprotect(text: string) {
  const tail = text.slice(1);
  return text.startsWith("'") && protect(tail) === text ? tail : text;
}

export function encodeCards(cards: Content[]) {
  const records = [header, ...cards.map(({ kind, prompt, answer }) => [kind, protect(prompt), protect(answer)])];
  return records.map((record) => record.map((field) => '"' + field.replaceAll('"', '""') + '"').join(",")).join("\r\n") + "\r\n";
}

// Read a strict three-column CSV dialect, including doubled quotes and embedded newlines.
export function decodeCards(input: string): Content[] {
  if (new TextEncoder().encode(input).length > maxCsvBytes) throw new Error("Choose a CSV of at most 1 MiB.");
  const text = input.replace(/^\uFEFF/, "");
  const records: string[][] = [];
  let index = 0;
  while (index < text.length) {
    if (records.length > 100) throw new Error("A CSV can contain up to 100 cards.");
    const row: string[] = [];
    for (;;) {
      const quoted = text[index] === '"';
      if (quoted) index++;
      let value = "";
      let closed = !quoted;
      while (index < text.length) {
        const char = text[index];
        if (char === '"') {
          if (!quoted) throw new Error("Unexpected quote in CSV.");
          index++;
          if (text[index] !== '"') { closed = true; break; }
        } else if (!quoted && [",", "\n", "\r"].includes(char)) break;
        value += char;
        index++;
        if (value.length > 3601) throw new Error("CSV field exceeds the card content limit.");
      }
      if (!closed) throw new Error("Unclosed CSV quote.");
      row.push(value);
      if (text[index] !== ",") break;
      if (row.length >= 3) throw new Error("Each row needs three columns.");
      index++;
    }
    if (row.length !== 3) throw new Error("Each row needs three columns.");
    if (index < text.length) {
      if (text[index] === "\r") index++;
      else if (text[index] !== "\n") throw new Error("Unexpected character after CSV field.");
      if (text[index] === "\n") index++;
    }
    records.push(row);
  }
  if (records.shift()?.join(",") !== header.join(",") || !records.length) {
    throw new Error("Use a kind,prompt,answer header followed by at least one card.");
  }
  return records.map(([kind, front, back], index) => {
    const prompt = unprotect(front).trim(), answer = unprotect(back).trim();
    if (!(kind === "question" || kind === "formula" || kind === "cloze")
      || !prompt || [...prompt].length > 500 || !answer || [...answer].length > 1800
      || /[\p{Cc}\p{Cf}]/u.test((prompt + answer).replace(/[\n\t]/g, ""))
      || (kind === "cloze" && prompt.split("[...]").length !== 2)) {
      throw new Error("Invalid card on CSV record " + (index + 2) + ".");
    }
    return { version: 1, kind, prompt, answer };
  });
}
