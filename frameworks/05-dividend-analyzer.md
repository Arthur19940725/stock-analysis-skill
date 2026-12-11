# 05 · 股息质量与资本回报

**触发：** 股息、分红、dividend、yield、派息率、DRIP、除息日、高息陷阱、回购。

## 执行

1. 分开普通股息、特别股息和资本返还；核验频率、声明状态、除息/支付日和币种。
2. 计算 TTM 普通现金股息收益率、已正式宣告股息年化后的指示性远期收益率及 5 年历史位置。
3. 计算普通股息每股 3/5/10 年 CAGR，解释削减、暂停、特别股息和 FX。
4. 同时计算 GAAP/正常化盈利派息率与 FCF/AFFO 派息率；EPS 或分母为负时标 `NM`。
5. 分析未来 24 个月覆盖：经营现金流、资本开支、利息、债务到期、监管资本和固定承诺。
6. 用固定权重评 1—10 安全分：盈利/现金覆盖 30%、资产负债表 25%、周期韧性 20%、政策与历史 15%、治理/监管 10%。列证据；分数不直接决定股票评级。
7. 分开现金股息、毛回购、股票发行/SBC 和净回购；通过净股数评价回购，不加入 `Cash_s`。
8. 检查回购价格纪律、是否仅抵消 SBC，以及再投资/并购/去杠杆/分红的优先级。
9. 10/20 年股息只给熊/基/牛情景演示，列初始股息、增长、通胀和关键假设，不赋主观概率，不称预测。
10. DRIP 演示列初始金额、再投资日期/价格、税费、预扣税、手续费、FX 与碎股假设。
11. 未来日期只有公司正式宣告后才标“已确认”。
12. 检查股价暴跌导致高收益率、FCF 下降、负盈利、杠杆上升、再融资、结构性衰退和削减信号。
13. 按[决策模型](../references/decision-model.md)核定从 `P0` 买入至期末取得权利的税前每股 `Cash_s`，分别列已支付和期末应收。普通现金股息按适用市场的除息日确认买方资格，特殊分配核对交易所公告，再与目标价或复权序列去重。[美国 SEC 关于除息日的说明](https://www.investor.gov/introduction-investing/investing-basics/glossary/ex-dividend-dates-when-are-you-entitled-stock-and)

REIT 使用 AFFO，MLP 使用 distributable cash flow，银行增加资本约束。非派息公司把股息标“不适用”，转而研究资本配置，不自动扣分。

## 输出

顶部：

```text
股息状态｜TTM 收益率｜5 年位置｜增长率｜覆盖率｜安全分｜净回购｜主要削减风险｜截止时间
```

HANDOFF：`dividend_status`、`current_dividend`、`yield`、`dates`、`growth_rates`、`payout`、`safety_score`、`cash_distribution_by_scenario`、`buybacks`、`capital_allocation_assessment`、`cut_triggers`、`gaps`。
