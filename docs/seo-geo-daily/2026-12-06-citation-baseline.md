# AI 引用基线 · 2026-12-06（首次测量）

> 三个动作里唯一此前完全空白的维度：我们在 AI 答案里出不出现、被谁抢走。

## 一、方法与其局限

用 8 条固定查询（英/德/法/荷四语），覆盖三类意图：

| 编号 | 意图 | 查询 |
|---|---|---|
| Q1 | 责任主体 | EU battery passport requirements 2027 who is responsible manufacturer |
| Q2 | 数据清单 | battery passport data requirements Annex XIII Regulation 2023/1542 list of data points |
| Q3 | 供应商选型 | battery passport service provider solution EU DPP platform vendor |
| Q4 | 供应商选型 | digital product passport provider ESPR compliance service Europe |
| Q5 | 责任主体（德） | Batteriepass Pflichten 2027 Anbieter Software Datenpunkte |
| Q6 | 供应商选型（法） | passeport batterie UE exigences 2027 prestataire solution conformité |
| Q7 | 供应商选型（荷） | batterijpaspoort EU vereisten 2027 leverancier oplossing |
| Q8 | 品牌 | "eudppprovider.com" |

记录的是**检索层返回的来源域名**，不是直接抓取 ChatGPT / Perplexity 的回答。

**局限必须写明**：这是「检索层可见度」，不等于「AI 答案里的引用」。真正的引用测试需要在 ChatGPT / Gemini / Perplexity 手动跑同一组问题。但检索层是必要条件——答案引擎的 grounding 来源几乎都出自可检索网页，检索层 0 命中时，答案层基本不可能命中。所以这里测的是天花板，不是天花板下面那层装修。

## 二、结果

### 命中数

| 编号 | 我们出现 | 前 9 条来源 |
|---|---|---|
| Q1 | 0 | EC、environmentenergyleader、thebatterypass.eu、z2data、circunomics、facebook、digiprodpass、carraglobe、passportlab |
| Q2 | 0 | passportdigital.eu、thebatterypass.eu、EC（PDF）、EUR-Lex、myproductpassport.eu、tracepass、traceable.digital、bdemerson、arianee |
| Q3 | 0 | kiwa、yellow3.io、digital-product-passport.pro、spherity、circuland、dataart、tracextech、minespider、dppindex.eu |
| Q4 | 0 | EC、intertek、itemactive、trustrace、worldly、digital-product-passport.pro、tributech、eudigitalproductpassport.org、lexisnexis |
| Q5 | 0 | tuvsud、wiley、haufe、photovoltaik.eu、instagram、deutsche-handwerks-zeitung、linkedin、4flow、fraunhofer IESE |
| Q6 | 0 | passportlab、environmentenergyleader、siliconexpert、circunomics、siemens、carraglobe、EC、automotive-iq、large-battery |
| Q7 | 0 | large-battery、batterycompetencecluster、EC、environmentenergyleader、kneppelhout、tno、siemens、ondernemersplein.overheid、digiprodpass |
| Q8 | **9/9** | 全部为本站页面 |

### 来源集中度（8 条通用查询合计）

| 来源 | 出现次数 | 性质 |
|---|---|---|
| europa.eu（欧盟官方） | 5 | 一手信源，不可竞争 |
| environmentenergyleader.com | 3 | 行业媒体 |
| thebatterypass.eu / circumstanomics / digiprodpass / carraglobe / passportlab / large-battery / siemens / digital-product-passport.pro | 各 2 | 厂商博客与聚合站 |

### 外部引用数：0

查询 `"eudppprovider.com"`，前 9 条结果**全部是本站自有页面**。没有任何第三方页面提到或链接这个域名——没有目录收录、没有媒体提及、没有同行引用。

这是本次基线最重要的一条数据。

## 三、四个结论

**1. 品牌词 100%，通用词 0/8。**
品牌词满分只说明站点被正常索引，不说明被信任。两者之间没有任何关系。

**2. 信息类查询被欧盟官方锁死。**
Q1 / Q2 / Q4 / Q6 / Q7 五条里有 europa.eu。这层不值得争，也争不到。与之并列的是一批厂商博客——它们不是靠权威赢的，是靠覆盖广度。

**3. 商业类查询完全由厂商博客与目录站占据，且没有一家靠技术纵深取胜。**
Q3 九条来源里顶峰是 Kiwa（认证机构）、Siemens（工业巨头）和一圈 DPP 初创。没有任何一家以条款级技术深度立身。这一层本该是我们的位置。

**4. 最刺眼的一条错位：**
Q1 结果第 5 名是 circumstanomics 的《EU Battery Passport: 71 Data Points Explained (2027)》——一篇讲 71 个数据点的博客，排在我们那张逐行核对过原文的 71 项清单表前面。我们手上的资产更细，但没有排名。

顺带发现一个现成的内容缺口：Q2 的来源里，同一件事在流传三个数字——我们和 Commission 口径的 71、tracepass 口径的「EV/LMT 各 55、工业 40」。差异来自统计口径（强制 / 可选 / 全部），但目前没人把它一次讲清。这种「表面矛盾」正是最容易拿到引用的题目。

## 四、这意味着什么

AI 答案选引用源，靠的是实体在网络上被交叉印证。一个只有自述、没有他述的域名，哪怕内容正确，也难被选为引用源——答案引擎无法确认这个实体是谁。所以这不是文案问题，是实体信号问题，改页面改不动。

## 五、下个月的动作（按成本排序）

1. **进目录。** 最低成本，直接命中 Q3 / Q4 的来源池：yellow3.io 的 battery passport provider 列表、digital-product-passport.pro/directory、dppindex.eu。这三家在本次基线里实际出现在结果中。**收录条件与是否收费尚未核实，核实前不提交。**
2. **让数据可被引用。** 71 项清单页已挂 ItemList，下一步是给它一个稳定锚点（可下载 xlsx + 固定 URL），让第三方有东西可以指过来。
3. **补「71 / 55 / 40」口径说明页。** 一篇把三层统计口径讲清的短文，比再写十篇综述更容易被引。
4. **真正的引用测试。** 在 ChatGPT / Gemini / Perplexity 手动跑 Q1–Q4，记录是否有我们、有谁。按月。

## 六、复测协议

同一组查询、同一顺序、同一记录字段。每次只比较两个数字：**通用查询命中数**、**外部引用域名数**。其余字段仅作原因分析，不参与趋势判断。
