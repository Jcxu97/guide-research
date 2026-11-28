import json, os, time
# 用法: XHS_KW="京都攻略,京都 踩雷" XHS_OUT=/abs/path/xhs.json browser-harness < xhs_notes.py
# 可选: XHS_SORT=最多评论|最多点赞|最新|综合(默认 最多评论)  XHS_TIME=半年内|一周内|不限(默认 半年内)
#       XHS_TOP=每个关键词抓几篇(默认 6)  XHS_REPLIES=每篇最多点开几处"展开回复"(默认 5)  GAP=两篇之间停几秒(默认 2)
# 抓正文和全部一级评论(含已展开的楼中楼)。可断点续跑。
KW = [k.strip() for k in os.environ["XHS_KW"].split(",") if k.strip()]
OUT = os.environ["XHS_OUT"]
SORT = os.environ.get("XHS_SORT", "最多评论")
WHEN = os.environ.get("XHS_TIME", "半年内")
TOP = int(os.environ.get("XHS_TOP", "6"))
REPLIES = int(os.environ.get("XHS_REPLIES", "5"))
GAP = float(os.environ.get("GAP", "2"))

LIST_JS = "JSON.stringify([...document.querySelectorAll('section.note-item')].map(s=>{const a=s.querySelector('a.cover');const t=s.querySelector('.title');const l=s.querySelector('.like-wrapper .count');return [t&&t.innerText,l&&l.innerText,a&&a.href]}).filter(x=>x[2]))"
PICK_JS = "(()=>{const e=[...document.querySelectorAll('span')].filter(e=>e.textContent.trim()=='%s'&&e.getBoundingClientRect().width>0).pop();if(!e)return 0;(e.parentElement||e).click();return 1})()"
NOTE_JS = """JSON.stringify((()=>{
 const g=s=>{const e=document.querySelector(s);return e?e.innerText:''};
 const cs=[...document.querySelectorAll('.parent-comment')].map(p=>{
   const c=p.querySelector('.comment-item');
   const txt=c?(c.querySelector('.note-text')||c.querySelector('.content')||c).innerText:'';
   const like=c?(c.querySelector('.like .count')||{}).innerText:'';
   const subs=[...p.querySelectorAll('.reply-container .comment-item')].map(r=>((r.querySelector('.note-text')||r.querySelector('.content')||r).innerText||'').slice(0,200));
   return {t:txt.slice(0,400),like,subs:subs.slice(0,6)};
 });
 return {title:g('#detail-title'),desc:g('#detail-desc').slice(0,2500),date:g('.bottom-container .date'),
   likes:g('.engage-bar .like-wrapper .count'),ncomm:g('.total')||g('.engage-bar .chat-wrapper .count'),comments:cs};
})())"""

def num(s):
    s = (s or "0").replace("+", "").strip()
    try:
        return float(s[:-1]) * 10000 if s.endswith("万") else float(s)
    except ValueError:
        return 0

def wheel(n, stop_js):
    for _ in range(n):
        if eval_js(stop_js):
            return
        try:
            cdp("Input.dispatchMouseEvent", type="mouseWheel", x=300, y=400, deltaX=0, deltaY=1500)
        except Exception:
            # 滚轮事件偶尔超时，退回直接改 scrollTop(加载得慢一些，但不中断)
            eval_js("(()=>{for(const s of ['.note-scroller','.note-container']){const c=document.querySelector(s);if(c)c.scrollTop=c.scrollHeight}return 1})()")
        time.sleep(1.3)

try:
    data = json.load(open(OUT, encoding="utf-8"))
except Exception:
    data = {}
lists = data.setdefault("lists", {})
for kw in KW:
    if kw in lists:
        continue
    goto("https://www.xiaohongshu.com/search_result?keyword=" + kw + "&type=51")
    time.sleep(5)
    if "登录后查看搜索结果" in eval_js("document.body.innerText"):
        raise SystemExit("NEED_LOGIN: 调 show_window() 让用户扫码，登录后 hide_window() 再重跑")
    if SORT != "综合" or WHEN != "不限":
        eval_js("(()=>{const e=[...document.querySelectorAll('span')].find(e=>e.textContent.trim()=='筛选');if(e)e.click();return 1})()")
        time.sleep(1.5)
        for opt in (SORT, WHEN):
            if not eval_js(PICK_JS % opt):
                print("FILTER_MISSING", opt)
            time.sleep(2.5)
    lists[kw] = json.loads(eval_js(LIST_JS))
    if not lists[kw]:
        print("EMPTY_SEARCH", kw)
    time.sleep(GAP)

seen, pick = set(), []
for kw, lst in lists.items():
    # 选了排序就按页面顺序取，没选就按点赞排
    order = lst if SORT != "综合" else sorted(lst, key=lambda x: num(x[1]), reverse=True)
    for x in order[:TOP]:
        nid = x[2].split("/")[-1].split("?")[0]
        if nid not in seen:
            seen.add(nid); pick.append((nid, x))
notes = data.setdefault("notes", {})
for nid, x in pick:
    if nid in notes and notes[nid].get("comments"):
        continue
    goto(x[2].replace("/search_result/", "/explore/"))
    time.sleep(4)
    wheel(25, "!!document.querySelector('.end-container')")
    for _ in range(REPLIES):
        if not eval_js("(()=>{const e=[...document.querySelectorAll('.show-more')].find(e=>/展开/.test(e.innerText));if(!e)return 0;e.click();return 1})()"):
            break
        time.sleep(1.2)
    try:
        notes[nid] = json.loads(eval_js(NOTE_JS))
    except Exception as e:
        notes[nid] = {"err": str(e)}
    notes[nid]["list_title"] = x[0]
    n = len(notes[nid].get("comments", []))
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print(nid, notes[nid].get("likes"), x[0], "评论", n, notes[nid].get("ncomm", ""), "EMPTY_COMMENTS" if n == 0 else "")
    time.sleep(GAP)
close_tab()
json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
