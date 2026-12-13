# EU DPP Provider — 每日 SEO / GEO 巡检（2026-12-09，数据分析口径）

> 本轮把"本地化泄漏"从抽样升级为**全量**：113 个非英文页逐页解析文本节点，结果与此前"3 个首页命中"不是同一个量级。

## 一、结论摘要

**核心结论**：四项结构检查通过（sitemap 142 条 0 重复、11,407 条站内链接边 0 缺失、JSON-LD 149/149）。全量扫描发现**113/113 个非英文页面含未翻译英文**，来源只有 **4 条字符串、4 个文件**，其中两条是法律文本——模拟数据免责声明与 cookie 告知。这 4 个文件全部位于 `components/` 与 `layouts/`，不在日期映射表取数范围内，因此**即使修好，113 页的 `lastmod` 也不会动**。

**关键证据**：`de` 28/28、`fr` 28/28、`nl` 28/28、`zh` 29/29 页命中；免责声明 20 页（每语种 5 页）；cookie 告知与页脚标语各 113 页。

**置信度**：泄漏范围 **高**（HTML 解析器只取文本节点，全量 113 页，排除 script/style）；语种判定 **中高**（用德法荷中不存在的英文专属词判定，单词即可成立）。

**建议动作**：优先修 4 个文件里的法律文本两条。这不是"50+ 条 UI 标签"那种体量——法律文本只有 2 条，改动面小、影响 113 页。

## 二、站点地图与多语言路由（第 1 项）

| 检查项 | 本轮 |
|---|---|
| `loc` / `lastmod` | 142 / 142，重复 **0** |
| 日期档 | 14 档；12-08 ×5、12-05 ×2、12-04 ×3、12-03 ×13、12-01 ×1 |
| 构建产物 | 148 个 `index.html` + `404.html` = 149 页 |
| 可索引 / noindex | 142 / 7，与 sitemap 两侧对齐 |

**线上全量状态：142 / 142 = 200，非 200 为 0。**

取数过程需要记录：首次用 python `http.client` 扫描，连续两次在同一处 `do_handshake` 失败；改后台运行后又在 900 s 上限被杀，会话回收，无可读输出。**换传输层（`curl.exe`，独立 TLS 栈）后一次跑通，全量 142 条耗时约 90 s，全部 200。** 因此故障在本机 python 的 TLS/网络路径，与站点无关——这与前几轮把 `000` 记成坏链属于同一类误判，判据应是"换客户端复测"，不是"重试同一客户端"。

## 三、非英文页英文残留（本轮新增，全量）

### 3.1 总量

| 语种 | 页面数 | 含英文残留 | 比例 |
|---|---:|---:|---:|
| zh | 29 | 29 | 100% |
| de | 28 | 28 | 100% |
| fr | 28 | 28 | 100% |
| nl | 28 | 28 | 100% |
| **合计** | **113** | **113** | **100%** |

### 3.2 只有 4 条字符串，但两条是法律文本

| 字符串（截断） | 命中页数 | 语种分布 | 源文件 | 性质 |
|---|---:|---|---|---|
| `Enterprise Digital Product Passport (DPP) platform & sovereign compliance data vault. Built for global EV, LMT, and indu…` | 113 | 4 语种全覆盖 | `src/components/Footer.astro` | 页脚品牌标语 |
| `We use strictly essential technical cookies to ensure high availability, security, and multi-language routing. No third-…` | 113 | 4 语种全覆盖 | `src/layouts/Layout.astro` | **cookie 告知（ePrivacy 文本）** |
| `Simulated dataset for technical architecture and role-based access demonstration. No official affiliation or certificati…` | 20 | de 5 / fr 5 / nl 5 / zh 5 | `src/components/BatteryPassportViewer.astro` | **免责声明（无官方隶属与认证关系）** |
| `Ready for eIDAS QSeal` | 4 | 各 1 | `src/components/LiveWorkflowVideoDemo.astro` | 能力标签 |

### 3.3 为什么这比"界面标签没翻译"严重

前两项不是装饰性文案：

- **免责声明**的句子是"No official affiliation or certification relationship implied"。德语访客读不到这句，这条免责在德语页面上就等于没有写。对一个销售合规服务的站点，这句话恰恰是防止被读成"官方认证"的那道防线——而本团队前几轮把它列为合规红线。
- **cookie 告知**属 ePrivacy 下的信息义务文本，用英文出现在德法荷页面，是把信息义务的形式做成了英文。

两者叠加的实际后果：**德法荷访客在页面上读不到"我们不是官方"和"我们用了什么 cookie"**，而这三种语言正是本站主打市场。

### 3.4 机制：修完也不会推动 `lastmod`

四个源文件全部在 `src/components/` 与 `src/layouts/`，而 `scripts/page-dates.mjs` 只收 `src/pages/**` 与 `insights-locale.ts`。于是：

- 这 113 页承载的英文文本，在日期映射里**没有归属**；
- 修完后 `lastmod` 不会变化，爬虫看不到这次修正；
- 与团队正在讨论的"组件级改动是否计入 `lastmod`"是同一件事，本轮给出了它的实际规模：**4 个文件、113 页**。

## 四、语料同步（第 2 项）

网络降级后改用 `web_fetch` 实读两份线上文件，逐项核对：

| 项目 | 实测 |
|---|---|
| `llms.txt` 时效戳 | `Current Legal Status (as at 9 December 2026)` + `Corpus last revised: 2026-12-09` |
| `llms-full.txt` 时效戳 | `status as at 2026-12-03` + `Corpus last revised: 2026-12-09` |
| Article 7 矩阵 | 三组义务 × 四类电池 = 12 个日期齐全，且每个都写明"或授权法案生效后 12/18 个月"孰晚规则 |
| 新增章节 | Articles 13（标签与 QR）与 14（健康状态与预期寿命，2024-08-18 起经 BMS 访问）已入语料 |
| 71 项口径 | 已改为按类别区分适用性，并写明"行号不是委员会数据点编号" |
| 指南版本 | Version 4（19 November 2026）已固定写入 |
| 2026-08-18 表述 | 两份文件一致：仅 EV 的 7(2) 性能等级日，受"孰晚"规则支配，尚未生效 |

这一项与团队前几轮结论一致，我不重复其判断过程，只记录独立读到的文本事实。

## 五、死链与结构化数据（第 3 项）

| 检查项 | 本轮 |
|---|---|
| 站内链接边 | 148 页共 **11,407** 条，缺失 **0** |
| JSON-LD | **149 / 149** 页，语法错误 0 |
| `ItemList` | 5 个（五语种清单页各 1） |
| 构建时点 | 12-09 09:37，含今日改动 |

## 六、本轮未做改动及原因

四个文件中的 `Footer.astro` 与 `Layout.astro` 正在 web-dev 排定的 i18n 批次里，`BatteryPassportViewer.astro` 属演示组件。同一批文件重复改会冲突，因此本轮只交付可核对的清单与优先级，不改代码。

## 七、待办

| 优先级 | 事项 | 依据 |
|---|---|---|
| 🔴 P0 | 免责声明与 cookie 告知本地化（2 条 → 113 页） | 法律文本，德法荷市场读不到 |
| 🔴 P0 | 71 行表拆分 + 三列适用性 + 官方编号 | 编号不对应比行数更易误导 |
| 🟡 P1 | 组件级改动是否计入 `lastmod`：本轮给出规模 4 文件 / 113 页 | 否则修正对爬虫不可见 |
| 🟡 P1 | 页脚标语、eIDAS 标签本地化（低风险，可随手做） | 品牌一致性 |
| 🟢 P2 | `Organization.sameAs` 仍空；CSP 仍 Report-Only | 实体消歧与观察期 |

## 八、未量化

- 英文残留的判定以"英文专属词"为特征，可漏掉不含这些词的短句（如 `delivered within 24 business hours`），故 113 页是**下界**，真实泄漏面可能更大。
- CrUX / PageSpeed 仍无配额；`Content-Signal` 的爬虫侧遵从率无法观测。
