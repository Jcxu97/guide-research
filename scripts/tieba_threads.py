import json, os, time
# 用法: TIEBA_KW="显示器 推荐,电视 选购" TIEBA_OUT=/abs/path/tieba.json browser-harness < tieba_threads.py
# 每个关键词按回复数取前 TIEBA_TOP 个帖子(默认 5)，抓一楼正文和全部楼层回复。可断点续跑。
# 贴吧会插入标着"AI生成"的机器人回复，抓取时直接丢掉。
KW = [k.strip() for k in os.environ["TIEBA_KW"].split(",") if k.strip()]
OUT = os.environ["TIEBA_OUT"]
TOP = int(os.environ.get("TIEBA_TOP", "5"))
GAP = float(os.environ.get("GAP", "2"))

LIST_JS = """JSON.stringify((()=>{
 const seen={}, out=[];
 for (const a of document.querySelectorAll('a[href*="/p/"]')) {
   const m=a.href.match(/[/]p[/](\\d+)/); if(!m||seen[m[1]]) continue;
   let c=a; for(let i=0;i<8&&c&&!(c.innerText||'').includes('发布于');i++) c=c.parentElement;
   if(!c) continue;
   seen[m[1]]=1;
   const rc=[...c.querySelectorAll('a[href*="showComment"]')].map(x=>parseInt(x.innerText)||0)[0]||0;
   out.push({tid:m[1], replies:rc, card:(c.innerText||'').slice(0,300)});
 }
 return out;
})())"""

THREAD_JS = """JSON.stringify((()=>{
 const t=document.body.innerText;
 const items=[...document.querySelectorAll('.pb-comment-item')].map(e=>e.innerText.replace(/\\n+/g,' | ').slice(0,500));
 return {url:location.href, head:t.slice(0,1500), comments:items.filter(x=>!x.includes('AI生成')),
   ai_dropped:items.filter(x=>x.includes('AI生成')).length, done:t.includes('已加载全部评论')};
})())"""

try:
    data = json.load(open(OUT, encoding="utf-8"))
except Exception:
    data = {}
lists = data.setdefault("lists", {})
for kw in KW:
    if kw in lists:
        continue
    goto("https://tieba.baidu.com/f/search/res?ie=utf-8&qw=" + kw)
    time.sleep(4)
    lists[kw] = json.loads(eval_js(LIST_JS))
    if not lists[kw]:
        print("EMPTY_SEARCH", kw, "检查是否要登录或有验证码，必要时 show_window()")
    time.sleep(GAP)

threads = data.setdefault("threads", {})
for kw in KW:
    for x in sorted(lists[kw], key=lambda x: x["replies"], reverse=True)[:TOP]:
        if x["tid"] in threads:
            continue
        goto("https://tieba.baidu.com/p/" + x["tid"])
        time.sleep(4)
        for _ in range(15):
            if eval_js("document.body.innerText.includes('已加载全部评论')"):
                break
            cdp("Input.dispatchMouseEvent", type="mouseWheel", x=400, y=400, deltaX=0, deltaY=2000)
            time.sleep(1.2)
        th = json.loads(eval_js(THREAD_JS))
        th["kw"], th["replies"] = kw, x["replies"]
        threads[x["tid"]] = th
        json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
        print(x["tid"], x["replies"], "楼层", len(th["comments"]), "AI丢弃", th["ai_dropped"], "到底" if th["done"] else "未到底")
        time.sleep(GAP)
close_tab()
json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
