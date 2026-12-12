"""Collect art jobs from public feeds into site/jobs.json. Standard library only."""
import json, os, re, html, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

# Edit these words to widen or narrow each category (regular expressions, any case).
CATEGORIES = {
    "NFT art": r"\bnfts?\b|\bpfp\b|web3 (artist|illustrat|design)|crypto art|generative art|collectibles? artist",
    "Character design": r"character (design|art|concept|illustrat)|\bmascot|concept artist|creature design|vtuber|2d (game )?artist|\billustrator\b",
    "Clothing artwork": r"apparel|clothing|streetwear|t-?shirt|\btees?\b|hoodie|merch(andise)? (design|art)|textile|(print|surface pattern) design|garment|fashion (design|illustrat)",
}
AGENT = "art-jobs-board/1.0 (personal job board)"
KEEP_DAYS = 21
NOW = datetime.now(timezone.utc)

def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def text(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(s or ""))).strip()

def iso(s):
    if not s:
        return NOW.isoformat()
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        try:
            d = parsedate_to_datetime(s)
        except (ValueError, TypeError):
            return NOW.isoformat()
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).isoformat()

def job(source, title, url, date, company="", location="", extra=""):
    return dict(source=source, title=text(title), url=url or "", date=iso(date),
                company=text(company), location=text(location), extra=text(extra))

def remoteok():
    for j in json.loads(get("https://remoteok.com/api"))[1:]:
        yield job("Remote OK", j.get("position"), j.get("url"), j.get("date"), j.get("company"),
                  j.get("location"), " ".join(j.get("tags") or []) + " " + (j.get("description") or ""))

def jobicy():
    for j in json.loads(get("https://jobicy.com/api/jobs?count=100"))["jobs"]:
        yield job("Jobicy", j.get("jobTitle"), j.get("url"), j.get("pubDate"), j.get("companyName"),
                  j.get("jobGeo"), j.get("jobDescription") or j.get("jobExcerpt"))

def weworkremotely():
    root = ET.fromstring(get("https://weworkremotely.com/categories/remote-design-jobs.rss"))
    for i in root.iter("item"):
        yield job("We Work Remotely", i.findtext("title"), i.findtext("link"), i.findtext("pubDate"),
                  location=i.findtext("region"), extra=i.findtext("description"))

# X (Twitter) charges for every post returned, so it is checked less often and in small batches.
X_QUERY = ('(hiring OR "looking for") ("character designer" OR "character artist" OR "NFT artist" '
           'OR "clothing designer" OR "apparel designer" OR "streetwear designer") '
           '-"for hire" -"hire me" -is:retweet -is:reply lang:en')

def x_posts(state):
    params = {"query": X_QUERY, "max_results": 10, "tweet.fields": "created_at"}
    newest = state.get("since_id")
    last = state.get("last")
    if newest and last and NOW - datetime.fromisoformat(last) < timedelta(days=6):
        params["since_id"] = newest   # never pay for the same post twice
    url = "https://api.x.com/2/tweets/search/recent?" + urllib.parse.urlencode(params)
    data = json.loads(get(url, {"Authorization": "Bearer " + os.environ["X_BEARER_TOKEN"]}))
    state["last"] = NOW.isoformat()
    state["since_id"] = data.get("meta", {}).get("newest_id", newest)
    for t in data.get("data", []):
        yield job("X", t["text"], f"https://x.com/i/web/status/{t['id']}", t.get("created_at"))

def x_due(state):
    minutes = int(os.environ.get("X_INTERVAL_MINUTES") or 360)
    last = state.get("last")
    return not last or NOW - datetime.fromisoformat(last) >= timedelta(minutes=minutes - 5)

SOURCES = {"Remote OK": remoteok, "We Work Remotely": weworkremotely}
# Jobicy asks for at most one automated pass an hour, so skip it on the second half-hour run.
if NOW.minute < 30 or os.environ.get("FORCE_ALL"):
    SOURCES["Jobicy"] = jobicy

def categorise(j):
    title = [n for n, p in CATEGORIES.items() if re.search(p, j["title"], re.I)]
    if title:
        return title
    # In descriptions, only accept very specific phrases to avoid unrelated jobs.
    strict = {"NFT art": r"nft (art|collection|illustrat|artist)", "Character design": r"character (design|concept art)",
              "Clothing artwork": r"(apparel|streetwear|t-?shirt) (design|graphic|artwork)"}
    return [n for n, p in strict.items() if re.search(p, j["extra"], re.I)]

def main():
    jobs, status, x_state = {}, {}, {}
    site = os.environ.get("SITE_URL", "").rstrip("/")
    if site:   # carry over what the live site already has
        try:
            old = json.loads(get(site + "/jobs.json"))
            jobs = {j["url"]: j for j in old["jobs"]}
            status = {k: v for k, v in old.get("sources", {}).items() if k in ("Remote OK", "We Work Remotely", "Jobicy", "X")}
            x_state = old.get("x", {})
        except Exception as e:
            print("No previous data:", e)
    sources = dict(SOURCES)
    if os.environ.get("X_BEARER_TOKEN") and x_due(x_state):
        sources["X"] = lambda: x_posts(x_state)
    for name, source in sources.items():
        try:
            found = 0
            for j in source():
                cats = categorise(j)
                if cats and j["url"].startswith(("https://", "http://")):
                    j.pop("extra")
                    if len(j["title"]) > 220:
                        j["title"] = j["title"][:217] + "..."
                    jobs.setdefault(j["url"], {**j, "categories": cats})
                    found += 1
            status[name] = f"ok, {found} matches"
        except Exception as e:
            status[name] = f"failed: {e}"
        print(name, "->", status[name])
    cutoff = NOW - timedelta(days=KEEP_DAYS)
    kept = sorted((j for j in jobs.values() if datetime.fromisoformat(j["date"]) > cutoff),
                  key=lambda j: datetime.fromisoformat(j["date"]), reverse=True)
    with open("site/jobs.json", "w", encoding="utf-8") as f:
        json.dump({"updated": NOW.isoformat(), "sources": status, "x": x_state, "jobs": kept}, f, ensure_ascii=False)
    print(len(kept), "jobs saved")

if __name__ == "__main__":
    main()
