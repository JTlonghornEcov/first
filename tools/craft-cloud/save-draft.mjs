// Saves (or updates) a named draft of an entry on the Craft Cloud site with a Custom HTML block (htmlBlock.html)
// and optional extra page-builder blocks. Never applies the draft: publishing stays with a person.
// Usage: node tools/craft-cloud/save-draft.mjs <payload.json>
//   payload: { entryId, draftId?, draftName, fields: {...}, html: "<file>", after: [ {type, fields} ] }
import fs from 'node:fs';
import { launch } from '../../scripts/lib.mjs';
const file = process.argv[2];
const P = JSON.parse(fs.readFileSync(file, 'utf8'));
const html = fs.readFileSync(P.html, 'utf8');
if (/<script|\son[a-z]+\s*=|javascript:/i.test(html)) throw new Error('no JavaScript allowed');
const blocks = [{ type: 'htmlBlock', fields: { html } }, ...(P.after || [])];
const ids = blocks.map((_, i) => 'new' + (i + 1));
const fields = { ...(P.fields || {}), pageBuilder: { sortOrder: ids, entries: Object.fromEntries(blocks.map((b, i) => [ids[i], { type: b.type, enabled: true, fields: b.fields }])) } };
const { browser, page } = await launch({ write: /actions\/elements\/save-draft/ });
await page.goto(`https://www.ecoveritas.com/admin/entries/x/${P.entryId}`, { waitUntil: 'networkidle' });
await page.waitForFunction(() => window.Craft && Craft.sendActionRequest);
const res = await page.evaluate(async (data) => {
  try { const r = await Craft.sendActionRequest('POST', 'elements/save-draft', { data }); const d = r.data;
    return { ok: true, draftId: d.element?.draftId ?? d.draftId, msg: d.message, cp: d.cpEditUrl ?? d.element?.cpEditUrl }; }
  catch (e) { return { error: e.message, data: JSON.stringify(e.response?.data).slice(0, 1500) }; }
}, { elementId: P.entryId, siteId: 1, ...(P.draftId ? { draftId: P.draftId } : {}), draftName: P.draftName, provisional: false, fields });
await browser.close();
console.log(JSON.stringify(res));
if (res.draftId && !P.draftId) { P.draftId = res.draftId; fs.writeFileSync(file, JSON.stringify(P, null, 2) + '\n'); }
