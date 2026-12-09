"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"fbclid", "gclid", "ref"}

DEFAULT_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=DEFAULT_DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _clean_url(url):
    """Lower-case scheme/host, drop tracking params (utm_* etc.), fragment and trailing slash."""
    if not url:
        return None
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))

def _norm(s):
    return " ".join((s or "").split()).lower()

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (ignoring case,
    whitespace and city aliases), or the same URL once tracking params are removed."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (_norm(j.get("company")), _norm(j.get("title")), normalize_city(j.get("city")).lower())
        u = _clean_url(j.get("url"))
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out

def fresher_feed(jobs):
    # Filter before deduping so a senior post can't shadow a fresher post with the same key.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Deduped, city-normalised jobs filtered by city (alias/case-insensitive) and a
    case-insensitive substring of the title, sorted newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city).lower()
        pool = [j for j in pool if j["city"].lower() == want]
    if role_contains and role_contains.strip():
        q = _norm(role_contains)
        pool = [j for j in pool if q in _norm(j["title"])]
    # ISO dates sort lexically; id as tie-breaker keeps output stable.
    return sorted(pool, key=lambda j: (j.get("posted_on") or "", j.get("id") or ""), reverse=True)
