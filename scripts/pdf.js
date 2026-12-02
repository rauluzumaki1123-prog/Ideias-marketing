// Converte um HTML em PDF A4 usando o Chromium do Playwright.
// Uso: node scripts/pdf.js entrada.html saida.pdf
const { chromium } = require("playwright");
const path = require("path");

(async () => {
  const [entrada, saida] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + path.resolve(entrada), { waitUntil: "networkidle" });
  await page.pdf({ path: saida, format: "A4", printBackground: true,
                   margin: { top: "14mm", bottom: "14mm", left: "12mm", right: "12mm" } });
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
