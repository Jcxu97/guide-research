# 读写腾讯文档

腾讯文档正文是画布渲染，网页 DOM 里没有正文文字,`innerText`、`snapshot()` 都读不到。

## 读

```bash
TDOC_ID=<链接里 /doc/ 后面那串> TDOC_OUT="$PWD/dl/doc.txt" browser-harness < "$SKILL_DIR/scripts/tencent_doc_text.py"
```

原理是在文档页里同源请求 `/dop-api/opendoc`,返回 HTML 转义过的全文。表格单元格在输出里以 ` | ` 开头。

## 写

1. 先把改动整理成 `[["原文", "新文"], ...]` 的 JSON。原文挑能唯一定位的片段，时间段这类短文本先在 `doc.txt` 里数一下出现次数
2. 跑批量替换:
   ```bash
   TDOC_ID=<id> TDOC_EDITS="$PWD/dl/edits.json" browser-harness < "$SKILL_DIR/scripts/tencent_doc_replace.py"
   ```
3. 跑完重新读一遍全文，和"原文按 edits 替换后的预期"逐行 diff,对不上的单独修

### 坑

1. 每次"全部替换"会先弹确认框，替换完再弹"替换结果"框，两个都要点确定。漏点结果框会让后面每一条错位，表现是隔一条漏一条
2. 新文包含原文时(比如在原句前面加半句),重复执行会叠字。脚本已经先查新文是否存在再决定替不替
3. 出现多次的原文脚本会跳过。要改第 N 处，在查找框里用右侧箭头跳到第 N 处，再点单条"替换"，或者直接点进格子编辑
4. 空白格子没有文字可查找。滚到可见位置后用真实鼠标点进格子，`cdp("Input.insertText", text=...)` 输入。新输入的字会是默认字体和黑色，用格式刷从同列相邻格子刷一遍
5. 文档有版本历史，改错了可以在"菜单 → 版本历史"里回退
