"""
common.py — small helpers shared by the market-research collectors.

Every collector writes one JSON object per line ("JSONL") to research/market/raw/<source>.jsonl
with the same fields, so the analysis script can treat all sources the same way:

  source       where the post came from (greenhouse, lever, remoteok, hn, linkedin, ...)
  source_type  ats | job_board | remote_board | startup_directory | tech_hiring_platform | community
  company, title, location, url, posted (YYYY-MM-DD or ""), description (plain text),
  salary (as written, or ""), experience (as written, or ""), remote (True/False/None)

Only the standard library is used.
"""
import html as html_lib
import json
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
RAW = ROOT / "research" / "market" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def get(url, as_json=True, timeout=25, retries=2, headers=None):
    """Download a URL. Returns parsed JSON (or text), or None on any error."""
    for attempt in range(retries + 1):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, **(headers or {})})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = response.read().decode("utf-8", errors="ignore")
                return json.loads(body) if as_json else body
        except urllib.error.HTTPError as error:
            if error.code in (429, 502, 503) and attempt < retries:
                time.sleep(3 * (attempt + 1))
                continue
            return None
        except Exception:
            if attempt < retries:
                time.sleep(1)
                continue
            return None


def strip_html(text):
    """Very simple HTML -> plain text."""
    text = html_lib.unescape(text or "")
    text = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", text)
    text = re.sub(r"<li[^>]*>", "\n- ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_lib.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n", text).strip()


def job(source, source_type, company, title, location="", url="", posted="", description="",
        salary="", experience="", remote=None, **extra):
    row = {
        "source": source, "source_type": source_type, "company": (company or "").strip(),
        "title": (title or "").strip(), "location": (location or "").strip(), "url": url or "",
        "posted": (posted or "")[:10], "description": strip_html(description)[:20000],
        "salary": salary or "", "experience": experience or "", "remote": remote,
    }
    row.update(extra)
    return row


def save(source, rows):
    path = RAW / f"{source}.jsonl"
    with open(path, "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{source}: {len(rows)} posts -> {path.relative_to(ROOT)}")
