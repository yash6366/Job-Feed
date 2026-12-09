**What broke**
- `min_years` read the last number ("0-2 yrs" → 2), so 0–2 and 1–3 year posts were wrongly dropped; `normalize_city` matched aliases case-sensitively ("Bangalore" stayed "Bangalore").
- `dedupe` compared raw strings, so "DATA ANALYST"/"pune" and `?utm_source=feed` re-posts survived; `fresher_feed` deduped before filtering, so a senior post could hide a fresher one.
**What I changed**
- `min_years` takes the smallest number; city lookup ignores case/whitespace; `dedupe` matches company+title+city case-insensitively (with aliases) or the URL minus `utm_*`/`fbclid`/`gclid`/`ref`.
- `fresher_feed` filters first, then dedupes (164 → 176 posts); `load()` resolves the data path from the repo and reads UTF-8.
- Added `search()` (alias-aware city, case-insensitive title match, newest first) + stdlib `GET /jobs?city=&q=` server, a mobile-first page at `/`, and 6 tests.
**What I threw away**
- Flask/FastAPI (no new dependencies needed) and URL-only dedupe (more accurate here, but breaks the documented company+title+city rule; ~56 distinct posts still merge under it).
