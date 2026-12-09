# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## Run locally
`python -m jobfeed.server` serves the page at http://localhost:8000/ and the API at `/jobs?city=Pune&q=analyst` (`all=1` includes non-fresher posts).

## Deploy to Vercel
`vercel.json` sends `/` to `web/index.html` and `/jobs` to the Python function `api/jobs.py`, which reuses `jobfeed/server.py`. It needs no dependencies or build step.
1. `npm i -g vercel`, then `vercel login`.
2. From the repo root run `vercel` for a preview URL, or `vercel --prod` for production. Accept the defaults; there is no framework or build command.
3. Check `<url>/jobs?city=Pune&q=analyst` and `<url>/`.

Or push the repo to GitHub and import it at vercel.com/new. No settings need to change.
