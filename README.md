# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## Run locally
`python -m jobfeed.server` serves the page at http://localhost:8000/ and the API at `/jobs?city=Pune&q=analyst` (`all=1` includes non-fresher posts).

## Deploy to Vercel
Vercel's Python runtime finds `app.py` at the repo root, which exposes the WSGI `app` from `jobfeed/server.py`. That single function serves `/`, `/jobs` and `/health`. It needs no dependencies, build step or `vercel.json`.
1. Push to GitHub and import the repo at vercel.com/new, or run `vercel --prod` from the repo root. Keep the defaults.
2. Check `<url>/` and `<url>/jobs?city=Pune&q=analyst`.
