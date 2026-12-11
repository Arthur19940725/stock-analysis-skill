# 09 · 定义风险期权策略

**触发：** 期权、options、看涨、看跌、covered call、cash-secured put、价差、iron condor、Greeks。

## 输入

核验标的与主交易所、方向/区间、期限、最大损失、持股数量、是否接受指派、账户权限、波动率观点，以及是否跨越财报/除息日。

复核已有头寸时，可按已核验的合约条款、成交净额、数量及乘数计算约定时点的条件损益。记录成本来源，说明是否含费。计算当前平仓价、实时浮盈亏或提出新的可执行订单时，须另取当前报价。

## 可执行数据闸门

选择新合约或估算可成交的开仓、平仓价格时，取得与标的价同步、带时间戳的双边期权链，再给具体 strike、expiry 和报价。每条腿必须有：

```text
buy/sell | call/put | expiry | strike | bid | ask | mid
quantity | actual multiplier | volume | open interest | IV
American/European | settlement | quote timestamp/delay
```

要求 `bid > 0`。单边报价、错时链、零 bid、异常价差、非标准调整合约或缺少关键字段时，标“仅参数化/不可执行”。

## 策略与计算

1. 从备兑看涨、现金担保卖权、牛/熊垂直价差、日历、铁鹰和其他最大损失封顶结构中选一个主策略，并给“不交易期权”的基准选项。
2. 默认禁止裸卖 call 和损失不封顶结构。
3. 用逐腿权利金、数量和实际 multiplier 计算初始现金流。
4. 先约定评估日、平仓或持有方式。各腿同日到期时，按合约结算方式逐腿计算到期损益；备兑和保护性组合计入正股。从该损益函数求最大收益、最大损失及盈亏平衡，说明无上界等边界。
   跨到期日时，近腿到期按结算条款计价，尚存的远腿按当时价值计价。例如每股净支出 D 的标准同执行价看涨日历价差，假设近腿未提前指派、到期按内在价值结清且远腿同时平仓，忽略费用，每股损益为 `远腿平仓价值 − max(标的价 − 执行价, 0) − D`。远腿价值未知时，只给可从结构确定的边界；估算时列出剩余期限、隐含波动率等假设，所得盈亏平衡及峰值随情景变化。若近腿已指派或继续持有远腿，按实际剩余期权、股票和现金流另算。[OIC 看涨日历价差说明](https://www.optionseducation.org/strategies/all-strategies/long-call-calendar-spread-call-horizontal)
5. 把 mid 标为理论价，同时给保守成交成本范围；佣金、交易所和指派费用另列。
6. 分开到期损益与到期前市值变化。
7. 给 Greeks 的模型、估值时间和单位。
8. 不把 Delta 直接称为盈利概率。无经校准样本外真实世界模型时写“真实世界盈利概率=不可得”；风险中性结果明确标模型隐含。
9. 单列提前行权、除息前指派、pin risk、Gamma、Theta、IV、流动性、滑点和跳空。
10. 用可观察条件定义止盈/止损、剩余期限、标的失效位、IV、滚动/指派和事件后处理。
11. 股票论点 NR 或存在关键否决项时，除保护已有仓位外不使用杠杆方向策略。

无合格链时，新策略只给适用结构、DTE/Delta/行权价选取规则、必要字段和计算步骤。已有头寸仍可交付由成交记录和合约条款支持的结果，并标出当前缺价的项目。

## 输出

顶部：

```text
数据状态｜方向｜策略与各腿到期日｜评估日与处置方式｜成本/信用及口径｜可确定损益边界｜情景估计与假设｜关键风险｜刷新要求
```

HANDOFF：`chain_status`、`timestamp`、`underlying_price`、`implied_move`、`term_structure`、`skew`、`liquidity`、`strategy_status`、`strategy`、`management_plan`、`assignment_and_dividend_risk`、`refresh_requirements`。
