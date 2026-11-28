import json, os, time
# 用法: BILI_KW="京都攻略,显示器 推荐" BILI_OUT=/abs/path/bili.json browser-harness < bili_videos.py
# 每个关键词按播放量取前 BILI_TOP 个(默认 5),抓简介、AI 字幕全文、热评前 20 条。
# 也可以用 BILI_BV="BV1xx,BV1yy" 直接指定视频。可断点续跑。
KW = [k.strip() for k in os.environ.get("BILI_KW", "").split(",") if k.strip()]
BV = [k.strip() for k in os.environ.get("BILI_BV", "").split(",") if k.strip()]
OUT = os.environ["BILI_OUT"]
TOP = int(os.environ.get("BILI_TOP", "5"))
LIST_JS = "JSON.stringify([...document.querySelectorAll('.bili-video-card')].map(c=>{const t=c.querySelector('.bili-video-card__info--tit');const s=c.querySelector('.bili-video-card__stats--item span');const a=c.querySelector('a[href*=video]');return [t&&t.innerText,s&&s.innerText,a&&a.href]}).filter(x=>x[2]))"
# AI 字幕偶尔会串成别的视频的，读的时候核对字幕内容和标题是否对得上
VIDEO_JS = """
(async (bv)=>{
 const v = await (await fetch('https://api.bilibili.com/x/web-interface/view?bvid='+bv,{credentials:'include'})).json();
 const d = v.data;
 const p = await (await fetch('https://api.bilibili.com/x/player/wbi/v2?bvid='+bv+'&cid='+d.cid,{credentials:'include'})).json();
 const subs = (p.data && p.data.subtitle && p.data.subtitle.subtitles) || [];
 let text = '';
 if (subs.length) {
   let u = subs[0].subtitle_url; if (u.startsWith('//')) u = 'https:'+u;
   text = (await (await fetch(u)).json()).body.map(x=>x.content).join(' ');
 }
 const r = await (await fetch('https://api.bilibili.com/x/v2/reply/main?type=1&mode=3&ps=20&oid='+d.aid,{credentials:'include'})).json();
 const cm = ((r.data && r.data.replies) || []).map(x=>({like:x.like, t:x.content.message.slice(0,400),
   subs:(x.replies||[]).slice(0,3).map(y=>y.content.message.slice(0,200))}));
 return JSON.stringify({bv, title:d.title, view:d.stat.view, pub:d.pubdate, desc:d.desc,
   logged_in:!!(p.data&&p.data.login_mid), text, comments:cm});
})('%s')
"""

def plays(x):
    s = (x[1] or "0")
    try:
        return float(s[:-1]) * 10000 if s.endswith("万") else float(s)
    except ValueError:
        return 0

try:
    data = json.load(open(OUT, encoding="utf-8"))
except Exception:
    data = {}
lists = data.setdefault("lists", {})
for kw in KW:
    if kw in lists:
        continue
    goto("https://search.bilibili.com/all?keyword=" + kw + "&order=click")
    time.sleep(4)
    lists[kw] = json.loads(eval_js(LIST_JS))
bvs = list(BV)
for kw in KW:
    for x in sorted(lists[kw], key=plays, reverse=True)[:TOP]:
        b = x[2].rstrip("/").split("/")[-1].split("?")[0]
        if b.startswith("BV") and b not in bvs:
            bvs.append(b)
if not bvs:
    raise SystemExit("没有视频可抓")
goto("https://www.bilibili.com/")
time.sleep(3)
videos = data.setdefault("videos", {})
for b in bvs:
    if b in videos:
        continue
    try:
        videos[b] = json.loads(eval_js(VIDEO_JS % b))
    except Exception as e:
        videos[b] = {"bv": b, "err": str(e)}
    v = videos[b]
    print(b, v.get("view"), v.get("title"), "字幕", len(v.get("text", "")), "热评", len(v.get("comments", [])), v.get("err", ""))
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    time.sleep(1)
close_tab()
json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
