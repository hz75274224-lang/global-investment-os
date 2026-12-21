# 真真 · Global Investment OS

全球个人投资研究与决策操作系统（GIOS）：一套长期运行、数据驱动、可审计的
个人投资研究工作台。

核心理念：**先研究企业，再判断价格；先理解风险，再考虑收益；先验证策略，
再投入资金。**

> 本项目只提供研究、分析和决策辅助，不构成投资建议，不自动交易，也不把
> 未经验证的结论包装成确定性信号。研究候选池不是买入清单。

## 系统要回答的五个问题

1. 买什么？
2. 为什么买？
3. 什么价格值得买？
4. 买多少？
5. 什么情况下卖出或停止投资？

任何进入决策记录的候选标的，都必须逐项回答，并附来源、日期、假设和反方证据。

## 七大中心

| 中心 | 职责 | 当前状态 |
|---|---|---|
| 总控中心 | 资产总览、配置、风险预警、报告与决策记录 | 架构与模板 |
| 宏观与政策 | 官方数据、政策事件、事实/预测/观点分离 | 来源清单与数据模型 |
| 企业研究 | 商业模式、护城河、三张表、估值与安全边际 | 估值工具与模板 |
| 投资者与基金 | 哲学、标准、案例与失败案例 | 研究模板 |
| 市场与估值 | A股、港股、美股、ETF、利率、商品、外汇、南向资金 | 数据模型 |
| 组合与风险 | 多币种组合、集中度、回撤、压力测试 | 核心计算已实现 |
| 策略实验室 | 量化回测与期权研究 | 基础回测与 Black-Scholes 已实现 |

## Phase 1 已实现

- 无第三方依赖的 Python 核心包（`src/gios/`）。
- 组合多币种折算、权重、市场/行业敞口和用户自设上限检查。
- 收益、波动、最大回撤、Sharpe、Sortino、Calmar、集中度和压力测试。
- 企业利润率、ROE、ROIC、自由现金流、估值倍数、历史分位和 DCF 敏感性。
- Black-Scholes 定价、Greeks、内在/时间价值和到期收益结构。
- 信号滞后一期、计入交易成本与滑点的基础回测框架。
- 来源溯源模型：发布日期、数据期间、原始链接、抓取时间和主张类型。
- SQLite 数据底座 schema、初始化脚本和项目自检脚本。
- 企业、投资者、宏观、决策和周报模板。

## 快速开始

```bash
python3 scripts/check_project.py
python3 scripts/init_db.py --path data/processed/gios.sqlite3
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

个人参数请复制 `config/settings.example.yaml` 为 `config/local.yaml` 后填写。
`config/local.yaml` 已被 `.gitignore` 排除，不得提交真实资产、持仓、账户或密钥。

## 目录

```text
config/       示例配置、官方来源、初始研究池
database/     SQLite schema
docs/         章程、架构、路线图、数据治理、风控与研究流程
notebooks/    探索性研究（结论须沉淀回代码与报告）
reports/      模板与生成报告
scripts/      初始化与自检
src/gios/     核心计算包
templates/    研究与决策模板
tests/        单元测试
```

详见 [项目章程](docs/project-charter.md)、[架构](docs/architecture.md) 和
[路线图](docs/roadmap.md)。
