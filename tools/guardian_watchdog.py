#!/usr/bin/env python3
"""W.O.L.F. Guardian Beacon Watchdog — Allowlisted Public Alert Ingestor."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_DOMAINS = ("missingkids.org", "api.missingkids.org", "fema.gov", "api.weather.gov")
FEEDS = [
    {
        "id": "NCMEC_GA",
        "label": "NCMEC Georgia Missing Children",
        "corridor": "GA / I-20 / I-75 / I-85",
        "url": "https://api.missingkids.org/missingkids/servlet/XmlServlet?act=rss&State=GA",
    },
]
OUT_PATH = Path("apps/guardian_beacon/beacons.json")


def is_allowed_url(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS)


def clean_text(raw: str) -> str:
    text = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"\s+", " ", text).strip()


def fetch_feed(feed: dict) -> list[dict]:
    url = feed["url"]
    if not is_allowed_url(url):
        return []
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "WOLF-Guardian-Beacon/1.0 (+https://warriorsoflightbeastmode.com)"},
    )
    items = []
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        for item in root.findall(".//item")[:25]:
            title = clean_text(item.findtext("title", ""))
            link = clean_text(item.findtext("link", ""))
            desc = clean_text(item.findtext("description", ""))
            pub_date = clean_text(item.findtext("pubDate", ""))
            if link and not is_allowed_url(link):
                continue
            if title:
                items.append(
                    {
                        "source": feed["id"],
                        "source_label": feed["label"],
                        "corridor": feed["corridor"],
                        "title": title,
                        "summary": desc[:320],
                        "official_url": link or "https://www.missingkids.org/gethelpnow/search",
                        "published": pub_date,
                    }
                )
    except Exception as exc:
        items.append(
            {
                "source": feed["id"],
                "source_label": feed["label"],
                "corridor": feed["corridor"],
                "title": "Live feed standby — use direct official NCMEC & AMBER portals below",
                "summary": f"Feed check status: {type(exc).__name__}. Direct hotlines and official search links remain active offline.",
                "official_url": "https://www.missingkids.org/gethelpnow/search",
                "published": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        )
    return items


def main() -> None:
    alerts = []
    for feed in FEEDS:
        alerts.extend(fetch_feed(feed))

    payload = {
        "entity": "W.O.L.F. Guardian Beacon",
        "domain_isolation": "STANDALONE_PUBLIC_SAFETY_ENTITY",
        "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "hotlines": [
            {
                "name": "National Human Trafficking Hotline (24/7)",
                "phone": "1-888-373-7888",
                "tel": "tel:+18883737888",
                "sms": "sms:233733?body=BEFREE",
                "sms_label": "Text BEFREE to 233733",
                "url": "https://humantraffickinghotline.org/en/chat",
            },
            {
                "name": "NCMEC 24-Hour Missing & Exploited Children Hotline",
                "phone": "1-800-843-5678",
                "tel": "tel:+18008435678",
                "sms": "",
                "sms_label": "CyberTipline Online Report",
                "url": "https://report.cybertip.org/",
            },
            {
                "name": "Childhelp National Child Abuse Hotline",
                "phone": "1-800-422-4453",
                "tel": "tel:+18004224453",
                "sms": "sms:+18004224453",
                "sms_label": "Call or Text 1-800-422-4453",
                "url": "https://www.childhelphotline.org/",
            },
            {
                "name": "FBI Tips & Immediate Danger Dispatch",
                "phone": "1-800-225-5324",
                "tel": "tel:+18002255324",
                "sms": "",
                "sms_label": "Submit Tip to FBI",
                "url": "https://tips.fbi.gov/",
            },
        ],
        "alerts": alerts,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(alerts)} beacon records to {OUT_PATH}")


if __name__ == "__main__":
    main()
