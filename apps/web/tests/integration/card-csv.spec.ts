import { readFile } from "node:fs/promises";
import { expect, signIn, test } from "./learner";
import { decodeCards, encodeCards, maxCsvBytes } from "../../src/lib/card-csv";

test("CSV bounds, quoting and spreadsheet-safe round trips", () => {
  for (const answer of ["=1+1", "+1", "-1", "@test", "＝1", "  =1", "'=value", "two, \"words\"\nand lines"]) {
    const data = [{ version: 1 as const, kind: "formula" as const, prompt: "Calculate", answer }];
    const csv = encodeCards(data);
    if (/^[=+@＝-]/u.test(answer.trim())) expect(csv).toContain("\"'" + answer);
    expect(decodeCards(csv)[0].answer).toBe(answer.trim());
  }
  for (const malformed of ['"unclosed', "kind,prompt,answer\ncloze,Missing,answer",
    "kind,prompt,answer\n" + "question,front,back\n".repeat(101),
    "kind,prompt,answer\nquestion,q,answer,extra", "x".repeat(maxCsvBytes + 1)]) {
    expect(() => decodeCards(malformed)).toThrow();
  }
});

test("learner imports and exports manual cards through a private deck", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/flashcards");
  await page.getByLabel("New deck name").fill("Transfer practice");
  await page.getByRole("button", { name: "Create deck" }).click();
  await expect(page.getByLabel("Import cards from CSV")).toBeEnabled();
  const file = { name: "cards.csv", mimeType: "text/csv", buffer: Buffer.from(
    "kind,prompt,answer\r\nformula,Calculate,=1+1\r\nformula,Calculate,=1+1\r\n",
  ) };
  await page.getByLabel("Import cards from CSV").setInputFiles(file);
  await expect(page.getByText("1 imported, 1 duplicates skipped.")).toBeVisible();
  await page.getByLabel("Import cards from CSV").setInputFiles(file);
  await expect(page.getByText("0 imported, 2 duplicates skipped.")).toBeVisible();
  const downloaded = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export manual cards" }).click();
  const csv = await readFile((await (await downloaded).path())!, "utf8");
  expect(csv).toBe('"kind","prompt","answer"\r\n"formula","Calculate","\'=1+1"\r\n');
  if (process.env.FLASHCARD_SCREENSHOTS) await page.getByRole("region", { name: "Transfer manual cards" })
    .screenshot({ path: process.env.FLASHCARD_SCREENSHOTS + "/csv-transfer-mobile.png" });
});
