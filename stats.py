from base64 import b64encode
from random import Random
import json
import os
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape


def fetch(query, **variables):
    request = Request("https://api.github.com/graphql",
                      data=json.dumps(dict(query=query, variables=variables)).encode(),
                      headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                               "Content-Type": "application/json"})
    with urlopen(request, timeout=45) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError(result["errors"])
    return result["data"]["user"]


repos = []
cursor = None
while True:
    user = fetch("""
    query($after:String) {
      user(login:"MisterK-QwQ") {
        createdAt followers { totalCount }
        repositories(first:50,after:$after,privacy:PUBLIC,ownerAffiliations:OWNER) {
          pageInfo { hasNextPage endCursor }
          nodes {
            isFork stargazerCount
            languages(first:30,orderBy:{field:SIZE,direction:DESC}) {
              edges { size node { name } }
            }
          }
        }
      }
    }""", after=cursor)
    page = user["repositories"]
    repos.extend(page["nodes"])
    if not page["pageInfo"]["hasNextPage"]:
        break
    cursor = page["pageInfo"]["endCursor"]

languages = Counter()
for repo in repos:
    if not repo["isFork"]:
        for edge in repo["languages"]["edges"]:
            languages[edge["node"]["name"]] += edge["size"]

today = datetime.now(timezone.utc).date()
days = {}
for year in range(int(user["createdAt"][:4]), today.year + 1):
    activity = fetch("""
    query($start:DateTime!, $end:DateTime!) {
      user(login:"MisterK-QwQ") {
        contributionsCollection(from:$start,to:$end) {
          totalCommitContributions totalPullRequestContributions totalIssueContributions
          contributionCalendar { weeks { contributionDays { date contributionCount } } }
        }
      }
    }""", start=f"{year}-01-01T00:00:00Z", end=f"{year}-12-31T23:59:59Z")["contributionsCollection"]
    for week in activity["contributionCalendar"]["weeks"]:
        for day in week["contributionDays"]:
            if day["date"] <= today.isoformat():
                days[day["date"]] = day["contributionCount"]

print(len(repos),sum(days.values()),languages.most_common(8),activity["totalCommitContributions"])


rng = Random(42)
art = b64encode(Path("assets/crest.png").read_bytes()).decode()
svg = ["""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="856" viewBox="0 0 1000 856">
<defs>
<radialGradient id="sky" cx=".5" cy=".19" r=".62">
<stop stop-color="#5f437d"/><stop offset=".34" stop-color="#201937"/><stop offset=".78" stop-color="#0e0e1f"/><stop offset="1" stop-color="#0a0b16"/>
</radialGradient>
<linearGradient id="ice"><stop stop-color="#86ccec"/><stop offset=".5" stop-color="#d7bbff"/><stop offset="1" stop-color="#f5c3da"/></linearGradient>
<linearGradient id="fade" x2="0" y2="1"><stop stop-color="#af8cff" stop-opacity=".6"/><stop offset="1" stop-color="#9561df" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="6"/></filter>
<path id="star" d="M0 -12 Q1 -1 8 0 Q1 1 0 12 Q-1 1 -8 0 Q-1 -1 0 -12" fill="#f5eaff"/>
<style>
text{font-family:Arial,sans-serif;fill:#ece9ff}
.label{font-size:16px;letter-spacing:2px;fill:#b9b6d7}
.num{font-family:Georgia,serif;font-size:46px}
.legend{font-size:18px;fill:#dedbf4}
.tick{font-size:15px;fill:#b9b6d7}
@keyframes orbit{to{stroke-dashoffset:-336}}
@keyframes pulse{0%,100%{opacity:.25}50%{opacity:1}}
@keyframes arrive{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes draw{from{stroke-dasharray:0 1}to{stroke-dasharray:1 0}}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.orbit{animation:orbit 35s linear infinite}
.num{animation:rise 1.3s ease-out both}
.trace{animation:draw 3s ease-out both}
.grow{animation:arrive 1.8s ease-out both}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>
</defs>
<rect width="1000" height="856" rx="22" fill="url(#sky)"/>
<rect x="11" y="11" width="978" height="834" rx="15" stroke="#534765" fill="none"/>
"""]
add = svg.append


def text(x, y, value, style="label", anchor="middle"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{style}">{escape(str(value))}</text>')


def line(x, y, end, bottom, stroke="#39354e"):
    add(f'<path d="M{x} {y}L{end} {bottom}" stroke="{stroke}"/>')


for i in range(385):
    x, y = rng.randrange(24,977), rng.randrange(22,310)
    if 55<x<283 or 717<x<945:
        continue
    add(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.5,.8,1])}" fill="#dfccff" opacity="{rng.random():.2f}"/>')

for sign in [-1,1]:
    add(f'<g transform="translate(500 158) scale({sign} 1)">')
    for n in range(13):
        add(f'<path d="M60 74 Q185 {80-n*9} 225 -12 T475 {-31+n*6}" fill="none" stroke="#bd98fe" opacity=".105"/>')
    add('</g>')
    for j,(a,b) in enumerate([(145,-81),(183,27),(340,-116),(442,88),(110,108)]):
        add(f'<use xlink:href="#star" transform="translate({500+a*sign} {158+b})" style="animation:pulse {3+j}s {-j}s infinite"/>')
add("""<g transform="translate(500 154)" fill="none">
<circle r="125" stroke="#9686c0" opacity=".6"/>
<circle r="117" stroke="#d7bffa" stroke-width="5" stroke-dasharray="1 7" class="orbit"/>
<circle r="109" stroke="#bfa1e6" stroke-dasharray="70 14" class="orbit"/>
<circle r="103" fill="#0b0a18" stroke="#c2aae3"/>
<ellipse rx="200" ry="43" transform="rotate(-16)" stroke="#d0b4f4" opacity=".48"/>
<ellipse rx="200" ry="43" transform="rotate(16)" stroke="#d0b4f4" opacity=".48"/>
<circle r="100" fill="#0b0a18"/>
<use xlink:href="#star" x="-125"/><use xlink:href="#star" x="125"/>
<use xlink:href="#star" y="-125"/><use xlink:href="#star" y="125"/>
</g>""")
add(f'<image x="428" y="61" width="144" height="182" xlink:href="data:image/png;base64,{art}"/>')
add('<text x="500" y="326" text-anchor="middle" style="font:italic 34px Georgia,serif;letter-spacing:4px">MisterK-QwQ</text>')
for x,y,value,label in [(166,97,len(repos),"PUBLIC REPOS"),(166,231,sum(r["stargazerCount"] for r in repos),"STARS"),
                        (834,97,user["followers"]["totalCount"],"FOLLOWERS"),(834,231,activity["totalCommitContributions"],f"{today.year} COMMITS")]:
    text(x,y,value,"num")
    text(x,y+32,label)

streak = longest = 0
for date, count in sorted(days.items()):
    if count:
        streak += 1
    elif date != today.isoformat():
        streak = 0
    longest = max(longest,streak)
line(44,354,956,354)
for x,value,label in [(183,sum(days.values()),"ALL CONTRIBUTIONS"),(500,streak,"CURRENT STREAK"),(817,longest,"LONGEST STREAK")]:
    text(x,413,value,"num")
    text(x,446,label)
for x in (342,658):
    line(x,378,x,446)
line(44,474,956,474)
text(48,515,"CONTRIBUTIONS   /   52 WEEKS",anchor="start")
prs = activity["totalPullRequestContributions"]
issues = activity["totalIssueContributions"]
text(950,515,f"{today.year}    /    {prs} PRs    /    {issues} ISSUES","tick","end")
weekly = [sum(days.get((today-timedelta(days=i-j)).isoformat(),0) for j in range(7)) for i in range(363,0,-7)]
points = [(50+i*900/51,631-count*88/max(1,max(weekly))) for i,count in enumerate(weekly)]
for y in [543,587,631]:
    line(50,y,950,y,"#262539")
path = "M"+" L".join(f"{a:.1f} {b:.1f}" for a,b in points)
add(f'<path d="{path} L950 636 H50 Z" fill="url(#fade)"/>')
add(f'<path d="{path}" fill="none" stroke="url(#ice)" stroke-width="3" stroke-linejoin="round" pathLength="1" class="trace"/>')
for i,(a,b) in enumerate(points):
    if weekly[i] and weekly[i]>=max(weekly)*.45:
        add(f'<circle cx="{a}" cy="{b}" r="9" fill="#c398ff" filter="url(#glow)" style="animation:pulse 3s -{i}s infinite"/>')
        add(f'<circle cx="{a}" cy="{b}" r="3" fill="#fff"/>')
for i in range(0,52,10):
    text(points[i][0]+(15 if not i else 0),659,(today-timedelta(days=357-i*7)).strftime("%b"),"tick")
text(48,709,"LANGUAGES",anchor="start")
text(950,709,"PUBLIC SOURCE BYTES","tick","end")
palette = ["#bda3ff","#7fc5ed","#f6bfd2","#9cddc1","#f1d69d","#8b90ea","#e19fa0","#b1b8c7"]
total = sum(languages.values()) or 1
items = languages.most_common(8)
if len(languages)>8:
    items[-1] = ("Other",total-sum(v for _,v in items[:-1]))
add('<g transform="translate(50 728)"><g class="grow">')
offset = 0
for i,(name,size) in enumerate(items):
    width = 900*size/total
    add(f'<rect x="{offset}" width="{width}" height="10" fill="{palette[i]}"/>')
    offset += width
add('</g></g>')
for i,(name,size) in enumerate(items):
    a,b = 54+i%4*229,775+i//4*37
    add(f'<circle cx="{a}" cy="{b-6}" r="5" fill="{palette[i]}"/>')
    text(a+14,b,name,"legend","start")
    text(a+199,b,f"{100*size/total:.2f}%","tick","end")
add("</svg>")
Path("dist").mkdir(exist_ok=True)
Path("dist/observatory.svg").write_text("\n".join(svg),encoding="utf-8")
