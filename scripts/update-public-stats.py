import json
import os
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime, timezone
from xml.sax.saxutils import escape

user = os.environ["GITHUB_REPOSITORY_OWNER"]
token = os.environ["GITHUB_TOKEN"]

def get(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "profile-stats"
    })
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

profile = get("/users/" + user)
repos = []
page = 1
while True:
    batch = get(f"/users/{user}/repos?type=owner&per_page=100&page={page}")
    repos.extend(r for r in batch if not r["private"])
    if len(batch) < 100:
        break
    page += 1

def search_count(kind):
    q = urllib.parse.urlencode({"q": f"author:{user} is:{kind} is:public", "per_page": 1})
    return get("/search/issues?" + q)["total_count"]

values = [profile["followers"], len(repos), sum(r["stargazers_count"] for r in repos), search_count("pr"), search_count("issue")]
date = datetime.now(timezone.utc)
for lang in ("pt", "en"):
    title = "Estatísticas públicas" if lang == "pt" else "Public GitHub statistics"
    labels = ["Seguidores", "Repositórios públicos", "Estrelas recebidas", "Pull requests públicos", "Issues públicas"] if lang == "pt" else ["Followers", "Public repositories", "Stars received", "Public pull requests", "Public issues"]
    foot = ("Atualizado em " + date.strftime("%d/%m/%Y")) if lang == "pt" else ("Updated " + date.strftime("%Y-%m-%d"))
    rows = "".join(f'<circle cx="30" cy="{64+i*25}" r="3.5" fill="#79a9dc"/><text x="44" y="{69+i*25}" fill="#d6e2ef" font-size="14">{escape(label)}</text><text x="390" y="{69+i*25}" text-anchor="end" fill="#e6edf3" font-size="15" font-weight="700">{value}</text>' for i, (label, value) in enumerate(zip(labels, values)))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="218" viewBox="0 0 420 218" role="img"><title>{title}</title><rect x=".5" y=".5" width="419" height="217" rx="10" fill="#101923" stroke="#30435a"/><g font-family="Arial,sans-serif"><text x="26" y="33" fill="#79a9dc" font-size="19" font-weight="700">{title}</text>{rows}<text x="26" y="203" font-size="10" fill="#91a7c3">{foot} · GitHub API</text></g></svg>'
    Path(f"assets/public-stats-{lang}.svg").write_text(svg, encoding="utf-8")
