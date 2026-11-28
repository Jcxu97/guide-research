import json, os, re, time
# 用法: TDOC_ID=xxx TDOC_EDITS=/abs/path/edits.json browser-harness < tencent_doc_replace.py
# edits.json 是 [["原文", "新文"], ...]。每条原文必须在文档里恰好出现一次，否则跳过并报出来。
# 用文档自带的"查找替换"逐条替换：全部替换 → 确认框点确定 → 结果框再点确定。
DOC = os.environ["TDOC_ID"]
EDITS = json.load(open(os.environ["TDOC_EDITS"], encoding="utf-8"))

def lines():
    return snapshot_compact().splitlines()

def ref(pred):
    for l in lines():
        if pred(l):
            return l.split()[0]
    return None

def count_label():
    hit = [l for l in lines() if re.search(r'button "\d+/\d+"', l)]
    return re.search(r'"(\d+/\d+)"', hit[0]).group(1) if hit else "0/0"

goto("https://docs.qq.com/doc/" + DOC)
time.sleep(5)
cdp("Emulation.setDeviceMetricsOverride", width=1400, height=1000, deviceScaleFactor=1, mobile=False)
for k, c, v in (("h", "KeyH", 72),):
    cdp("Input.dispatchKeyEvent", type="keyDown", modifiers=2, key=k, code=c, windowsVirtualKeyCode=v)
    cdp("Input.dispatchKeyEvent", type="keyUp", modifiers=2, key=k, code=c, windowsVirtualKeyCode=v)
time.sleep(2)
for i, (a, b) in enumerate(EDITS):
    if a in b:
        # 新文包含原文时，重跑会把已改好的再替换一遍造成叠字，先看新文是否已经在了
        fill_ref(ref(lambda l: '输入查找内容' in l), b); time.sleep(1.0)
        if count_label() != "0/0":
            print("already", i, a); continue
    fill_ref(ref(lambda l: '输入查找内容' in l), a); time.sleep(1.0)
    c = count_label()
    if c != "1/1":
        print("skip", i, c, a); continue
    fill_ref(ref(lambda l: '输入替换内容' in l), b); time.sleep(0.5)
    click_ref(ref(lambda l: '"全部替换"' in l)); time.sleep(1.0)
    ok = ref(lambda l: '"确定"' in l)
    if not ok:
        print("NO_CONFIRM", i, a); break
    click_ref(ok); time.sleep(1.5)
    res = ref(lambda l: '"确定"' in l)
    if res:
        click_ref(res); time.sleep(0.8)
    print("done", i, a)
