import json
import os
import urllib.request
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from html import escape

USER = "Phpl3arn"

def api(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Phpl3arn-Portfolio"
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(
        "https://api.github.com" + path,
        headers=headers
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)

user = api(f"/users/{USER}")
repos = []
page = 1

while True:
    batch = api(f"/users/{USER}/repos?per_page=100&page={page}")
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1

repos = [r for r in repos if not r["private"]]
original = [r for r in repos if not r["fork"]]
languages = Counter(
    r["language"] for r in original
    if r["language"]
)

metrics = [
    ("Public repositories", user["public_repos"]),
    ("Original repositories", len(original)),
    ("Followers", user["followers"]),
    ("Following", user["following"]),
    ("Public stars", sum(r["stargazers_count"] for r in repos)),
    ("Member since", user["created_at"][:4])
]

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="470" viewBox="0 0 900 470">',
    '<rect width="900" height="470" rx="16" fill="#050b08"/>',
    '<rect x="1" y="1" width="898" height="468" rx="16" fill="none" stroke="#238636"/>',
    '<g font-family="monospace">',
    '<text x="30" y="40" fill="#39ff88" font-size="23">PHPL3ARN // GITHUB ANALYTICS</text>'
]

for i, (label, value) in enumerate(metrics):
    x = 30 + (i % 3) * 285
    y = 65 + (i // 3) * 100
    svg.append(
        f'<rect x="{x}" y="{y}" width="265" height="85" rx="8" fill="#0b1710" stroke="#234533"/>'
    )
    svg.append(
        f'<text x="{x+15}" y="{y+35}" fill="#39ff88" font-size="28">{value}</text>'
    )
    svg.append(
        f'<text x="{x+15}" y="{y+62}" fill="#b2c8bb" font-size="14">{escape(label)}</text>'
    )

svg.append(
    '<text x="30" y="290" fill="#39ff88" font-size="18">PRIMARY LANGUAGES BY REPOSITORY</text>'
)

for i, (language, count) in enumerate(languages.most_common(4)):
    y = 310 + i * 27
    width = int(420 * count / max(languages.values()))
    svg.append(
        f'<text x="30" y="{y+14}" fill="#d2e8da" font-size="14">{escape(language)}</text>'
    )
    svg.append(
        f'<rect x="180" y="{y}" width="{width}" height="16" rx="4" fill="#238636"/>'
    )
    svg.append(
        f'<text x="{190+width}" y="{y+14}" fill="#39ff88" font-size="13">{count}</text>'
    )

updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")
svg.append(
    f'<text x="30" y="450" font-size="12" fill="#8baf98">DATA SOURCE: GITHUB API | UPDATED: {updated} UTC</text>'
)
svg.append("</g></svg>")

Path("assets").mkdir(exist_ok=True)
Path("assets/github-analytics.svg").write_text(
    "\n".join(svg), encoding="utf-8"
)

print("GitHub analytics generated successfully.")