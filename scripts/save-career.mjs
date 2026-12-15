// Creates (or, with ENTRY_ID set, updates) a DISABLED career entry (section "All careers", id 10, entry type 26)
// from payloads/careers/<slug>.json. Usage: node scripts/save-career.mjs payloads/careers/global-epr-project-manager.json
import { launch } from './lib.mjs';
import fs from 'node:fs';
const P = JSON.parse(fs.readFileSync(process.argv[2]));
const fields = { heroIntroduction: P.heroIntroduction, jobLocation: P.jobLocation || '',
  salaryMin: P.salaryMin ?? '', salaryMax: P.salaryMax ?? '', excerpt: P.excerpt || '',
  seo: { titleRaw: { 1: P.seoTitle || P.title }, description: P.seoDescription || '' } };
const payload = { sectionId: P.sectionId || 10, typeId: P.typeId || 26, title: P.title, slug: P.slug,
  enabled: false, enabledForSite: false, fields };
if (process.env.ENTRY_ID) payload.entryId = process.env.ENTRY_ID;
const { browser, page } = await launch({ write: /actions\/entries\/save-entry/ });
await page.goto('https://www.ecoveritas.com/admin/entries', { waitUntil: 'domcontentloaded' });
await page.waitForFunction(() => window.Craft && Craft.sendActionRequest);
const res = await page.evaluate(async (data) => {
  try { const r = await Craft.sendActionRequest('POST', 'entries/save-entry', { data }); const d = r.data;
    return { id: d.id ?? d.entry?.id, cpEditUrl: d.cpEditUrl ?? d.entry?.cpEditUrl, msg: d.message }; }
  catch (e) { return { error: e.message, data: JSON.stringify(e.response?.data?.errors ?? e.response?.data).slice(0, 1500) }; }
}, payload);
console.log(JSON.stringify(res));
await browser.close();
