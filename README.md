# guide-research

一个 Claude Code / Codex 通用的 Agent Skill:做攻略、查口碑、复核行程时，先去中文社区看真实用户怎么说，再用官网核对硬信息。

1. 旅游攻略优先查小红书，重点读评论区
2. 显示器、电视这类评测选购优先查贴吧和 B站
3. 开放时间、班次、日落这类硬信息用官网核对

## 能做什么

| 脚本 | 平台 | 抓什么 |
|---|---|---|
| `scripts/xhs_notes.py` | 小红书 | 按最多评论或最多点赞排序、按时间筛选，抓正文、全部一级评论和部分楼中楼 |
| `scripts/bili_videos.py` | B站 | 按播放量取视频，抓简介、AI 字幕全文、热评 |
| `scripts/tieba_threads.py` | 贴吧 | 按回复数取帖子，抓一楼和第一页楼层，过滤 AI 机器人回复 |
| `scripts/tencent_doc_text.py` | 腾讯文档 | 读出画布渲染的正文 |
| `scripts/tencent_doc_replace.py` | 腾讯文档 | 用查找替换批量改写，防叠字 |

流程和读数据的规矩写在 [SKILL.md](SKILL.md)。

## 依赖

1. [browser-harness](https://github.com/Jcxu97/browser-harness):通过 CDP 操作你自己已登录的 Chrome。所有脚本都用 `browser-harness < 脚本` 的方式运行
2. 小红书网页版搜索需要登录，第一次用时会弹出窗口让你扫码

## 安装

```bash
# Claude Code
git clone https://github.com/Jcxu97/guide-research ~/.claude/skills/guide-research
# Codex
git clone https://github.com/Jcxu97/guide-research ~/.agents/skills/guide-research
```

装好后在对话里直接说"帮我看看这个京都行程有没有问题"或"4K 显示器怎么选",skill 会按描述自动加载。

## 用法示例

```bash
SKILL_DIR=~/.claude/skills/guide-research
XHS_KW="京都攻略,京都 12月,京都 踩雷" XHS_OUT="$PWD/dl/xhs.json" browser-harness < "$SKILL_DIR/scripts/xhs_notes.py"
TIEBA_KW="显示器 推荐" TIEBA_TOP=3 TIEBA_OUT="$PWD/dl/tieba.json" browser-harness < "$SKILL_DIR/scripts/tieba_threads.py"
```

## 注意

1. 只抓你自己账号能看到的公开内容，抓取之间默认留 2 秒间隔。请遵守各平台的用户协议，不要用于批量采集或商业用途
2. 各平台改版后选择器可能失效。脚本在结果为空时会打印 `EMPTY_*` 提示

## 参考过的项目

以下项目的思路对本 skill 有启发，没有复制它们的代码。

1. [mater1996/travel-planning](https://github.com/mater1996/travel-planning):动态信息记录来源和查询时间，社区说法不能单独证明开放时间，逐日路线首尾衔接
2. [isheng-eqi/media-crawler-easy](https://github.com/isheng-eqi/media-crawler-easy):抓完先确认真的拿到了数据，空结果要报警
3. [NanmiCoder/MediaCrawler](https://github.com/NanmiCoder/MediaCrawler):多平台评论和楼中楼采集
4. [lumina37/aiotieba](https://github.com/lumina37/aiotieba):贴吧接口

## License

MIT
