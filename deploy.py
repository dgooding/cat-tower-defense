#!/usr/bin/env python3
# Security audit Dec 16 2026: hash-based CSP (no unsafe-inline, no Google Fonts —
# fonts self-hosted from site/fonts/), HSTS/COOP/CORP, GET/HEAD only, ETag/304.
# CSP hashes are computed here from the exact site/ files at deploy time, so
# editing a page and redeploying with this script always stays consistent.
# Dry run: python3 deploy.py --dry-run  (writes worker to /tmp, prints CSPs)
# og.jpg + fonts/*.woff2 are Pages static assets (uploaded via assets/upload
# in a separate execute call, hash = blake3(base64(file)+ext)[:32]); manifest
# references them and _routes.json excludes them from the worker. Fonts moved
# out of the worker payload Dec 17 2026 (v5 room art pushed the deploy JS past
# the CLI 128KB argument limit). If a font/og file changes, update its hash
# below (pip install blake3; hash = blake3(base64(file)+ext).hexdigest()[:32]).
import base64, hashlib, json, pathlib, re, subprocess, sys, brotli
SITE = pathlib.Path(__file__).parent / "site"

def min_js(s):
    """Conservative deploy-time JS minify: strip comments, collapse
    whitespace outside strings/regex/template literals."""
    out = []; i = 0; prev = ""
    while i < len(s):
        c = s[i]
        if c in "'\"`":
            j = i + 1
            while j < len(s):
                if s[j] == "\\": j += 2; continue
                if s[j] == c: break
                j += 1
            out.append(s[i:j+1]); prev = c; i = j + 1; continue
        if c == "/" and i + 1 < len(s) and s[i+1] == "/":
            j = s.find("\n", i); i = len(s) if j < 0 else j; continue
        if c == "/" and i + 1 < len(s) and s[i+1] == "*":
            j = s.find("*/", i); i = len(s) if j < 0 else j + 2; continue
        if c == "/" and (prev == "" or prev in "(=(:,[!&|?{};+-*%<>^~"):
            j = i + 1; incls = False
            while j < len(s):
                if s[j] == "\\": j += 2; continue
                if s[j] == "[": incls = True
                elif s[j] == "]": incls = False
                elif s[j] == "/" and not incls: break
                elif s[j] == "\n": break
                j += 1
            k = j + 1
            while k < len(s) and s[k].isalpha(): k += 1
            out.append(s[i:k]); prev = "/"; i = k; continue
        if c.isspace():
            j = i
            while j < len(s) and s[j].isspace(): j += 1
            nxt = s[j] if j < len(s) else ""
            if prev and nxt and (prev.isalnum() or prev in "_$") and (nxt.isalnum() or nxt in "_$"):
                out.append(" ")
            elif prev in "+-" and nxt == prev:
                out.append(" ")
            i = j; continue
        out.append(c); prev = c; i += 1
    return "".join(out)

files = {p.name: p.read_text() for p in sorted(SITE.iterdir())
         if p.is_file() and (p.suffix in (".html", ".txt", ".webmanifest")
                             or p.name == "sw.js")}
# Batch 8 payload diet: strip block comments from shipped HTML (keep batch
# markers for live verification) — deploy arg was near the 128KB CLI limit.
for _n in list(files):
    if _n.endswith(".html"):
        files[_n] = re.sub(r"/\*(?!\s*batch\d)[\s\S]*?\*/", "", files[_n])
        files[_n] = re.sub(r"\n{3,}", "\n\n", files[_n])
        files[_n] = re.sub(r"\n[ \t]+", "\n", files[_n])  # batch9 payload diet
        # batch10 payload diet: full-line JS comments, tag gaps, CSS whitespace
        files[_n] = re.sub(r"(?m)^\s*//[^\n]*\n", "", files[_n])
        files[_n] = re.sub(r">\s+<", "><", files[_n])
        def _css(m):
            c = re.sub(r"\s*([{}:;,>])\s*", r"\1", m.group(1))
            c = re.sub(r"(?<![\w.])0px\b", "0", c)
            c = re.sub(r"(?<![\w])0\.(\d)", r".\1", c)
            return "<style>" + re.sub(r";}", "}", c) + "</style>"
        files[_n] = re.sub(r"<style[^>]*>(.*?)</style>", _css, files[_n], flags=re.S)
        files[_n] = files[_n].replace(' type="button"', "")
        files[_n] = re.sub(r"#([0-9a-fA-F])\1([0-9a-fA-F])\2([0-9a-fA-F])\3\b", r"#\1\2\3", files[_n])
        files[_n] = re.sub(r"<script([^>]*)>(.*?)</script>",
                           lambda m: "<script" + m.group(1) + ">" + min_js(m.group(2)) + "</script>",
                           files[_n], flags=re.S)
# Batch10 payload diet: icons + rarely-changing static pages are Pages
# assets (like fonts/rooms), NOT worker payload. The deploy JS fetches the
# current live copies and re-uploads them as assets inside the SAME execute
# call, so a deploy stays ONE approval card. Recorded sha256 is of the
# dieted shipped bytes; if a source file changes, update sha+key here
# (key = blake3(base64(file)+ext)[:32], pip install blake3) and the fetch
# will fail loudly instead of shipping stale content.
STATIC_ASSETS = {
 "about.html": ("6981fd8c45fa0e01274d0ba864891aa7", "7d29d488c36596287444468c7deb3bb07e0f946ad27c9a536b40ac995f123562", "text/html; charset=utf-8"),
 "privacy-policy.html": ("049fe9e0050806006e6a3586e6c5c084", "fd23405695556be75872ad0dfde1a7f155bbc8aced294ba425de3bd1a2dd75ab", "text/html; charset=utf-8"),
 "plushie-lineup.html": ("07508d90352151986a1aff7d66c0d26e", "9c0c043988b6e3c5e685ce0af98b85c970a29a35a58f738a5c59de66d2e81a40", "text/html; charset=utf-8"),
 "ads.txt": ("4a5f2a44c13e5b348fd3af6f21752a2c", "6de45a2264b20ac6236156ba28d8654aa2788af90ae0c660eb504dd643ce6c62", "text/plain; charset=utf-8"),
 "manifest.webmanifest": ("e1368e4dcd168e9d9f474bc3d772563b", "8dcd4d63b7289cb2a0afc0e189920dd4708beddec3357ac62e5af9cf3225961f", "application/manifest+json"),
 "icon-192.png": ("24f40a16ba587ce9c7678d67ea3411c7", "d89043a6eea3709f06760e18d968c3c878f3f663590826ccf21585994b669710", "image/png"),
 "icon-512.png": ("a71ae5ba2a8954e1a8a739d135aae989", "7e0fcfc0d272665d62f8e0c76fded1d508c7d5e5d3380a9ff35e1c59e96b1897", "image/png"),
}
asset_csp = {}
asset_bytes = {}
for _name in list(STATIC_ASSETS):
    if _name in files:
        asset_csp[_name] = None  # filled after csp_for defined below
        del files[_name]
fonts = {p.name: base64.b64encode(p.read_bytes()).decode()
         for p in sorted((SITE / "fonts").iterdir()) if p.is_file()}
FONT_HASHES = {"atkinson-400.woff2": "63ac03edfa2747ed47284eee112dab43",
               "atkinson-700.woff2": "7191390a19bc594f2c5ef15a59a680cd",
               "lilita-one.woff2": "87a8b29cb37d7cd23e51d195d21cbd7f"}
assert set(fonts) == set(FONT_HASHES), "font set changed: update FONT_HASHES"
rooms = {p.name: base64.b64encode(p.read_bytes()).decode()
         for p in sorted((SITE / "rooms").iterdir()) if p.is_file()}
ROOM_HASHES = {"room0.webp": "5b71e2949e5cda199901307b7cc1f690",
               "room1.webp": "29ee87704e087611c3a1d06a37298b14",
               "room2.webp": "dd165a3303ff423b385e5f1edfe9a937",
               "room3.webp": "4c9b185bae5bf4dd5a9867a37ac44360",
               "room4.webp": "d903c3497e11836bee263cab9011634b"}
assert set(rooms) == set(ROOM_HASHES), "room set changed: update ROOM_HASHES"
enemies_b64 = base64.b64encode((SITE / "enemies.webp").read_bytes()).decode()
ENEMIES_HASH = "a43aa705c0e2b2cdee2c37f42fc6acae"
cats_b64 = base64.b64encode((SITE / "cats.webp").read_bytes()).decode()
CATS_HASH = "7470adcc39e9b52d16490bb4515ada2d"

def sha256_b64(text):
    return base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()

def csp_for(html, name=""):
    scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)
    styles = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)
    script_src = " ".join(f"'sha256-{sha256_b64(s)}'" for s in scripts) or "'none'"
    style_src = " ".join(f"'sha256-{sha256_b64(s)}'" for s in styles) or "'none'"
    font_src = "'self'" if "@font-face" in html else "'none'"
    # Batch 7: counter is same-origin (/api/cat-visit + /api/stats in worker)
    connect = "'self'" if ("/api/cat-visit" in html or "/api/stats" in html) else "'none'"
    return ("default-src 'none'; "
            f"script-src {script_src}; script-src-attr 'none'; "
            f"style-src {style_src}; style-src-attr 'none'; "
            f"img-src 'self' data:; font-src {font_src}; connect-src {connect}; "
            "media-src 'none'; worker-src 'self'; manifest-src 'self'; "
            "frame-src 'none'; object-src 'none'; base-uri 'none'; "
            "form-action 'none'; frame-ancestors " +
            ("https://ilovewebgames.com https://www.ilovewebgames.com"
             if name == "tower-defense-game.html" else "'none'") +
            "; upgrade-insecure-requests")

for _name in STATIC_ASSETS:
    _raw = (SITE / _name).read_bytes() if _name.endswith(".png") else None
    if _raw is None:
        _txt = (SITE / _name).read_text()
        if _name.endswith(".html"):
            _txt = re.sub(r"/\*(?!\s*batch\d)[\s\S]*?\*/", "", _txt)
            _txt = re.sub(r"\n{3,}", "\n\n", _txt)
            _txt = re.sub(r"\n[ \t]+", "\n", _txt)
        _raw = _txt.encode()
    _src_sha = {"about.html": "a4b8df125d865ae1f80e5ad8dca53c0d79f3904bb89b9b64565b22d1b7ba1619",
                "privacy-policy.html": "0bc61118dabb61750a0c4d6fb8ab7e6a15ca3167d2e8667a88896cc5cf5dec96",
                "plushie-lineup.html": "9c0c043988b6e3c5e685ce0af98b85c970a29a35a58f738a5c59de66d2e81a40"}
    if _name in _src_sha:
        assert hashlib.sha256((SITE / _name).read_bytes()).hexdigest() == _src_sha[_name], (
            f"static asset {_name} source changed: update STATIC_ASSETS in deploy.py")
    elif not _name.endswith(".png"):
        assert hashlib.sha256(_raw).hexdigest() == STATIC_ASSETS[_name][1], (
            f"static asset {_name} changed: update STATIC_ASSETS sha+key in deploy.py")
    asset_bytes[_name] = _raw
    asset_csp[_name] = (csp_for(_raw.decode(), _name) if _name.endswith(".html")
                        else "default-src 'none'; sandbox")
NOT_FOUND = ("<!doctype html><html lang=en><head><meta charset=utf-8>"
             "<title>Not found — 9 Lives</title>"
             "<meta name=viewport content='width=device-width,initial-scale=1'>"
             "<style>body{font-family:sans-serif;text-align:center;padding:3rem}</style>"
             "</head><body><h1>🐱 404 — this tile is empty</h1>"
             "<p><a href='/'>Back to 9 Lives: Cat Tower Defense</a></p></body></html>")

# Stamp the service-worker cache version from a hash of everything shipped,
# so no deploy can forget the manual bump and strand stale art/code.
_build_src = "".join(files[k] for k in sorted(files)) + "".join(
    [FONT_HASHES[k] for k in sorted(FONT_HASHES)] +
    [ROOM_HASHES[k] for k in sorted(ROOM_HASHES)] + [ENEMIES_HASH, CATS_HASH])
BUILD_HASH = hashlib.sha256(_build_src.encode()).hexdigest()[:12]
if "sw.js" in files:
    assert "__BUILD_HASH__" in files["sw.js"], "sw.js lost its __BUILD_HASH__ placeholder"
    files["sw.js"] = files["sw.js"].replace("__BUILD_HASH__", BUILD_HASH)
    files["sw.js"] = min_js(files["sw.js"])

meta = {}
for name, text in files.items():
    meta[name] = {
        "csp": ("default-src 'none'; sandbox"
                if name.endswith((".txt", ".webmanifest", ".js"))
                else csp_for(text, name)),
        "etag": '"' + hashlib.sha256(text.encode()).hexdigest()[:32] + '"',
        "type": ("text/plain; charset=utf-8" if name.endswith(".txt")
                 else "application/manifest+json" if name.endswith(".webmanifest")
                 else "text/javascript; charset=utf-8" if name.endswith(".js")
                 else "text/html; charset=utf-8"),
        # sw.js + manifest must revalidate so PWA updates land promptly
        "cache": ("public, max-age=3600" if name.endswith(".txt")
                  else "public, max-age=0, must-revalidate"),
    }
payload = json.dumps({"files": files, "meta": meta, "notFound": NOT_FOUND,
                      "notFoundCsp": csp_for(NOT_FOUND)}).encode()
gz = brotli.compress(payload, quality=11)
B85 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+,-.:;<=>?@^_{|"
padded = gz + b"\0" * ((-len(gz)) % 4)
enc = "".join(B85[(int.from_bytes(padded[i:i+4], "big") // 85**k) % 85]
              for i in range(0, len(padded), 4) for k in (4, 3, 2, 1, 0))

worker = r'''
const B85="__B85__";const enc=__ENC__;const gzLen=__GZLEN__;
let DATA=null;
async function load(){if(DATA)return DATA;const gz=new Uint8Array(enc.length/5*4);
for(let i=0,j=0;i<enc.length;i+=5,j+=4){let v=0;for(let k=0;k<5;k++)v=v*85+B85.indexOf(enc[i+k]);gz[j]=v>>>24;gz[j+1]=v>>>16;gz[j+2]=v>>>8;gz[j+3]=v;}
const text=await new Response(new Blob([gz.slice(0,gzLen)]).stream().pipeThrough(new DecompressionStream("brotli"))).text();
DATA=JSON.parse(text);return DATA;}
const HDR={"x-content-type-options":"nosniff","referrer-policy":"same-origin","x-frame-options":"DENY",
"strict-transport-security":"max-age=31536000; includeSubDomains",
"cross-origin-opener-policy":"same-origin","cross-origin-resource-policy":"same-origin",
"permissions-policy":"camera=(),microphone=(),geolocation=(),payment=(),usb=(),serial=(),bluetooth=()"};
function fresh(req,etag){const inm=req.headers.get("if-none-match");if(!inm)return false;
return inm.split(",").some(t=>{t=t.trim().replace(/^W\//,"");return t==="*"||t===etag;});}

/* Batch7 counter: KV CAT_STATS, Denver daily, bot-filtered, capped writes, silent fail */
const BOT_UA=/bot|crawl|spider|slurp|headless|phantom|puppeteer|playwright|selenium|webdriver|scrapy|preview|monitor|uptime|lighthouse|pagespeed|semrush|ahrefs|bytespider|yandex|baidu|facebookexternalhit|whatsapp|telegram|discord|slack|gptbot|chatgpt|claude|anthropic|perplexity|ccbot|applebot|curl|wget|python|go-http|axios|node-fetch|okhttp/i;
const denverDay=(t=Date.now())=>new Intl.DateTimeFormat("en-CA",{timeZone:"America/Denver",year:"numeric",month:"2-digit",day:"2-digit"}).format(t);
let pending=null,lastFlush=0,flushDay="",flushCount=0;
const ipDay=new Map();
async function ipHash(req,day){
  const ip=req.headers.get("cf-connecting-ip")||"local";
  const d=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(ip+"|"+day));
  return [...new Uint8Array(d)].map(b=>b.toString(16).padStart(2,"0")).join("").slice(0,24);
}
function bump(day,kind){
  pending=pending||{totals:{},days:{}};
  pending.totals[kind]=(pending.totals[kind]||0)+1;
  const d=pending.days[day]=pending.days[day]||{visits:0,pageviews:0,bots:0};
  if(kind in d)d[kind]++;
}
async function flushCounter(env){
  if(!pending||!env||!env.CAT_STATS)return;
  const now=Date.now(),utc=new Date(now).toISOString().slice(0,10);
  if(utc!==flushDay){flushDay=utc;flushCount=0;}
  const total=Object.values(pending.totals).reduce((a,b)=>a+b,0);
  if(flushCount>=250||(total<5&&now-lastFlush<30000)||(total>=5&&now-lastFlush<1000))return;
  const delta=pending;pending=null;lastFlush=now;flushCount++;
  try{
    const agg=JSON.parse(await env.CAT_STATS.get("cat:agg",{cacheTtl:30})||"null")
      ||{visits:0,pageviews:0,botHits:0,days:{},since:denverDay()};
    agg.visits+=delta.totals.visits||0;agg.pageviews+=delta.totals.pageviews||0;
    agg.botHits+=delta.totals.bots||0;
    for(const[day,d]of Object.entries(delta.days)){
      const a=agg.days[day]=agg.days[day]||{visits:0,pageviews:0,bots:0};
      a.visits+=d.visits;a.pageviews+=d.pageviews;a.bots+=d.bots;}
    const cutoff=denverDay(now-60*864e5);
    for(const day of Object.keys(agg.days))if(day<cutoff)delete agg.days[day];
    await env.CAT_STATS.put("cat:agg",JSON.stringify(agg));
  }catch(e){/* quota/KV down: counts pause, site unaffected */}
}
async function catVisit(req,env,ctx){
  const origin=req.headers.get("origin")||"";
  const ok=["https://cat-tower-defense.com","https://www.cat-tower-defense.com",
    "https://catastrophegame.com","https://www.catastrophegame.com",
    "https://cat-tower-defense-8x6.pages.dev"];
  if(origin&&!ok.includes(origin))return new Response(null,{status:403,headers:{...HDR,"cache-control":"no-store"}});
  let body={};try{body=await req.json();}catch(e){}
  const day=denverDay(),hash=await ipHash(req,day);
  if(ipDay.size>10000)ipDay.clear();
  let rec=ipDay.get(hash);if(!rec||rec.day!==day){rec={day,pv:0,bots:0,visit:false};ipDay.set(hash,rec);}
  const ua=req.headers.get("user-agent")||"";
  const bot=(body&&body.webdriver===true)||!ua||BOT_UA.test(ua);
  if(bot){if(rec.bots<50){rec.bots++;bump(day,"bots");}}
  else{
    if(rec.pv<50){rec.pv++;bump(day,"pageviews");}
    if(!rec.visit){
      rec.visit=true;
      try{
        const key="cat:seen:"+day+":"+hash;
        if(env&&env.CAT_STATS&&!(await env.CAT_STATS.get(key))){
          await env.CAT_STATS.put(key,"1",{expirationTtl:172800});
          bump(day,"visits");
        }
      }catch(e){/* seen-write failed: pageview counted, visit not */}
    }
  }
  if(ctx&&ctx.waitUntil)ctx.waitUntil(flushCounter(env));
  return new Response(null,{status:204,headers:{...HDR,"cache-control":"no-store"}});
}
async function catStats(env){
  const day=denverDay();let agg=null;
  try{agg=env&&env.CAT_STATS&&JSON.parse(await env.CAT_STATS.get("cat:agg",{cacheTtl:60})||"null");}catch(e){}
  const hdr={...HDR,"content-type":"application/json","content-security-policy":"default-src 'none'; sandbox"};
  if(!agg)return new Response(JSON.stringify({available:false}),{headers:{...hdr,"cache-control":"no-store"}});
  const daily=[];for(let i=13;i>=0;i--){const d=denverDay(Date.now()-i*864e5);
    daily.push(Object.assign({date:d},agg.days[d]||{visits:0,pageviews:0,bots:0}));}
  return new Response(JSON.stringify({available:true,visits:agg.visits,pageviews:agg.pageviews,
    botHits:agg.botHits,since:agg.since||"2026-12-29",
    today:Object.assign({date:day},agg.days[day]||{visits:0,pageviews:0,bots:0}),daily}),
    {headers:{...hdr,"cache-control":"public, max-age=60"}});
}
export default{async fetch(req,env,ctx){
const _api=new URL(req.url);
if(_api.pathname==="/api/cat-visit"&&req.method==="POST")return catVisit(req,env,ctx);
if(_api.pathname==="/api/stats"&&req.method==="GET")return catStats(env);
if(req.method!=="GET"&&req.method!=="HEAD")
  return new Response("Method not allowed",{status:405,headers:{...HDR,"allow":"GET, HEAD","content-type":"text/plain; charset=utf-8","cache-control":"no-store","content-security-policy":"default-src 'none'; sandbox"}});
const _u=new URL(req.url);
if(["catastrophegame.com","www.catastrophegame.com","www.cat-tower-defense.com","cat-tower-defense-8x6.pages.dev"].includes(_u.hostname))
  return new Response(null,{status:301,headers:{...HDR,"location":"https://cat-tower-defense.com"+_u.pathname+_u.search,"cache-control":"public, max-age=3600","content-security-policy":"default-src 'none'; sandbox"}});
/* canonical forms: / and *.html (unique deployment URLs *.pages.dev still serve for verification) */
const _canon={"/index.html":"/","/about.html":"/about","/privacy-policy.html":"/privacy-policy","/plushie-lineup.html":"/plushie-lineup","/tower-defense-game":"/tower-defense-game.html"};
if(_canon[_u.pathname])
  return new Response(null,{status:301,headers:{...HDR,"location":"https://cat-tower-defense.com"+_canon[_u.pathname]+_u.search,"cache-control":"public, max-age=3600","content-security-policy":"default-src 'none'; sandbox"}});
const d=await load();let path;
try{path=decodeURIComponent(new URL(req.url).pathname);}catch(e){path="/__bad__";}
const head=req.method==="HEAD";
if(path==="/")path="/index.html";
let name=path.slice(1);
if(!name.includes("/")&&!name.includes("\\")&&!name.includes("..")){
  if(!d.files[name]&&d.files[name+".html"])name=name+".html";
  if(d.files[name]){
    const m=d.meta[name];
    const h={...HDR,"content-type":m.type,"cache-control":m.cache,"etag":m.etag,"content-security-policy":m.csp};
    if(name==="tower-defense-game.html")delete h["x-frame-options"];
    if(fresh(req,m.etag))return new Response(null,{status:304,headers:h});
    return new Response(head?null:d.files[name],{headers:h});
  }
}
return new Response(head?null:d.notFound,{status:404,headers:{...HDR,"content-type":"text/html; charset=utf-8","cache-control":"public, max-age=60","content-security-policy":d.notFoundCsp}});
}};
'''
worker = (worker.replace("__B85__", B85)
          .replace("__ENC__", json.dumps(enc))
          .replace("__GZLEN__", str(len(gz))))

if "--dry-run" in sys.argv:
    pathlib.Path("/tmp/cat-worker.js").write_text(worker)
    for name in sorted(meta):
        print(name, meta[name]["etag"], "\n ", meta[name]["csp"])
    print("build hash (SW VERSION):", BUILD_HASH)
    print("font assets:", FONT_HASHES)
    print("worker bytes:", len(worker), "payload gz:", len(gz), "enc:", len(enc))
    sys.exit(0)

# Transport: payload enc + brotli-compressed worker template, assembled in
# the deploy JS. (Double-compressing the whole worker exceeded the CLI's
# 128KB single-argument limit once og meta tags were added.)
template = worker.replace(json.dumps(enc), "__ENC__")
template = min_js(template)
tgz = brotli.compress(template.encode(), quality=11)
tpadded = tgz + b"\0" * ((-len(tgz)) % 4)
tenc = "".join(B85[(int.from_bytes(tpadded[i:i+4], "big") // 85**k) % 85]
               for i in range(0, len(tpadded), 4) for k in (4, 3, 2, 1, 0))
js = f'''
async () => {{
 const B85="{B85}"; const enc={json.dumps(enc)}; const tenc={json.dumps(tenc)};
 const gz=new Uint8Array(tenc.length/5*4);
 for(let i=0,j=0;i<tenc.length;i+=5,j+=4){{let v=0;for(let k=0;k<5;k++)v=v*85+B85.indexOf(tenc[i+k]);gz[j]=v>>>24;gz[j+1]=v>>>16;gz[j+2]=v>>>8;gz[j+3]=v;}}
 const template=await new Response(new Blob([gz.slice(0,{len(tgz)})]).stream().pipeThrough(new DecompressionStream("brotli"))).text();
 const code=template.replace("__ENC__",()=>JSON.stringify(enc));
 const out={{}}; let project=null;
 try{{project=(await cloudflare.request({{method:"GET",path:`/accounts/${{accountId}}/pages/projects/cat-tower-defense`}})).result;out.existed=true;}}catch(e){{out.existed=false;}}
 if(!project){{project=(await cloudflare.request({{method:"POST",path:`/accounts/${{accountId}}/pages/projects`,body:{{name:"cat-tower-defense",production_branch:"main"}}}})).result;}}
 out.subdomain=project.subdomain;
 try{{
  out.existing_bindings=Object.keys(((project.deployment_configs||{{}}).production||{{}}).kv_namespaces||{{}});
  let nsId=null;out.kv_fallback=false;
  try{{
   const list=(await cloudflare.request({{method:"GET",path:`/accounts/${{accountId}}/storage/kv/namespaces?per_page=100`}})).result||[];
   const found=list.find(n=>n.title==="cat-tower-defense-stats");
   if(found)nsId=found.id;
   else{{const made=(await cloudflare.request({{method:"POST",path:`/accounts/${{accountId}}/storage/kv/namespaces`,body:{{title:"cat-tower-defense-stats"}}}})).result;nsId=made.id;out.kv_created=true;}}
  }}catch(e){{out.kv_resolve_error=String(e&&e.message||e).slice(0,200);}}
  if(!nsId){{nsId="b23b66c0ef6a4306a5f5f2109ae52530";out.kv_fallback=true;}}
  out.kv_namespace_id=nsId;
  const dc=project.deployment_configs||{{}};
  const hasSecret=["production","preview"].some(k=>Object.values((dc[k]||{{}}).env_vars||{{}}).some(v=>v&&v.type==="secret_text"));
  if(hasSecret){{out.kv_patch="aborted-secret-env-vars";}}
  else{{
   const cfg=base=>{{const c=Object.assign({{}},base||{{}});c.kv_namespaces=Object.assign({{}},c.kv_namespaces||{{}},{{CAT_STATS:{{namespace_id:nsId}}}});return c;}};
   await cloudflare.request({{method:"PATCH",path:`/accounts/${{accountId}}/pages/projects/cat-tower-defense`,
     body:{{deployment_configs:{{production:cfg(dc.production),preview:cfg(dc.preview)}}}}}});
   out.kv_patch="ok";
   try{{
    const cur=await cloudflare.request({{method:"GET",path:`/accounts/${{accountId}}/storage/kv/namespaces/${{nsId}}/values/cat%3Aagg`}}).catch(()=>null);
    if(!cur||!(cur.result||(typeof cur==="string"&&cur.length>2))){{ /* KV value GET returns raw string, not {{result}}: never reseed over live counts */
     await cloudflare.request({{method:"PUT",path:`/accounts/${{accountId}}/storage/kv/namespaces/${{nsId}}/values/cat%3Aagg`,
       body:JSON.stringify({{visits:62,pageviews:103,botHits:2,days:{{}},since:"2026-12-29"}})}});
     out.kv_seed="seeded-62-103";
    }}else out.kv_seed="kept-existing";
   }}catch(e){{out.kv_seed="error:"+String(e&&e.message||e).slice(0,160);}}
  }}
 }}catch(e){{out.kv_error=String(e&&e.message||e).slice(0,240);}}
 /* batch10: static assets uploaded via --upload-static (separate small call, like fonts) */
 const form=new FormData();form.append("manifest",JSON.stringify({{"/og.jpg":"e9dc20d72a8e113ecb59a904d4c1893a",__FONT_MANIFEST__,__ROOM_MANIFEST__,"/enemies.webp":"__ENEMIES_HASH__","/cats.webp":"__CATS_HASH__",__ASSET_MANIFEST__}}));
 form.append("_routes.json",new Blob([JSON.stringify({{version:1,include:["/*"],exclude:["/og.jpg","/fonts/*","/rooms/*","/enemies.webp","/cats.webp",__ASSET_ROUTES__]}})],{{type:"application/json"}}),"_routes.json");
 form.append("_headers",new Blob([__HEADERS__],{{type:"text/plain"}}),"_headers");
 form.append("branch","main");
 form.append("_worker.js",new Blob([code],{{type:"application/javascript+module"}}),"_worker.js");
 const dep=await cloudflare.request({{method:"POST",path:`/accounts/${{accountId}}/pages/projects/cat-tower-defense/deployments`,body:form}});
 out.deployment_id=dep.result.id;out.deployment_url=dep.result.url;out.stage=dep.result.latest_stage;
 
 return out;
}}
'''
font_manifest = ",".join(f'"/fonts/{name}":"{h}"' for name, h in sorted(FONT_HASHES.items()))
js = js.replace("__FONT_MANIFEST__", font_manifest)
room_manifest = ",".join(f'"/rooms/{name}":"{h}"' for name, h in sorted(ROOM_HASHES.items()))
js = js.replace("__ROOM_MANIFEST__", room_manifest)
js = js.replace("__ENEMIES_HASH__", ENEMIES_HASH)
js = js.replace("__CATS_HASH__", CATS_HASH)
js = js.replace("__STATIC_ASSETS__", json.dumps(
    [[n, k, sha, ct] for n, (k, sha, ct) in sorted(STATIC_ASSETS.items())]))
js = js.replace("__ASSET_MANIFEST__", ",".join(
    f'"/{n}":"{k}"' for n, (k, sha, ct) in sorted(STATIC_ASSETS.items())))
js = js.replace("__ASSET_ROUTES__", ",".join(
    [f'"/{n}"' for n in sorted(STATIC_ASSETS)] +
    [f'"/{n[:-5]}"' for n in sorted(STATIC_ASSETS) if n.endswith(".html")]))
_headers = ("/fonts/*\n  Cache-Control: public, max-age=604800\n  X-Content-Type-Options: nosniff\n"
 "/og.jpg\n  Cache-Control: public, max-age=86400\n  X-Content-Type-Options: nosniff\n"
 "/rooms/*\n  Cache-Control: public, max-age=604800\n  X-Content-Type-Options: nosniff\n"
 "/cats.webp\n  Cache-Control: public, max-age=604800\n  X-Content-Type-Options: nosniff\n"
 "/enemies.webp\n  Cache-Control: public, max-age=604800\n  X-Content-Type-Options: nosniff\n")
for _n in sorted(STATIC_ASSETS) + [n[:-5] for n in sorted(STATIC_ASSETS) if n.endswith(".html")]:
    _cache = "public, max-age=0, must-revalidate" if _n == "manifest.webmanifest" else "public, max-age=86400"
    _headers += (f"/{_n}\n  Cache-Control: {_cache}\n"
                 f"  Content-Security-Policy: {asset_csp.get(_n) or asset_csp[_n + '.html']}\n"
                 "  X-Content-Type-Options: nosniff\n"
                 "  Referrer-Policy: same-origin\n"
                 "  X-Frame-Options: DENY\n"
                 "  Strict-Transport-Security: max-age=31536000; includeSubDomains\n")
js = js.replace("__HEADERS__", json.dumps(_headers))
js = min_js(js)
if "--arg-size" in sys.argv:
    print("deploy arg bytes:", len(json.dumps({"code": js})))
    sys.exit(0)
# Assets already uploaded by hash; --upload-assets only when a hash changed.
UPLOAD_ASSETS = "--upload-assets" in sys.argv
# 1) upload font assets (separate call so each execute arg stays < 128KB)
assets = [{"key": FONT_HASHES[name], "value": b64, "base64": True,
           "metadata": {"contentType": "font/woff2"}}
          for name, b64 in sorted(fonts.items())]
upload_js = f"""
async () => {{
 const tok = (await cloudflare.request({{method:"GET",path:`/accounts/${{accountId}}/pages/projects/cat-tower-defense/upload-token`}})).result.jwt;
 const r = await fetch("https://api.cloudflare.com/client/v4/pages/assets/upload", {{
   method:"POST", headers:{{"Authorization":"Bearer "+tok,"content-type":"application/json"}},
   body: JSON.stringify({json.dumps(assets)})}});
 return {{status:r.status, body:(await r.text()).slice(0,400)}};
}}
"""
if UPLOAD_ASSETS:
    r = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json",
                        json.dumps({"code": upload_js})], capture_output=True, text=True)
    print("font upload:", r.stdout, r.stderr)
    if 'successful_key_count' not in r.stdout:
        sys.exit("font asset upload failed; not deploying")
# 1b) upload room images (one per call: base64 webp would bust the arg limit together)
for name, b64 in (sorted(rooms.items()) if UPLOAD_ASSETS else []):
    room_assets = [{"key": ROOM_HASHES[name], "value": b64, "base64": True,
                    "metadata": {"contentType": "image/webp"}}]
    room_js = upload_js.replace(json.dumps(assets), json.dumps(room_assets))
    r = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json",
                        json.dumps({"code": room_js})], capture_output=True, text=True)
    print("room upload", name, r.stdout, r.stderr)
    if 'successful_key_count' not in r.stdout:
        sys.exit(f"room asset upload failed for {name}; not deploying")
# 1c) upload enemy sprite sheet
enemy_assets = [] if not UPLOAD_ASSETS else [{"key": ENEMIES_HASH, "value": enemies_b64, "base64": True,
                 "metadata": {"contentType": "image/webp"}}]
enemy_js = upload_js.replace(json.dumps(assets), json.dumps(enemy_assets))
if UPLOAD_ASSETS:
    r = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json",
                        json.dumps({"code": enemy_js})], capture_output=True, text=True)
    print("enemies upload", r.stdout, r.stderr)
    if 'successful_key_count' not in r.stdout:
        sys.exit("enemies asset upload failed; not deploying")
# 1d) upload cat sprite sheet
cat_assets = [{"key": CATS_HASH, "value": cats_b64, "base64": True,
               "metadata": {"contentType": "image/webp"}}]
cat_js = upload_js.replace(json.dumps(assets), json.dumps(cat_assets))
if UPLOAD_ASSETS:
    r = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json",
                        json.dumps({"code": cat_js})], capture_output=True, text=True)
    print("cats upload", r.stdout, r.stderr)
    if 'successful_key_count' not in r.stdout:
        sys.exit("cats asset upload failed; not deploying")
if "--upload-static" in sys.argv:
    static_assets = [{"key": k, "value": base64.b64encode(asset_bytes[n]).decode(),
                  "base64": True, "metadata": {"contentType": ct}}
                 for n, (k, sha, ct) in sorted(STATIC_ASSETS.items())]
    static_js = upload_js.replace(json.dumps(assets), json.dumps(static_assets))
    print("static upload arg bytes:", len(json.dumps({"code": static_js})))
    r = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json",
                    json.dumps({"code": static_js})], capture_output=True, text=True)
    print("static upload:", r.stdout, r.stderr)
    if 'successful_key_count' not in r.stdout:
        sys.exit("static asset upload failed; not deploying")
print("deploy arg bytes:", len(json.dumps({"code": js})))
# 2) deployment with worker + manifest
r = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json",
                    json.dumps({"code": js})], capture_output=True, text=True)
print(r.stdout); print(r.stderr)
