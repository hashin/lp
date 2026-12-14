#!/usr/bin/env python3
"""Regenerate the site shell around the essays.

Essay body text lives inside <div class="essay-body"> ... </div> of each file in
essays/ and is copied through byte-for-byte; only the surrounding page chrome is
rebuilt. To add an essay: write its HTML (copy essays/template.html), add an
entry to ESSAYS below (newest first, with its publish date), then run:  python3 tools/build.py
"""
import datetime, html, pathlib, re

def fmt(d):
    return datetime.date.fromisoformat(d).strftime("%b %d, %Y")

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIL = "mailto:mail@hashin.me?subject=From%20Have%20You%20Met%20Hashin?"

# ---------------------------------------------------------------- content ----
ESSAYS = [  # newest first
    dict(slug="the-seductive-charm-of-do-aur-do-pyaar", date="2024-12-15", no="04", cat="film", catl="Film Essay",
         list_title="The Seductive charm that worked for Do aur Do Pyaar.",
         sub="Yesterday evening, I skipped my gym session to watch this movie called “Do aur Do Pyaar” (Two plus two equals love).",
         mins=9, cover="do-aur-do-pyaar.svg", icon="hearts"),
    dict(slug="song-in-movies-that-live-long", date="2023-03-04", no="03", cat="music", catl="Film Essay",
         list_title="A study of songs in movies that live long – Part 1",
         sub="Songs in Indian movies have an interesting story to tell.",
         mins=10, cover="song-in-movies.svg", icon="note"),
    dict(slug="what-was-so-special-about-minnaram", date="2022-06-27", no="02", cat="film", catl="Film Essay",
         list_title="What made Minnaram, 1994, work?",
         sub="Minnaram happened to me when I was a kid.",
         mins=7, cover="minnaram.svg", icon="bolt"),
    dict(slug="kannathil-muthamittal", date="2022-03-30", no="01", cat="film", catl="Film Essay",
         list_title="Thoughts on Kannathil Muthamittal, 2002",
         sub="A few movies have moved me the way Kannathil Muthamittal has done.",
         mins=6, cover="kannathil-muthamittal.svg", icon="dove"),
]
FILES = {
    "the-seductive-charm-of-do-aur-do-pyaar": "the-seductive-charm-of-do-aur-do-pyaar.html",
    "song-in-movies-that-live-long": "song-in-movies-that-live-long.html",
    "kannathil-muthamittal": "kannathil-muthamittal.html",
    "what-was-so-special-about-minnaram": "what-was-so-special-about-minnaram.html",
}

# ------------------------------------------------------------- pixel art -----
PIX = {
 "logo": """
..###.....###..
.#####...#####.
###############
###.#######.###
###############
.#############.
..##.##.##.##..
..#...#.#...#..""",
 "hearts": """
................
..##.##.........
.#######........
.#######.##.##..
..#####.#######.
...###..#######.
....#....#####..
..........###...
...........#....
................
.#.#.#.#.#.#.#..
................""",
 "note": """
................
.......########.
.......########.
.......#......#.
.......#......#.
.......#......#.
.......#......#.
....####...####.
...#####..#####.
...#####..#####.
....###....###..
................""",
 "dove": """
................
..........##....
.........####...
....##...##.#...
...####.####....
..#########.....
.##########.....
.....######.....
......####......
.......#.#......
......#...#.....
................""",
 "bolt": """
................
.........####...
........####....
.......####.....
......####......
.....########...
....########....
.......####.....
......###.......
.....##.........
....#...........
................""",
}

def pixel_svg(name, cls="", label=None):
    rows = [r for r in PIX[name].strip("\n").split("\n")]
    w, h = max(len(r) for r in rows), len(rows)
    rects = "".join(f'<rect x="{x}" y="{y}" width="1" height="1"/>'
                    for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#")
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" {aria} shape-rendering="crispEdges">'
            f'{rects}</svg>')

# ------------------------------------------------------------------ shell ----
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '    <link href="https://fonts.googleapis.com/css2?family=Geist:ital,wght@0,300..700;1,300..700'
         '&family=Geist+Mono:wght@300..600&display=swap" rel="stylesheet">')
THEME_BOOT = ('<script>try{var s=localStorage.getItem("scheme");'
              'if(s)document.documentElement.setAttribute("data-scheme",s)}catch(e){}</script>')
CHEV = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'

SOCIAL = [("LinkedIn", "https://linkedin.com/in/hashinjithu"),
          ("GitHub", "https://github.com/hashin"),
          ("Instagram", "https://instagram.com/hashin.jithu"),
          ("YouTube", "https://youtube.com/hashinjithu")]

def nav(base, current):
    def a(key, label, href, cur, ext=False):
        t = ' target="_blank" rel="noopener"' if ext else ""
        c = ' aria-current="page"' if cur else ""
        return f'<a href="{href}"{t}{c}><span class="k">[{key}]</span>{label}</a>'
    links = "\n        ".join([
        a("H", "Home", f"{base}index.html", current == "home"),
        a("E", "Essays", f"{base}index.html#essays", current == "essay"),
        a("P", "Epilogue", f"{base}index.html#epilogue", False),
        a("B", "Blog", "https://blog.hashin.me", False, True)])
    menu = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}<span>↗</span></a></li>' for n, u in SOCIAL)
    panel = "".join(f'<a href="{h}">{l}</a>' for l, h in [
        ("Home", f"{base}index.html"), ("Essays", f"{base}index.html#essays"),
        ("Epilogue", f"{base}index.html#epilogue"), ("Blog ↗", "https://blog.hashin.me"), ("Email", MAIL)])
    return f'''<header class="nav grid">
      <a class="nav-brand" href="{base}index.html" aria-label="Have you met Hashin? — home">{pixel_svg("logo")}</a>
      <nav class="nav-links" aria-label="Primary">
        {links}
      </nav>
      <div class="nav-cta">
        <button class="btn" type="button" aria-haspopup="true" aria-expanded="false">Say hello {CHEV}</button>
        <ul class="dd-menu"><li><a href="{MAIL}">Email<span>↗</span></a></li>{menu}</ul>
      </div>
      <button class="nav-burger" type="button" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    </header>
    <div class="nav-panel">{panel}</div>'''

def footer(base):
    soc = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in SOCIAL)
    return f'''<footer class="footer">
      <div class="grid">
        <div class="fb-brand">
          <div class="wm">haveyoumethash.in</div>
          <span class="cc">&copy; Hashin Jithu</span>
          <div class="legal"><a href="{base}index.html#essays">Essays</a><button type="button" data-theme-toggle>Light / dark</button><button type="button" data-keys>Shortcuts</button></div>
        </div>
        <div class="fb-cols">
          <ul><li><a href="{base}index.html">Home</a></li><li><a href="{base}index.html#essays">Essays</a></li><li><a href="{base}index.html#epilogue">Epilogue</a></li><li><a href="https://blog.hashin.me" target="_blank" rel="noopener">Blog</a></li></ul>
          <ul>{soc}</ul>
        </div>
        <div class="fnews">
          <div class="label em-l">Write to me</div>
          <a class="em" href="{MAIL}">mail@hashin.me <span class="arr">→</span></a>
          <p>I don't know who you are, but you are adviced to email me.</p>
        </div>
      </div>
      <div class="space" aria-hidden="true"><canvas></canvas>{pixel_svg("logo", "buddy")}</div>
    </footer>
    <div id="toast" role="status" aria-live="polite"></div>
    <button class="kbd-hint" type="button" data-keys>Press ? for shortcuts</button>
    <div class="keys" role="dialog" aria-label="Keyboard shortcuts">
      <div class="keys-card">
        <div class="win-bar"><span>KEYBOARD SHORTCUTS</span><button type="button" data-keys aria-label="Close">ESC</button></div>
        <dl>
          <dt><kbd>H</kbd></dt><dd>Home</dd><dt><kbd>E</kbd></dt><dd>All essays</dd>
          <dt><kbd>P</kbd></dt><dd>Epilogue</dd><dt><kbd>B</kbd></dt><dd>Blog</dd>
          <dt><kbd>M</kbd></dt><dd>Email me</dd><dt><kbd>S</kbd></dt><dd>Search essays (home)</dd>
          <dt><kbd>J</kbd>/<kbd>K</kbd></dt><dd>Move through essays (home)</dd>
          <dt><kbd>[</kbd>/<kbd>]</kbd></dt><dd>Previous / next essay</dd>
          <dt><kbd>T</kbd></dt><dd>Back to top</dd><dt><kbd>L</kbd></dt><dd>Light / dark mode</dd>
        </dl>
      </div>
    </div>
    <script src="{base}site.js" defer></script>'''

def head(title, base, extra="", desc=None):
    d = f'\n    <meta name="description" content="{html.escape(desc)}">' if desc else ""
    return f'''<head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1">{d}
    {extra}<title>{title}</title>
    {THEME_BOOT}
    {FONTS}
    <link rel="stylesheet" href="{base}style.css"/>
    <link rel="icon" href="{base}img/icon.png" type="image/png">
  </head>'''

# ------------------------------------------------------------------- home ----
def build_home():
    src = (ROOT / "index.html").read_text()
    rows = []
    for i, e in enumerate(ESSAYS):
        search = html.escape((e["list_title"] + " " + e["sub"] + " " + e["catl"]).lower())
        if i == 0:
            rows.append(f'''<li class="post feat stag" style="--i:{i}" data-cat="{e["cat"]}" data-search="{search}">
              <a href="essays/{FILES[e["slug"]]}">
                <div class="feat-tile"><img src="img/covers/{e["cover"]}" alt=""></div>
                <div class="feat-body">
                  <div class="feat-meta"><span class="chip solid">Latest</span><span class="chip">{e["catl"]}</span><time class="feat-date" datetime="{e["date"]}">{fmt(e["date"])}</time></div>
                  <div class="p-title">{e["list_title"]}</div>
                  <div class="feat-excerpt">{e["sub"]}</div>
                </div>
                <span class="p-time">{e["mins"]} min</span>
              </a>
            </li>''')
        else:
            rows.append(f'''<li class="post stag" style="--i:{i}" data-cat="{e["cat"]}" data-search="{search}">
              <a href="essays/{FILES[e["slug"]]}">
                <span class="p-lead">{pixel_svg(e["icon"], "row-pxg")}<time class="p-no" datetime="{e["date"]}">{fmt(e["date"])}</time></span>
                <span class="p-title">{e["list_title"]}</span>
                <span class="p-time">{e["mins"]} min</span>
              </a>
            </li>''')
    rows = "\n            ".join(rows)

    epi = re.search(r'<div class="epilogue-card">(.*?)</div>', src, re.S)
    if epi:
        paras = re.findall(r"<p>(.*?)</p>", epi.group(1), re.S)
    else:  # already rebuilt: read from new structure
        paras = re.findall(r'<p data-n="\d+">(.*?)</p>', src, re.S)
    epi_html = "\n            ".join(f'<p data-n="0{i+1}">{p}</p>' for i, p in enumerate(paras))
    soc = "\n              ".join(
        f'<li><a href="{u}" target="_blank" rel="noopener"><span>{n}</span><span class="m">{u.split("//")[1]}</span><span class="arr">↗</span></a></li>'
        for n, u in SOCIAL)

    out = f'''<!DOCTYPE html>
<html lang="en" data-pg="home">
  {head("Hashin Jithu", "", '<meta name="keywords" content="Hashin Jithu, Hashin, Jithu, HashinJithu, Have you met Hashin">' + chr(10) + '    <meta name="author" content="Hashin Jithu">' + chr(10) + '    ', "Have you met Hashin?")}

  <body>
    {nav("", "home")}

    <main class="home-main">
      <section class="grid" id="essays" aria-label="Essays">
        <div class="rail">
          <div class="rail-sticky">
            <h1 class="hero-title" id="heading"><span class="typed" data-text="Have you met Hashin?">Have you met Hashin?</span><span class="caret" aria-hidden="true"></span></h1>
            <p class="rail-sub stag" style="--d:200ms">I love to write.</p>
            <p class="rail-sub stag" style="--d:260ms">You can read my blog <a href="https://blog.hashin.me" target="_blank">here</a>. This page is more about stuff I care about enough to write, but is somewhat removed from my other literary pursuits.</p>
            <a class="rail-cta stag" style="--d:320ms" href="{MAIL}" target="_blank">I don't know who you are, but you are adviced to email me <span class="arr">→</span></a>
          </div>
        </div>

        <div class="feed">
          <div class="feed-bar stag">
            <div class="tabs" role="tablist" aria-label="Filter essays">
              <button type="button" role="tab" aria-selected="true" data-cat="all">All</button>
              <button type="button" role="tab" aria-selected="false" data-cat="film">Cinema</button>
              <button type="button" role="tab" aria-selected="false" data-cat="music">Music</button>
            </div>
            <label class="search"><span class="k">[S]</span><span class="sr-only">Search essays</span><input id="q" type="search" placeholder="Search" autocomplete="off"></label>
          </div>
          <ul class="posts">
            {rows}
          </ul>
          <div class="empty">No essays match that search.</div>
          <div class="feed-foot"><span class="feed-count">{len(ESSAYS)} essays</span><span>Press J / K to browse</span></div>
        </div>
      </section>

      <section class="grid section reveal" id="epilogue">
        <div class="section-head">
          <h2>Epilogue</h2>
          <p>On this page, and why it is still here.</p>
        </div>
        <div class="section-body epilogue">
            {epi_html}
        </div>
      </section>

      <section class="grid section reveal" id="social">
        <div class="section-head">
          <h2>Social Media</h2>
          <p>You can find me on:</p>
        </div>
        <div class="section-body">
          <ul class="links-list">
              {soc}
          </ul>
        </div>
      </section>
    </main>

    {footer("")}
  </body>
</html>
'''
    (ROOT / "index.html").write_text(out)

# --------------------------------------------------------------- articles ----
def extract(src):
    m = re.search(r'<div class="essay-body">\n?(.*?)\n\s*</div>\s*\n\s*<footer class="(?:essay-footer|a-end)', src, re.S)
    if not m:
        m = re.search(r'<div class="essay-body">\n?(.*?)\n\s*</div><!-- /essay-body -->', src, re.S)
    if not m:
        raise SystemExit("could not find essay body")
    title = re.search(r'<h1[^>]*>(.*?)</h1>', src, re.S).group(1).strip()
    og = re.findall(r'(<meta property="og:[^>]+>)', src)
    return m.group(1), title, og

def build_article(path, e, prev, nxt, template=False):
    src = path.read_text()
    body, title, og = extract(src)
    base = "../"
    og_html = "\n    ".join(og) + "\n    " if og else ""
    mins = f'{e["mins"]} min' if e else "X min"
    pub = f'<time datetime="{e["date"]}">{fmt(e["date"])}</time>' if e else "Mon DD, YYYY"
    if e:
        og = og + [f'<meta property="article:published_time" content="{e["date"]}" />']
    cover = f'<img src="../img/covers/{e["cover"]}" alt="">' if e else ""
    sub = f'<p class="a-sub">{e["sub"]}</p>' if e else ""
    cat = e["catl"] if e else "Film Essay"
    pn = ""
    if prev or nxt:
        p = f'<a class="prev" href="{FILES[prev["slug"]]}"><span class="label">[ Previous</span><span class="t">{prev["list_title"]}</span></a>' if prev else ""
        n = f'<a class="next" href="{FILES[nxt["slug"]]}"><span class="label">Next ]</span><span class="t">{nxt["list_title"]}</span></a>' if nxt else ""
        pn = f'<nav class="pn" aria-label="More essays">{p}{n}</nav>'
    out = f'''<!DOCTYPE html>
<html lang="en" data-pg="essay">
  {head(title, base, og_html)}

  <body>
    <div class="topbar" aria-hidden="true"></div>
    {nav(base, "essay")}

    <main>
      <article>
        <header class="a-head grid">
          <div class="a-head-in">
            <div class="a-tile">{cover}</div>
            <span class="chip a-chip">{cat}</span>
            <h1 class="a-title" id="heading-1">{title}</h1>
            {sub}
            <dl class="a-meta">
              <div><dt class="label">Author</dt><dd>Hashin Jithu</dd></div>
              <div><dt class="label">Category</dt><dd>{cat}</dd></div>
              <div><dt class="label">Published</dt><dd>{pub}</dd></div>
              <div><dt class="label">Reading time</dt><dd>{mins}</dd></div>
            </dl>
          </div>
        </header>
        <hr class="a-rule">

        <div class="a-main grid">
          <aside class="a-rail" aria-label="Reading progress">
            <div class="a-rail-in">
              <p class="a-rail-title">{title}</p>
              <div class="label">Tree</div>
              <ul class="tree"></ul>
              <div class="meter-row"><div class="meter" role="presentation"><i></i></div><span class="meter-pct">00%</span></div>
              <div class="label a-readtime">{mins} read</div>
              <div class="share">
                <div class="label">Share</div>
                <ul>
                  <li><a href="#" data-share="x" target="_blank" rel="noopener">X.com</a></li>
                  <li><a href="#" data-share="linkedin" target="_blank" rel="noopener">LinkedIn</a></li>
                  <li><a href="#" data-share="whatsapp" target="_blank" rel="noopener">WhatsApp</a></li>
                  <li><a href="#" data-share="email">Email</a></li>
                  <li><button type="button" data-copy-url>Copy URL</button></li>
                  <li><button type="button" data-copy-text>Copy text</button></li>
                </ul>
              </div>
            </div>
          </aside>

          <div class="prose">
            <div class="essay-body">
{body}
            </div><!-- /essay-body -->

            <footer class="a-end">
              <p>Comments can be mailed to <a href="{MAIL}" target="_blank">mail@hashin.me</a></p>
              {pn}
            </footer>
          </div>
        </div>
      </article>
    </main>

    {footer(base)}
    <script>
      (function(){{var u=encodeURIComponent(location.href.split("#")[0]),t=encodeURIComponent(document.title);
      var m={{x:"https://x.com/intent/post?url="+u+"&text="+t,linkedin:"https://www.linkedin.com/sharing/share-offsite/?url="+u,
      whatsapp:"https://wa.me/?text="+t+"%20"+u,email:"mailto:?subject="+t+"&body="+u}};
      document.querySelectorAll("[data-share]").forEach(function(a){{a.href=m[a.getAttribute("data-share")]}});}})();
    </script>
  </body>
</html>
'''
    path.write_text(out)

def main():
    build_home()
    ess = ESSAYS
    for i, e in enumerate(ess):
        newer = ess[i - 1] if i > 0 else None
        older = ess[i + 1] if i + 1 < len(ess) else None
        build_article(ROOT / "essays" / FILES[e["slug"]], e, older, newer)
    build_article(ROOT / "essays" / "template.html", None, None, None, template=True)
    print("built", len(ess), "essays + home + template")

if __name__ == "__main__":
    main()
