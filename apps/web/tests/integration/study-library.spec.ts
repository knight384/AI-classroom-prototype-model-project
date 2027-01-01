import { expect, test, signIn } from "./learner";

const gateway = "/api/classroom/study/documents";
const file = { name: "Circuits.txt", mimeType: "text/plain", buffer: Buffer.from("Current flows in a closed circuit.\n<script>unsafe fixture</script>") };

test("private study materials travel through the real gateway and database", async ({ page, learnerEmail }) => {
  await page.goto("/study");
  await expect(page).toHaveURL(/\/auth\/login$/);
  expect((await page.request.get(gateway)).status()).toBe(401);
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/study");
  await expect(page.getByText("No study documents yet.")).toBeVisible();
  if (process.env.STUDY_SCREENSHOTS) await page.screenshot({ path: process.env.STUDY_SCREENSHOTS + "/empty.png", fullPage: true });
  const origin = new URL(page.url()).origin;
  const foreign = await page.request.post(gateway, { headers: {
    Origin: "https://foreign.invalid", "Content-Type": "text/plain", "X-Document-Name": file.name,
  }, data: file.buffer });
  expect(foreign.status()).toBe(403);
  const oversized = await page.request.post(gateway, { headers: {
    Origin: origin, "Content-Type": "text/plain", "X-Document-Name": file.name,
  }, data: Buffer.alloc(2 * 1024 * 1024 + 1, 65) });
  expect(oversized.status()).toBe(413);

  const upload = page.getByRole("button", { name: "Upload document" });
  await page.getByLabel("Study document", { exact: true }).setInputFiles(file);
  const shots = process.env.STUDY_SCREENSHOTS;
  if (shots) await page.screenshot({ path: shots + "/upload.png", fullPage: true });
  let releasePolling!: () => void;
  const pollingGate = new Promise<void>((resolve) => { releasePolling = resolve; });
  await page.route("**" + gateway, async (route) => {
    if (route.request().method() === "GET") await pollingGate;
    await route.continue();
  });
  try {
    await upload.click();
    await expect(page.getByText("Document accepted.")).toBeVisible();
    await expect(page.getByRole("status").filter({ hasText: /^Queued$/ })).toBeVisible();
    await expect(page.getByRole("button", { name: "Preview Circuits.txt" })).toHaveCount(0);
    if (process.env.STUDY_SCREENSHOTS) {
      await page.screenshot({ path: process.env.STUDY_SCREENSHOTS + "/study-upload-queued.png", fullPage: true });
    }
  } finally {
    releasePolling();
  }
  await expect(page.getByText("<script>unsafe fixture</script>", { exact: false })).toBeVisible();
  if (shots) await page.screenshot({ path: shots + "/reader.png", fullPage: true });
  await page.getByRole("button", { name: "Back to documents" }).press("Enter");
  await expect(page.getByRole("button", { name: "Preview Circuits.txt" })).toBeFocused();
  await page.getByLabel("Search by file name").fill("missing");
  await expect(page.getByText("No matching documents.")).toBeVisible();
  await page.getByLabel("Search by file name").fill("");
  await expect(page.locator("script").filter({ hasText: /^unsafe fixture$/ })).toHaveCount(0);
  await page.getByLabel("Study document", { exact: true }).setInputFiles(file);
  await upload.click();
  await expect(page.getByText("This document is already in your library.")).toBeVisible();
  await expect(page.getByRole("listitem")).toHaveCount(1);
  const listing = await page.request.get(gateway);
  expect(listing.headers()["cache-control"]).toBe("private, no-store");
  const [saved] = await listing.json();
  const screenshot = process.env.STUDY_SCREENSHOTS;
  if (screenshot) await page.screenshot({ path: screenshot + "/study-mobile.png", fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  await page.getByRole("button", { name: "Preview Circuits.txt" }).press("Enter");
  await expect(page.getByText(/Current flows/)).toBeVisible();
  await page.setViewportSize({ width: 820, height: 1100 });
  if (shots) await page.screenshot({ path: shots + "/tablet.png", fullPage: true });
  await page.setViewportSize({ width: 1280, height: 800 });
  if (shots) await page.screenshot({ path: shots + "/desktop.png", fullPage: true });
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByLabel("Theme").selectOption("dark");
  await page.getByText("Account menu", { exact: true }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  if (screenshot) await page.screenshot({ path: screenshot + "/study-desktop-dark.png", fullPage: true });

  const remove = page.getByRole("button", { name: "Delete Circuits.txt" });
  await remove.click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(remove).toBeFocused();
  await expect(page.locator("dialog[aria-labelledby=delete-study-title]")).not.toContainText("Circuits.txt");
  await remove.click();
  await page.getByRole("button", { name: "Delete document", exact: true }).click();
  await expect(page.getByText("Document deleted.")).toBeVisible();
  await expect(page.locator("dialog[aria-labelledby=delete-study-title]")).not.toContainText("Circuits.txt");
  await expect(page.getByLabel("Study document", { exact: true })).toBeFocused();
  await expect(page.getByText("No study documents yet.")).toBeVisible();
  expect((await page.request.get(gateway + "/" + saved.id + "/pages/1")).status()).toBe(404);
});

test("unsupported files stay local and unreadable sources never open", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/study");
  const input = page.getByLabel("Study document", { exact: true });
  const upload = page.getByRole("button", { name: "Upload document" });
  await input.setInputFiles({ ...file, name: "unsafe.exe" });
  await upload.click();
  await expect(page.getByText(/Choose a nonempty/)).toBeVisible();
  expect(await (await page.request.get(gateway)).json()).toEqual([]);
  if (process.env.STUDY_SCREENSHOTS) await page.screenshot({ path: process.env.STUDY_SCREENSHOTS + "/rejected.png", fullPage: true });
  await input.setInputFiles({ name: "broken.pdf", mimeType: "application/pdf", buffer: Buffer.from("%PDF-1.4\ninvalid\n%%EOF") });
  await upload.click();
  await expect(page.getByText("Extraction failed")).toBeVisible();
  await expect(page.getByRole("button", { name: "Preview broken.pdf" })).toHaveCount(0);
});

function twoPages() {
  const objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Count 2 /Kids [3 0 R 4 0 R] >>",
    ...[6, 7].map((id) => "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 300] /Resources << /Font << /F1 5 0 R >> >> /Contents " + id + " 0 R >>"),
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ...["Current flows", "Voltage differs"].map((text) => {
      const body = "BT /F1 12 Tf 10 10 Td (" + text + ") Tj ET\n";
      return "<< /Length " + body.length + " >>\nstream\n" + body + "endstream";
    }),
  ];
  let pdf = "%PDF-1.4\n";
  let table = "xref\n0 8\n0000000000 65535 f \n";
  objects.forEach((body, index) => {
    table += String(pdf.length).padStart(10, "0") + " 00000 n \n";
    pdf += (index + 1) + " 0 obj\n" + body + "\nendobj\n";
  });
  return Buffer.from(pdf + table + "trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n" + pdf.length + "\n%%EOF\n");
}

test("page identity survives refresh and source handoffs stay private", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/study");
  await page.getByLabel("Study document", { exact: true }).setInputFiles({
    name: "Circuit.pdf", mimeType: "application/pdf", buffer: twoPages(),
  });
  await page.getByRole("button", { name: "Upload document" }).click();
  await expect(page.getByText("Current flows", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Next page" }).press("Enter");
  await expect(page.getByText("Voltage differs", { exact: true })).toBeVisible();
  const address = page.url();
  expect(address).toContain("&page=2");
  await page.reload();
  await expect(page.getByText("Voltage differs", { exact: true })).toBeVisible();
  const id = new URL(address).searchParams.get("document");
  await page.getByRole("link", { name: "Ask a question" }).click();
  await expect(page.getByText("Selected document · Circuit.pdf")).toBeVisible();
  await page.getByLabel("What are you studying?").fill("What is voltage?");
  await page.getByLabel("Conversation title").fill("Circuits");
  await page.getByRole("button", { name: "Create conversation" }).click();
  await expect(page.getByLabel("Your question")).toHaveValue("What is voltage?");
  await expect(page.getByRole("checkbox", { name: "Circuit.pdf" })).toBeChecked();
  await page.goto(address);
  await page.getByRole("link", { name: "Create notes" }).click();
  await expect(page.getByRole("checkbox", { name: "Circuit.pdf" })).toBeChecked();
  await page.goto(address);
  await page.getByRole("link", { name: "Plan a diagram" }).click();
  await expect(page.getByLabel("Source", { exact: true })).toHaveValue(id!);
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/\/auth\/login$/);
  await signIn(page, "integration+" + crypto.randomUUID() + "@example.test");
  await page.goto(address);
  await expect(page.getByText("The cited document is unavailable.")).toBeVisible();
  await expect(page.getByText("Voltage differs")).toHaveCount(0);
  expect((await page.request.get(gateway + "/" + id + "/pages/2")).status()).toBe(404);
});
