import { launch, STATE_FILE, CMS_USER, CMS_PASSWORD, IS_LIVE } from './lib.mjs';
const { browser, ctx, page } = await launch({ write: /\/admin\/login|actions\/users\/login/, state: false });
await page.goto('https://www.ecoveritas.com/admin/login', { waitUntil: 'domcontentloaded' });
// Log in through Craft's JSON login action rather than clicking the form: on Craft Cloud the control panel's
// JavaScript comes from cdn.craft.cloud, and without it the form posts no CSRF token (400 "Unable to verify").
if (IS_LIVE) {
  await page.locator('input[name=username]:visible').first().fill(CMS_USER);
  await page.locator('input[name=password]:visible').first().fill(CMS_PASSWORD);
  await page.locator('button[type=submit]:visible').first().click();
  await page.waitForURL(/\/admin\/(dashboard|entries)/, { timeout: 20000 }).catch(() => {});
} else {
const [status, body] = await page.evaluate(async ([u, p]) => {
  const si = await (await fetch('/admin/actions/users/session-info', { headers: { Accept: 'application/json' } })).json();
  const fd = new FormData();
  fd.append('CRAFT_CSRF_TOKEN', si.csrfTokenValue);
  fd.append('loginName', u);
  fd.append('password', p);
  fd.append('rememberMe', '1');
  const res = await fetch('/admin/actions/users/login', { method: 'POST', body: fd, headers: { Accept: 'application/json' } });
  return [res.status, (await res.text()).slice(0, 200)];
}, [CMS_USER, CMS_PASSWORD]);
if (status !== 200) console.log('Login failed:', status, body.replace(/"csrfTokenValue":"[^"]+"/, ''));
}
await page.goto('https://www.ecoveritas.com/admin/dashboard', { waitUntil: 'domcontentloaded' });
console.log('URL after login:', page.url());
if (/\/admin\/dashboard/.test(page.url())) await ctx.storageState({ path: STATE_FILE });
await browser.close();
