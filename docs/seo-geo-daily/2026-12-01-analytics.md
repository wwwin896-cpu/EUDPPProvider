# EU DPP Provider — 每日 SEO / GEO 巡检（2026-12-01，数据分析口径）

> 本轮定位：不重复队友已发布的结构类结论，只做两件此前未量化的核验——**robots.txt 的生效裁决**与**两份 AI 语料的事实一致性**。四项指定检查均给出独立复核数。

## 一、结论摘要

**核心结论**：四项指定检查全部通过（构建 149 页、sitemap 142 条全 200、内部断链 0、JSON-LD 149/149）。本轮新增两处此前未量化的缺陷：线上 robots.txt 的 **48 个 AI 抓取标识中有 34 个被边缘规则直接封禁**（含 `baiduspider`、`anthropic-ai`、`google-agent`），且 **`llms.txt` 与 `llms-full.txt` 对 2026-08-18 碳足迹义务是否已生效给出了相反表述**。

**关键证据**：`baiduspider → disallow`（合并解析与顺序解析结论一致）；2026-08-18 在 A 文件中被写作 "Mandatory … applicable"，在 B 文件中被写作 "the clock has not started"。

**置信度**：robots 裁决 **高**（代码复现，RFC 9309 与顺序两种实现均已跑）；语料矛盾 **高**（原文并列可比对）；传输层异常 **低**（不可稳定复现，不列为缺陷）。

**建议动作**：① Cloudflare 关闭 AI Crawl Control 托管注入（连续第 3 日）；② 修 A 文件 2026-08-18 一行表述；③ 若面向中国获客，需优先解封 `baiduspider`。

## 二、站点地图与路由健康（独立复核）

| 检查项 | 本轮实测 | 判定 |
|---|---|---|
| 构建产物页数 | 148 个 `index.html` + `404.html` = 149 | 通过 |
| 线上 `sitemap-0.xml` | 26,209 B，loc **142**、lastmod **142**、唯一 loc 142、重复 **0**、缺尾斜杠 **0** | 通过 |
| 内部链接完整性 | 148 页导出 **11,407** 条站内链接边，缺失目标 **0**（静态资源按磁盘存在性判定，避免历史上 621 条假阳性） | 通过 |
| JSON-LD | 149 页 / **149 页含结构化数据**，`FAQPage` 22、`Article` 17、`TechArticle` 17、`BreadcrumbList` 149、`OfferCatalog` 149 | 通过 |

## 三、robots.txt 生效裁决（本轮新增，量化）

### 3.1 先纠正一个流传的数字

线上 4,491 B 与仓库 1,232 B 的差额 **3,259 并非托管块大小**。实际是三段结构：

| 段 | 字节 | 行 | 内容 |
|---|---:|---:|---|
| 前言（标记之外） | 1,333 | 1–26 | Content-Signal 语义说明的纯注释块 |
| 托管块（`BEGIN`/`END` 之内） | **1,925** | 27–173 | 48 个 UA 组 + `Content-Signal: search=yes,ai-train=no,use=reference`（第 31 行） |
| 尾段 | 1,233 | 174–247 | 我方 20 个组（= 仓库 1,232 B + 1 空行） |

合计 1,333 + 1,925 + 1,233 = 4,491。**三联都需在 Cloudflare 侧处理**：只关托管块，前面的 1,333 B Content-Signal 前言未必随之消失。

### 3.2 HEAD 与 GET 的长度分歧已能精确解释

`HEAD` 稳定返回 `Content-Length: 3259`，`GET` 稳定返回 `4491`。3,259 = 1,333 + 1,925 + 1，即**恰好等于「我方 Allow 规则开始之前」为止的长度**。

含义比"缓存不一致"严重：一个信任 HEAD 长度的客户端得到的是**一份不含任何 Allow 规则的 robots.txt**。这是 RFC 9110 层面的一致性缺陷，不是普通缓存抖动。

### 3.3 谁真的被挡：34 / 48

托管块内 48 个唯一 UA，全站 53 个具名 token，合并解析结果 **34 封禁 / 19 放行**。

**34 个在我方文件中没有对应组，任何解析实现下都被直接封禁**：

```
anthropic-ai, atlassian-bot, awariorssbot, awariosmartbot, baiduspider,
borderxbot, bytespider, ccbot, chathivecrawler, citibotsitecrawler, claude-web,
cotoyogi, diffbot, firecrawl, firecrawlagent, fishbot, google-agent,
google-cloudvertexbot, google-gemininotebook, google-notebooklm, googleother,
icc-crawler, instapaper, kimibot, magpie-crawler, meta-externalagent,
mistralai-training, navubot, omgili, petalbot, qualifiedbot, retool,
semrushbot-swa, wardbot
```

**14 个有我方 `Allow: /` 对应，靠等长 tie-break 取胜**（含通配组 `*`，其余 13 个为具名）：
`*`、`gptbot`、`claudebot`、`claude-user`、`chatgpt-user`、`perplexity-user`、`google-extended`、`applebot-extended`、`meta-externalfetcher`、`mistralai-user`、`kimi-user`、`cohere-ai`、`amzn-user`、`amazonbot`。

注：`oai-searchbot`、`claude-searchbot`、`perplexitybot` 不在托管块内，本就不受冲突影响。

### 3.4 tie-break 不是保险：换实现即翻盘

同一份文件，用两种真实存在的解析方式裁决 20 个主流 AI 抓取器：

| 解析实现 | allow | disallow |
|---|---:|---:|
| RFC 9309 合并 + 等长取宽松 | 18 | 2 |
| 文档顺序首个匹配组（大量简易爬虫如此） | 5 | **15** |

**13 个 agent 在两种实现下结论相反**：GPTBot、ChatGPT-User、ClaudeBot、Claude-User、Perplexity-User、Google-Extended、Amazonbot、Applebot-Extended、meta-externalfetcher、MistralAI-User、Kimi-User、cohere-ai、Amzn-User。

所以"`Allow` 大概率生效"只在严格 RFC 9309 解析器上成立。我方全部 `Allow: /` 与对方全部 `Disallow: /` **长度恰好相同**，一旦托管块改成 `Disallow: /insights/` 这类更长路径，宽松规则立即失效、全站 AI 抓取被切断。

### 3.5 一条与既有待办冲突的事实

`baiduspider` 在托管块内被 `Disallow: /`，我方无对应组，**合并解析下仍是封禁**。当前待办中有"百度站点主体更正（7 天锁定期）"一项——在 `baiduspider` 被封的前提下，该动作的收录收益接近于零。二者必须一起处理。

## 四、语料跨文件事实一致性（本轮新增）

线上实拉：`llms.txt` 10,364 B（与仓库逐字节相同）、`llms-full.txt` 25,300 B。

### 4.1 通过项

| 事实单元 | A `llms.txt` | B `llms-full.txt` | 判定 |
|---|---|---|---|
| Annex XIII 数据字段数 | 71 | 71（另处 "71 mandatory"） | 一致 |
| 公众咨询意见数 | 98 responses | 98 responses | 一致 |
| JTC 24 标准引用数 | 6 of the 8 | 6 of the 8 | 一致 |
| 回收料比例目标 | Cobalt 16% / Lead 85% / Lithium 6% | 同 | 一致 |
| eIDAS 密封验证有效期 | 三年 | 三年 | 一致 |
| 77(9) 通过时间 | 登记册 Q4 2026 / 通报 January 2027 | 同，且明标"两个来源" | **自洽，非矛盾** |

日期集合方向性健康：A 仅多出 **0** 个日期，B 多出 `2026-11-26`、`2026-11-30` 两个（Recent developments log 专属）。A 缺少 EUR 40M 门槛与"刊登后 20 天生效"两条——属索引文件的深度差异，不构成矛盾。

### 4.2 唯一实质矛盾：2026-08-18 碳足迹义务状态

同一个法定日期，两份文件给出**相反的法律状态**：

- A `llms.txt`：
  > **18 August 2026** (2026-08-18): Mandatory Carbon Footprint performance class labeling (A–E) **applicable** to EV traction batteries.
- B `llms-full.txt`：
  > subject to the "later of" rule tied to the carbon-footprint methodology delegated act, which is not yet adopted, **so the clock has not started**

今天是 2026-12-01，该日期已过。A 读作"已强制生效"，B 读作"尚未起算"。任何 AI 被问"碳足迹 A–E 等级现在是否强制"时，引用哪一份文件就会得到相反答案——这正是语料分片最容易放大的错误类型。我方对外定位是"法规事实可引用"，此处必须单向对齐。

建议改法（等长替换，不动其他字节）：

```
- **18 August 2026** (2026-08-18): Carbon Footprint performance class labelling (A–E) for EV traction batteries — deferred under the "later of" rule until the carbon-footprint methodology delegated act is adopted.
```

### 4.3 线上与仓库的偏差（非缺陷，供确认）

`llms-full.txt` 工作区 25,444 B、线上 25,300 B，差 144 B。差异内容是 JTC 24 六项标准（EN 18216 / 18219 / 18220 / 18221 / 18222 / 18223）的表格化扩充，**属未提交的进行中改动**，不是部署失败。本轮不对该文件做任何写入，避免与并行修改冲突。

### 4.4 合规红线扫描

两份语料对 `official(ly) certified/recognized`、`guarantee(d)`、`100% compliant/guarantee/accurate` 三类表述**命中 0**。线上 B 文件仍有一处 `the customer retains 100% intellectual property ownership`——属对客户数据归属的合同性陈述，非合规保证；工作区版本已改写为"归属与读取控制分别约定"，方向正确，待部署。

## 五、传输层复验（不列为缺陷）

首次抓取 `llms-full.txt` 出现 3 次 `IncompleteRead`（最接近的一次 25,166 / 25,300）。随后按编码分层测试：

| 请求方式 | 完整率 |
|---|---|
| `Accept-Encoding: identity` | 6/6（另 8/8 于 robots/llms/llms-full 三资源） |
| `Accept-Encoding: gzip`（chunked） | 6/6，解码后均 25,300 B |
| 默认 urllib | 间歇截断 |

结论：**不是站点缺陷**，是我方客户端与链路对大响应的间歇性截断；服务端在 identity / gzip 下稳定完整。已排除"语料被截断发布"这一可能性。

## 六、需要你来操作

| 优先级 | 事项 | 原因 |
|---|---|---|
| 🔴 P0 | Cloudflare 关闭 AI Crawl Control 的托管 robots.txt 注入 | 34 个 AI/搜索标识被直接封禁；连续第 3 日未处理 |
| 🔴 P0 | 同上，确认 1,333 B Content-Signal 前言是否一并消失 | 前言在 `BEGIN/END` 标记之外，可能独立存在 |
| 🟡 P1 | 若面向中国获客：解封 `baiduspider`，再执行百度主体更正 | 否则主体更正的收录收益为零 |
| 🟡 P1 | A 文件 2026-08-18 一行表述按 4.2 修正 | 跨文件矛盾，AI 引用会得到相反法律结论 |
| 🟢 P2 | Vercel/Cloudflare 侧查 HEAD 长度来源 | HEAD 宣称的 robots.txt 不含 Allow 规则，属协议层缺陷 |

## 七、待办与未量化项

- DE / FR hub 页与其 LMT 方案页正文重复 91%–94%，仍待压成 2 句概述 + 上下文内链（文案决策，非技术项）。
- `/portal-simulator/`（81 入链）与 `/security/`（77 入链）各补 1–2 条正文上下文内链。
- 未量化：`baiduspider` 解封后的实际抓取恢复情况——需在 Cloudflare 日志侧取数，当前无权限。
- 未量化：本轮未取得 CrUX / PageSpeed 数据（配额耗尽），性能结论仍基于构建产物体积。

## 八、附：本轮审计脚本

`robots_effective.py`（RFC 9309 裁决）、`robots_conflict.py`（合并 vs 顺序两种实现对比）、`robots_diff.py`（三段结构分解）、`ua_enum.py`（48 个 UA 配对）、`llms_consistency.py`（事实单元比对）、`llms_deep.py`（日期语境并列）、`delivery_probe.py` / `gzip_probe.py`（传输完整性）、`deadlink_check.py`（内部链接）。
