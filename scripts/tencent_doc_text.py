import html, os
# 用法: TDOC_ID=<文档ID> TDOC_OUT=/abs/path/doc.txt browser-harness < tencent_doc_text.py
# 腾讯文档正文是画布渲染,innerText 读不到;在文档页里同源请求 opendoc 接口拿全文。
# 输出: 每行一段，表格单元格以 " | " 开头。
DOC = os.environ["TDOC_ID"]
OUT = os.environ["TDOC_OUT"]
goto("https://docs.qq.com/doc/" + DOC)
import time; time.sleep(4)
raw = eval_js("fetch('/dop-api/opendoc?id=%s&normal=1&outformat=1&startrow=0&endrow=60&wb=1&nowb=0&callback=cb&xsrf=&t='+Date.now(),{credentials:'include'}).then(r=>r.text())" % DOC)
s = html.unescape(raw)
title = eval_js("document.title")
start = s.find(title + "\\")
if start < 0:
    raise SystemExit("找不到正文起点，标题: " + title)
bs = "\\\\"
seg = s[start:]
seg = seg[: seg.find('","bl"')] if '","bl"' in seg else seg
for code, rep in (("r", "\n"), ("u0007", " | "), ("u0006", ""), ("u001a", "[表]\n"), ("u001b", "")):
    seg = seg.replace(bs + code, rep)
open(OUT, "w", encoding="utf-8").write(seg)
print("chars", len(seg))
