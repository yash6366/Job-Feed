import json, threading, urllib.request
from http.server import ThreadingHTTPServer

from jobfeed.feed import search, fresher_feed

JOBS = [
    {"id": "1", "company": "A", "title": "Data Analyst", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-01", "url": "u/1"},
    {"id": "2", "company": "B", "title": "Business Analyst", "city": "pune", "experience": "Fresher", "posted_on": "2026-11-05", "url": "u/2"},
    {"id": "3", "company": "C", "title": "Senior Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-09", "url": "u/3"},
    {"id": "4", "company": "D", "title": "Designer", "city": "bangalore", "experience": "Internship", "posted_on": "2026-11-03", "url": "u/4"},
    {"id": "5", "company": "B", "title": "BUSINESS ANALYST", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-05", "url": "u/2?utm_source=x"},
]

def ids(rows):
    return [r["id"] for r in rows]

def test_search_city_and_role_newest_first():
    assert ids(search(JOBS, city="Pune", role_contains="analyst")) == ["2", "1"]

def test_search_city_alias_and_case():
    assert ids(search(JOBS, city="Bangalore")) == ["4"]
    assert search(JOBS, city="bengaluru")[0]["city"] == "Bengaluru"

def test_search_fresher_only_false_includes_seniors():
    assert ids(search(JOBS, city="pune", fresher_only=False)) == ["3", "2", "1"]

def test_search_no_filters_is_whole_fresher_feed():
    assert sorted(ids(search(JOBS))) == sorted(ids(fresher_feed(JOBS)))

def test_senior_post_does_not_shadow_fresher_duplicate_key():
    senior = dict(JOBS[0], id="9", experience="3-5 years", url="u/9")
    assert ids(fresher_feed([senior, JOBS[0]])) == ["1"]

def test_http_endpoint():
    from jobfeed.server import Handler
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{srv.server_address[1]}/jobs?city=Pune&q=analyst"
        with urllib.request.urlopen(url) as r:
            assert r.status == 200
            rows = json.loads(r.read())
        assert rows and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in rows)
        assert [j["posted_on"] for j in rows] == sorted((j["posted_on"] for j in rows), reverse=True)
    finally:
        srv.shutdown()
