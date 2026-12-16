# Working on the Craft Cloud staging site

The scripts in `scripts/` and `tools/` were written for the old EXP-hosted site at www.ecoveritas.com. They now work on
either site. Which one is chosen by one environment variable:

| Variable | Meaning |
| --- | --- |
| `ECOVERITAS_CMS_URL` | The site to work on, e.g. the Craft Cloud staging address. Unset means www.ecoveritas.com (live). |
| `ECOVERITAS_STAGING_CMS_USER` / `ECOVERITAS_STAGING_CMS_PASSWORD` | Optional staging login. If unset, `ECOVERITAS_CMS_USER` / `ECOVERITAS_CMS_PASSWORD` are used (the imported database carries the same users). |

How it works (`scripts/lib.mjs`):
- Every `page.goto` to `https://www.ecoveritas.com/...` is sent to `ECOVERITAS_CMS_URL` instead. Links written into
  page content are not changed, so they still point at www.ecoveritas.com, the domain the site launches on.
- The login is saved per site: `state.json` for live, `state.staging.json` for staging. Run `node scripts/login.mjs`
  once per session for whichever site you are using.
- The same safety rules apply on both sites: publishing (applying drafts), deleting and reverting stay blocked.

Not switched (still read the live site, on purpose or until needed): plain `fetch`/`curl` checks such as
`scripts/fingerprint.sh`, `scripts/check-custom-pages.mjs`, the QA link checks and the redirect hook in
`.claude/settings.json` (redirects are checked on live until the domain moves in January 2027).

The cloud environment must allow the staging host under Allowed domains, alongside www.ecoveritas.com.
