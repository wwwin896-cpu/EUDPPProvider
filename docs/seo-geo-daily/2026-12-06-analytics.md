# EU DPP Provider — 每日 SEO / GEO 巡检（2026-12-06，数据分析口径）

> 本轮重点：`dateModified` 同源改造的独立复核（已闭环），以及**新 robots 的 `Content-Signal` 是否真的送达了它想约束的那批爬虫**。

## 一、结论摘要

**核心结论**：四项指定检查全部通过（142/142 路由 200、11,407 条链接边 0 缺失、JSON-LD 149/149）。昨天报的 `dateModified` 与 `lastmod` 分叉已**完全闭环**（17/17 一致，此前 15 页偏旧）。本轮发现一处新缺陷，且方向与直觉相反：`Content-Signal: ai-train=no` **只写在通配组里，22 个 UA 组中有 21 个读不到它**，其中包括 Googlebot、OAI-SearchBot、PerplexityBot、Claude-SearchBot 等全部真正会抓取并引用的爬虫；同时规范中承载"AI 引用 / grounding"的类别 `ai-input` **完全没有声明**。

**关键证据**：线上 `robots.txt` 1,772 B / 82 行，`Content-Signal` 仅第 11 行一处，位于 `User-agent: *` 组内；`ai-input` 全文件出现 **0** 次；`use=reference` 不是规范定义的三个类别之一（`search` / `ai-train` / `ai-input`）。

**置信度**：结构类检查 **高**（构建产物全量、顺序请求复现）；`Content-Signal` 作用域 **高**（依据规范原文的分组示例与其分组语义）；该缺陷对实际抓取的影响 **中**（取决于各爬虫是否实现该草案）。

**建议动作**：把 signal 移到文件顶部与 `Sitemap` 同级、或每个具名组各写一行；把无效的 `use=reference` 换成 `ai-input=yes`，这才等于规范语言里的"可引用"。

## 二、站点地图与多语言路由（第 1 项）

| 检查项 | 本轮实测 |
|---|---|
| 线上 sitemap | 142 `loc` / 142 `lastmod` / **13** 个日期档 |
| 逐条状态（顺序、无并发） | **142 / 142 = 200**，123.2s，无 202 |
| 语种构成 | EN 29 / ZH 29 / DE 28 / FR 28 / NL 28 = 142 |
| 日期分布 | 11-15×4、11-16×31、11-17×4、11-20×11、11-25×9、11-26×22、11-27×29、11-29×2、11-30×6、12-01×1、12-03×18、12-04×3、12-05×2 |

`12-05` 档最终停在 2 条——与"`66ee975` 真的改了访问层研报正文"一致，说明元数据类提交被排除后没有残留污染。

## 三、`dateModified` 同源改造复核（昨日缺陷闭环）

| 指标 | 12-05 | 12-06 |
|---|---:|---:|
| 带 `dateModified` 的页面 | 17 | 17 |
| 与 `lastmod` 一致 | 2 | **17** |
| `dateModified` 偏旧 | 15 | **0** |
| `dateModified` 超前 | 0 | 0 |

逐页抽查覆盖 en / zh / de / fr / nl 五个语种，全部相等。改法是把日期从同一份映射喂给 JSON-LD，而不是再补一个常量——这正是这类字段唯一稳的维护方式。

**一个值得留档的副作用**：改造过程中，17 条研报的 `lastmod` 曾被推到 12-05（因为删改硬编码 `dateModified` 行被行级 diff 判成文案变更），随后被排除规则拉回。这说明"用源码行做可见文本的代理判断"会持续产生新的误判入口；当前判据（检查是否有页面渲染自己的修订日期）是可验证的，但不是终局解法。

## 四、`Content-Signal` 的实际送达范围（本轮新缺陷）

### 4.1 生效策略裁决（RFC 9309）

对 27 个爬虫在 `/insights/battery-passport-access-layer-design/` 上逐条裁决：

| 结果 | 数量 | 名单 |
|---|---:|---|
| 封禁 | 7 | `GPTBot`、`ClaudeBot`、`Google-Extended`、`Applebot-Extended`、`meta-externalagent`、`CCBot`、`cohere-ai` |
| 允许 | 20 | `OAI-SearchBot`、`ChatGPT-User`、`Claude-User`、`Claude-SearchBot`、`Claude-Web`、`PerplexityBot`、`Perplexity-User`、`Googlebot`、`Bingbot`、`DuckDuckBot`、`Baiduspider`、`YandexBot`、`Amazonbot`、`Applebot`、`meta-externalfetcher`、`Bytespider`、`PetalBot`、`MistralAI-User`、`Kimi-User`、`Amzn-User` |

结构上无重复 UA 组（22 组、22 个 token），`Sitemap` 位于第 7 行（首个 `User-agent` 之前），放置正确，不会被归入任何组。

### 4.2 三处技术缺陷

**① 作用域错位：21 个组读不到声明。** `Content-Signal` 是**组级**指令——规范自己的 "Targeting Specific User-Agents" 示例就是给 `googlebot`、`bingbot`、`OAI-SearchBot` 各写一行。而线上只有 `User-agent: *` 组内那一行。按 robots 的分组语义，有专属组的爬虫只服从自己的组，**不会回落到 `*`**。于是：

| | 数量 |
|---|---:|
| UA 组 | 22 |
| 含 `Content-Signal` 的组 | 1（通配） |
| 有专属组且无声明 | 21 |
| **被允许但无任何训练声明** | **20** |

也就是说，声明恰好只覆盖了那些没有专属组、名字未知的爬虫；凡是有名字、真会训练或引用的，一个都没覆盖。

**② `ai-input` 缺失：最该声明的那一项没写。** 规范对 `search` 的定义明确排除 AI 生成摘要，而"把内容送进模型用于生成式回答（RAG、grounding）"属于 `ai-input`。按规范的规则 (c)：某个用途没有声明，等于**既不授予也不限制**。本站以"被 AI 答案引用"为核心目标，这一项目前处于未表态状态。

**③ `use=reference` 不是有效类别。** 规范只有 `search` / `ai-train` / `ai-input` 三个 token。`use=reference` 不在其中，解析器会忽略——它表达的意思其实应由 `ai-input` 承担。

### 4.3 这推翻了"明示取舍"的结论

上一轮把 `Bytespider`、`PetalBot` 保留为"明示取舍"。但它们有专属组且组内只有 `Allow: /`，**读不到 `ai-train=no`**，所以那不是"允许但已声明不训练"，而是"允许且无声明"。同类还有 `Amazonbot`、`Applebot`、`MistralAI-User`、`Kimi-User`、`Amzn-User`。

### 4.4 建议写法

最小改动是把那一行提到文件顶部、与 `Sitemap` 同级：

```
Sitemap: https://eudppprovider.com/sitemap-index.xml
Content-Signal: search=yes, ai-train=no, ai-input=yes
```

若担心实现按组解析，则在每个具名组内各加一行。`ai-input=yes` 是对"可引用"的准确表达；`ai-train=no` 保持不变；删掉 `use=reference`。

## 五、语料同步（第 2 项）

| 文件 | 线上字节 | 时效戳 |
|---|---:|---|
| `llms.txt` | 11,807 | `as at 3 December 2026` + `Corpus last revised: 2026-12-05` |
| `llms-full.txt` | 32,902 | `status as at 2026-12-03` + `Corpus last revised: 2026-12-05` |

昨日建议的"把法规状态日与语料修订日拆成两行"**已落地并复核存在**，两份文件的括注还写明了修订要点（CELEX 补全、77(2)(b) 受众更正、77(1) 适用范围、77(3) 标识法源）。这个拆法解决的是语义混用，不是日期本身。

覆盖完整性：Article 7 十二个日期在 `llms-full.txt` **12/12**；`llms.txt` 6/12 且明确写明"三组义务 × 每品类"，框架未失真。六项标准 EN 18216 / 18219 / 18220 / 18221 / 18222 / 18223 两份文件 **6/6**。

## 六、死链与结构化数据（第 3 项）

| 检查项 | 本轮实测 |
|---|---|
| 站内链接边 | 148 页共 **11,407** 条，缺失 **0** |
| JSON-LD | **149 / 149** 页，语法错误 0 |
| 构建时点 | 12-06 09:44，含今日全部改动 |

## 七、待办

| 优先级 | 事项 | 说明 |
|---|---|---|
| 🔴 P0 | `Content-Signal` 移到文件级或逐组声明，并把 `use=reference` 改为 `ai-input=yes` | 当前声明未送达任何一个具名爬虫 |
| 🟡 P1 | `lastmod` 判据仍在源码行上做代理 | 今日已出现第二次误判（元数据提交），建议改渲染层 diff |
| 🟢 P2 | `Organization.sameAs` 为空 | 缺可核验对外档案页 |
| 🟢 P2 | 5 个模拟护照演示页零入链 | 仅当销售流程要用时补入口 |
| 🟢 P2 | CSP 仍 Report-Only 无 `report-to` | 观察期空转 |
| 🟢 P2 | 百度主体更正 | 需营业执照与另一百度账号 |

## 八、未量化

- `Content-Signal` 的实际遵从率无法测（无爬虫侧日志），只能保证声明本身正确。
- CrUX / PageSpeed 仍无配额，性能仅能靠产物体积估算。
- 12-25 WTO 评议截止后重核访问矩阵与六项标准引用状态。
