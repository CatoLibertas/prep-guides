#!/usr/bin/env python3
"""Regenerates public/feed.xml and the "What's new" list + "New" badges on public/index.html
from updates.json. Run after adding an entry to updates.json (newest first or any order).
Each entry may have "type": "new" (default) or "updated". Updated entries show as "Updated: Title" in the list and the feed, and get no "New" badge.
Usage: python3 make-feed.py [--base-url URL]   (base_url is read from updates.json if not given)"""
import json,re,sys,html,datetime,email.utils
d=json.load(open('updates.json'))
base=d.get('base_url','')
if '--base-url' in sys.argv: base=sys.argv[sys.argv.index('--base-url')+1]
if not base: sys.exit('base_url is empty: set it in updates.json to the live site address (no trailing slash).')
base=base.rstrip('/')
ups=sorted(d['updates'],key=lambda u:u['date'],reverse=True)
today=datetime.date.today()
def dt(s): return datetime.datetime.strptime(s,'%Y-%m-%d')
def rfc(s): return email.utils.format_datetime(dt(s).replace(hour=12,tzinfo=datetime.timezone.utc))
def label(u): return ('Updated: ' if u.get('type')=='updated' else '')+u['title']
def gid(u): return f"{base}/{u['file']}"+(f"#updated-{u['date']}" if u.get('type')=='updated' else '')
def pretty(s): x=dt(s); return x.strftime('%b ')+str(x.day)+x.strftime(', %Y')
e=html.escape
# feed
items=''.join(f"""  <item>
   <title>{e(label(u))}</title>
   <link>{base}/{u['file']}</link>
   <guid isPermaLink="{'false' if u.get('type')=='updated' else 'true'}">{gid(u)}</guid>
   <pubDate>{rfc(u['date'])}</pubDate>
   <description>{e(re.sub('<[^>]+>','',html.unescape(u['summary'])))}</description>
  </item>
""" for u in ups[:30])
feed=f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
 <channel>
  <title>{e(d['site_title'])}</title>
  <link>{base}/</link>
  <description>{e(d['site_description'])}</description>
  <language>en-us</language>
  <atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/>
  <lastBuildDate>{rfc(ups[0]['date'])}</lastBuildDate>
{items} </channel>
</rss>
"""
open('public/feed.xml','w').write(feed)
# home page
h=open('public/index.html').read()
lis=''.join(f'      <li><span class="when">{pretty(u["date"])}</span> <a href="{u["file"]}">{e(label(u))}</a></li>\n' for u in ups[:5])
block=f"""<!-- WHATS-NEW-START -->
  <section class="whatsnew" aria-label="What's new">
    <h2>What&rsquo;s new</h2>
    <ul>
{lis}    </ul>
    <p class="rss"><a href="feed.xml">Follow with RSS</a> (Really Simple Syndication, a feed for news readers)</p>
  </section>
  <!-- WHATS-NEW-END -->"""
if '<!-- WHATS-NEW-START -->' in h:
    h=re.sub(r'<!-- WHATS-NEW-START -->.*?<!-- WHATS-NEW-END -->',block,h,flags=re.S)
else:
    h=h.replace('<main class="wrap">\n','<main class="wrap">\n  '+block+'\n',1)
if 'rel="alternate"' not in h:
    h=h.replace('<link rel="stylesheet" href="style.css">','<link rel="alternate" type="application/rss+xml" title="Prep Guides" href="feed.xml">\n<link rel="stylesheet" href="style.css">',1)
h=h.replace('<span class="new">New</span>','')
for u in ups:
    if u.get('type')!='updated' and (today-dt(u['date']).date()).days<=14:
        h=re.sub(r'(<a class="card" href="%s">\s*<span class="tag">[^<]*</span>)'%re.escape(u['file']),r'\1 <span class="new">New</span>',h,count=1)
open('public/index.html','w').write(h)
print('ok',len(ups),'entries; base',base)
