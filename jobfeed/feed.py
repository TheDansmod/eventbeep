"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = list(map(int, re.findall(r"\d+", e)))
    return min(nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def clean_url(url):
    """URL with utm_* tracking params and the #fragment removed."""
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith("utm_")]
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + cleaned URL)."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().lower(), j["title"].strip().lower(), normalize_city(j["city"]), clean_url(j["url"]))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([jb for jb in jobs if is_fresher(jb)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title substring and return newest first."""
    results = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        target = normalize_city(city)
        results = [j for j in results if j["city"] == target]
    if role_contains and role_contains.strip():
        q = role_contains.strip().lower()
        results = [j for j in results if q in j["title"].lower()]
    return sorted(results, key=lambda j: (j["posted_on"], j["id"]), reverse=True)
