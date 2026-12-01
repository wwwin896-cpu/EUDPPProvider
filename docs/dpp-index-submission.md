# DPP Index 提交包（eudppprovider.com）

- 目录：https://dppindex.eu/dpp-directory
- 提交入口：https://dppindex.eu/submit-dpp-provider/new
- 整理日期：2026-11-30
- 提交人：Aden / info@eudppprovider.com

## 一、字段清单

| 字段 | 填写值 |
|---|---|
| Contact name | Aden |
| Contact email | info@eudppprovider.com |
| Listing name | EU DPP Provider |
| Country | China |
| Website | https://eudppprovider.com/ |
| Provider type | DPP Service Provider ✅ / DPP Consultant ✅ / Backup Provider ⬜ / Integrator ⬜ |
| Product groups | 仅 Batteries（两个已选类型各勾一次） |
| Features | 全部不勾（Hosted in the EU、Blockchain、Supplier portal、E-commerce plugins、MCP server 均无实证） |
| Certifications | 全部不勾（ISO/IEC 27001、9001、27701、LCA training、SOC 2、ISO 14001 均未持有） |
| Separate details per provider type | 开启 |
| 同意勾选框 | 两项均勾选 |

## 二、About（926 字符 / 上限 1000）

```
EU DPP Provider (SUZHOU GEEKTION TECHNOLOGY CO.,LTD) builds the battery passport data layer required by Regulation (EU) 2023/1542 and the ESPR, ahead of the 18 February 2027 obligation.

- Readiness review against the 71 Annex XIII data points, with a written gap register per battery type.
- EU DPP Registry onboarding: identifiers, roles, submission flow.
- Serialisation: GS1 Digital Link (/01/{GTIN}/21/{SERIAL}), EN 18220 carriers, UPI guidance.
- Hosted custody of passport data with field-level access rules and an audit trail of restricted reads.
- A public simulator to preview public and restricted passport views before a data model is committed.

We publish weekly research on the battery passport and the EU DPP Registry.

Technology and documentation only, not a notified body or EU authority; conformity assessment and CE marking stay with the manufacturer and its notified body.

Languages: EN, ZH, DE, FR, NL.
```

## 三、类型独立描述

### DPP Service Provider（331 字符）

```
Battery passport data layer for manufacturers and EU importers: Annex XIII data-point mapping, EU DPP Registry onboarding preparation, GS1 Digital Link serialisation, and hosted custody of passport data with field-level access rules and read audit trails. Public simulator available to preview public and restricted passport views.
```

### DPP Consultant（326 字符）

```
Advisory on EU battery passport readiness under Regulation (EU) 2023/1542: Annex XIII gap assessment, data governance and access-rights design, registry onboarding sequencing, supplier data collection. Publishes weekly regulatory research. Technology and documentation only; conformity assessment stays with the notified body.
```

## 四、提交前唯一待确认项

About 第 4 条写的是“提供托管服务”，不是“已运营生产环境”。若数据托管尚未上线、只有 `/portal-simulator/` 仿真入口，替换为：

```
- Passport data model design and phased rollout of hosted custody, with field-level access rules and an audit trail of restricted reads defined up front.
```

替换后 About 为 924 字符，仍在 1000 限制内。

## 五、合规红线（提交与上线后均适用）

1. 不勾任何未持有的认证——目录明示“企业自述、未经核实”，但客户会当作资质阅读，勾错即构成可追责的虚假陈述。
2. Country 填 China。经营主体为 SUZHOU GEEKTION TECHNOLOGY CO.,LTD（USCI 91320509MAEM4DKR87），不因“EU companies only”筛选而改填。
3. 目录明示：非 EU 注册簿、不做认证、收录不代表合规。站内不得出现“EU 认可”“经 DPP Index 认证”类表述。
4. 不声称已有签约客户、不声称公告机构资质。合格评定与 CE 标志由制造商及其公告机构负责。

## 六、审核通过后

- 记录厂商页 URL，作为外部实体提及一致性的引用点（该站页面被纳入其 `llms.txt`）。
- 观察一个月 referral 流量；若接近零，说明该目录导流价值有限，免费保留即可，不再投入维护成本。
- 目录条目只在服务范围实质变化时更新（例如新增产品组、拿到 ISO/IEC 27001、托管正式上线）。
