# Detailed Instruction

## 1. Purpose of This Document

This document explains the full logic of the Aircraft Asset Screening Tool V2 in a way that lets another user understand:

- what every input parameter means
- where each piece of data comes from
- which values are entered manually
- which values come from CSV assumption files
- which values come from public internet search
- which values are calculated inside the program
- how the final recommendation is produced

The app is a screening tool, not a formal aircraft appraisal, not a lease pricing system, and not a technical due diligence replacement.

## 2. High-Level Program Structure

Main application entry:

- `app.py`

Main business logic modules:

- `src/analysis.py`
- `src/valuation.py`
- `src/risk.py`
- `src/recommendation.py`
- `src/explain.py`
- `src/finance.py`
- `src/market.py`
- `src/batch.py`
- `src/web_review.py`
- `src/utils.py`

Main assumption and sample data files:

- `data/aircraft_base_values.csv`
- `data/engine_adjustments.csv`
- `data/market_trends.csv`
- `data/sample_batch_input.csv`

Configuration file:

- `.env`

## 3. Main Screens in the App

The Streamlit app has 3 main areas:

### 3.1 Single Aircraft Analysis

Used to manually analyze one aircraft at a time.

### 3.2 Batch CSV Analysis

Used to upload a CSV and screen multiple aircraft rows in one run.

### 3.3 Market Trend Dashboard

Used to show:

- static family-level trend assumptions from CSV
- engine assumption table from CSV
- live internet-updated market summary generated from public search results and DeepSeek

## 4. Every Input Parameter and Where It Comes From

These inputs are shown in the `Single Aircraft Analysis` tab and are also required for batch CSV analysis.

### 4.1 `aircraft_type`

Meaning:

- the aircraft model being screened

Source:

- selected by the user in the UI
- dropdown values are loaded from `data/aircraft_base_values.csv`

Used in:

- aircraft family identification
- base value lookup
- usage threshold logic
- default LRF selection
- engine adjustment matching
- market trend lookup
- maintenance reserve proxy family logic
- live market search queries

### 4.2 `age_years`

Meaning:

- aircraft age in years

Source:

- manually entered by the user
- in batch mode, from uploaded CSV

Used in:

- age band mapping in valuation
- technical risk scoring

### 4.3 `flight_hours`

Meaning:

- total flight hours

Source:

- manually entered by the user
- or from batch CSV

Used in:

- usage adjustment in valuation
- technical risk scoring
- maintenance reserve proxy

### 4.4 `flight_cycles`

Meaning:

- total flight cycles

Source:

- manually entered by the user
- or from batch CSV

Used in:

- cycle-sensitive usage adjustment
- technical risk scoring
- maintenance reserve proxy

### 4.5 `status`

Meaning:

- whether the aircraft is operating or stored

Allowed values:

- `Active`
- `Stored`

Source:

- selected by the user
- or read from batch CSV

Used in:

- valuation status adjustment
- technical risk scoring
- recommendation rules

### 4.6 `engine_type`

Meaning:

- engine designation entered by the user, for example `CFM56-5B`, `LEAP-1A`, `GE90`, `TRENT XWB`

Source:

- manually entered by the user
- or read from batch CSV

Used in:

- matching engine assumptions in `data/engine_adjustments.csv`
- engine value adjustment
- engine risk adjustment
- maintenance reserve multiplier

### 4.7 `llp_remaining_pct`

Meaning:

- estimated LLP remaining percentage

Source:

- entered manually
- or read from batch CSV

Used in:

- maintenance adjustment in valuation
- technical risk scoring
- maintenance reserve proxy
- recommendation rules

### 4.8 `next_shop_visit_years`

Meaning:

- estimated years until next major shop visit

Source:

- entered manually
- or read from batch CSV

Used in:

- maintenance adjustment in valuation
- technical risk scoring
- maintenance reserve proxy
- recommendation rules

### 4.9 `market_demand_score`

Meaning:

- internal screening score from 1 to 5

Source:

- manually entered
- or from batch CSV

Interpretation:

- `5` strongest
- `1` weakest

Used in:

- demand adjustment in valuation
- recommendation rules

Note:

- this is a manual internal screening input
- it is different from the live internet-updated market summary

### 4.10 `monthly_lease_rate_usd`

Meaning:

- current or assumed monthly rent in USD

Source:

- manually entered
- or from batch CSV

Used in:

- LRF value calculation
- lease scenario / NPV module

### 4.11 `lrf_pct`

Meaning:

- lease rate factor entered as a decimal

Example:

- `0.0075` means 0.75% per month

Source:

- pre-filled from code using family default
- user can override it
- in batch mode it comes from CSV

Default logic source:

- `src/valuation.py`

### 4.12 `current_lease_status`

Meaning:

- whether the aircraft is on lease or off lease

Allowed values:

- `On Lease`
- `Off Lease`

Source:

- user input or batch CSV

Used in:

- lease adjustment in valuation
- adjusted LRF value
- recommendation rules

### 4.13 `operator_credit_score`

Meaning:

- simple screening proxy for operator / lessee credit

Source:

- user input or batch CSV

Range:

- `1` to `5`

Used in:

- credit adjustment in valuation
- adjusted LRF value

### 4.14 `remaining_lease_years`

Meaning:

- remaining term for the lease scenario model

Source:

- user input or batch CSV

Used in:

- lease NPV calculation

### 4.15 `discount_rate_pct`

Meaning:

- annual discount rate used in the simplified NPV model

Source:

- user input or batch CSV

Used in:

- lease NPV calculation

### 4.16 `residual_value_pct_of_reference`

Meaning:

- residual value assumption expressed as a percentage of the computed reference value

Source:

- user input or batch CSV

Used in:

- residual value inside lease NPV module

## 5. CSV Files and What They Mean

### 5.1 `data/aircraft_base_values.csv`

Purpose:

- base aircraft value by model and age band

Main columns:

- `aircraft_type`
- `age_band`
- `base_value_usd_m`

Used in:

- `src/valuation.py`

This file is the starting point for depreciation-based valuation.

### 5.2 `data/engine_adjustments.csv`

Purpose:

- add engine-specific overlays by aircraft family

Main columns:

- `aircraft_family`
- `engine_pattern`
- `value_adj_pct`
- `risk_adj_score`
- `maintenance_reserve_multiplier`
- `notes`

Used in:

- `src/market.py`
- `src/analysis.py`
- `src/valuation.py`
- `src/risk.py`
- `src/finance.py`

How it works:

- the app maps `aircraft_type` to a family
- the app matches `engine_pattern` against the user-entered `engine_type`
- if matched, the row provides:
  - value adjustment
  - risk score uplift
  - reserve multiplier

### 5.3 `data/market_trends.csv`

Purpose:

- store static family-level market assumptions

Main columns:

- `aircraft_family`
- `market_segment`
- `demand_outlook`
- `lease_rate_trend_pct`
- `value_trend_pct`
- `commentary`

Used in:

- valuation adjustments
- dashboard display
- contextual input to the live market summary

This is the static assumption layer.

### 5.4 `data/sample_batch_input.csv`

Purpose:

- example file showing batch input format

Used in:

- batch upload template

## 6. Internet Data and Where It Is Used

The app also uses public internet search in `src/web_review.py`.

This internet component is used in two places:

### 6.1 Live Market Summary

In the Market Trend Dashboard:

- the app builds aircraft-type-specific search queries
- the app fetches public web search results through DuckDuckGo HTML
- the app extracts result title, URL, and snippet
- the app sends those snippets to DeepSeek
- DeepSeek writes a live market summary

Data origin:

- public internet search snippets
- not from the CSV assumption files

### 6.2 Post-Analysis Reasonability Review

After a single-aircraft analysis:

- the app runs public search again
- the app also generates a live market summary
- DeepSeek then reviews whether the computed conclusion looks directionally reasonable

This means the reasonability review uses:

- internal model outputs
- public web evidence
- live market summary generated from the same evidence pipeline

## 7. Family Identification Logic

Family mapping lives in `src/utils.py`.

Examples:

- `A320-200`, `A321neo` -> `narrowbody_a320_family`
- `B737-800`, `B737 MAX 8` -> `narrowbody_b737_family`
- `A330-300` -> `widebody_a330_family`
- `A350-900` -> `widebody_a350_family`
- `B777-300ER` -> `widebody_b777_family`
- `B787-9` -> `widebody_b787_family`
- `E195-E2` -> `regional_ejet_family`

This family mapping drives:

- default LRF
- usage thresholds
- trend assumption lookup
- engine assumption lookup
- reserve proxy family logic

## 8. Core Calculation Logic

### 8.1 Depreciation Value

Implemented in:

- `src/valuation.py`

Process:

1. Map `age_years` to an age band
2. Look up base value from `aircraft_base_values.csv`
3. Calculate usage adjustment from flight hours and cycles
4. Apply status adjustment
5. Apply demand adjustment
6. Apply lease adjustment
7. Apply credit adjustment
8. Apply maintenance adjustment
9. Apply family calibration adjustment
10. Apply engine adjustment
11. Apply market trend adjustment
12. Multiply base value by total adjustment

Important note:

- this model is a heuristic screening model
- it is not a full appraisal methodology

### 8.2 Usage Adjustment

Implemented in:

- `src/valuation.py`

Logic:

- different aircraft families use different thresholds
- narrowbodies and regional jets are more cycle-sensitive
- modern widebodies are less cycle-sensitive and use softer thresholds

This is one of the main V2 upgrades compared with V1.

### 8.3 Family Calibration

Implemented in:

- `src/valuation.py`

Purpose:

- apply a family-level bias reflecting broad market positioning

Examples:

- stronger adjustment for newer families such as A350 and B787
- weaker or negative adjustment for very large aircraft families

### 8.4 Engine Adjustment

Source:

- `data/engine_adjustments.csv`

Applied in:

- depreciation valuation
- LRF valuation
- technical risk
- reserve proxy

### 8.5 Market Trend Adjustment

Source:

- `data/market_trends.csv`

Applied in:

- depreciation valuation using `value_trend_pct`
- LRF valuation using `lease_rate_trend_pct`

### 8.6 LRF Value

Implemented in:

- `src/valuation.py`

Raw formula:

- `raw_lrf_value_m = monthly_lease_rate_usd / lrf_pct / 1,000,000`

Then the app applies:

- maintenance adjustment
- status adjustment
- lease adjustment
- credit adjustment
- engine adjustment
- market trend lease adjustment

### 8.7 Reference Value

Implemented in:

- `src/valuation.py`

Logic:

- if LRF value exists, reference value = 50% depreciation + 50% LRF
- if no LRF value, reference value = depreciation value

### 8.8 Lease Scenario / NPV

Implemented in:

- `src/finance.py`

Inputs:

- monthly lease rate
- remaining lease years
- discount rate
- residual value

Logic:

1. discount each monthly rent payment
2. discount the residual value at the end of the lease term
3. sum both to produce total lease NPV

This is a simplified time-value screening view.

### 8.9 Maintenance Reserve Proxy

Implemented in:

- `src/finance.py`

Inputs:

- aircraft family
- flight hours
- flight cycles
- LLP remaining
- next shop visit timing
- engine reserve multiplier

Logic:

1. start from a family-level base monthly reserve assumption
2. scale by utilization
3. scale by LLP condition
4. scale by shop-visit timing
5. scale by engine multiplier

Outputs:

- monthly reserve proxy
- annual reserve proxy

### 8.10 Technical Risk

Implemented in:

- `src/risk.py`

Risk drivers:

- age
- flight hours
- flight cycles
- LLP remaining
- next shop visit
- status
- engine risk uplift

Final label:

- `0-4` -> Low
- `5-9` -> Medium
- `10+` -> High

### 8.11 Recommendation

Implemented in:

- `src/recommendation.py`

Main inputs:

- reference value
- technical risk
- market demand
- asset status
- lease status
- LLP remaining
- next shop visit timing
- lease NPV
- maintenance reserve burden

Logic:

- `PASS` when risk or near-term burden is too high
- `BUY` when technical and commercial profile are supportive
- otherwise `WATCH`

The engine is rules-based and intentionally explainable.

### 8.12 Reasoning Bullets

Implemented in:

- `src/explain.py`

The app converts internal results into readable statements covering:

- age/value positioning
- utilization
- maintenance condition
- status and lease context
- demand
- LRF reference
- engine assumption
- market trend
- lease NPV
- reserve proxy
- final risk and recommendation summary

## 9. Full Program Flow for Single-Aircraft Analysis

This is the actual runtime sequence:

1. User opens the app
2. Streamlit loads cached CSV files
3. User enters aircraft and market inputs
4. User clicks `Run V2 Analysis`
5. `app.py` calls `src.analysis.build_analysis_payload`
6. `src.market.py` matches engine assumptions and market trend assumptions
7. `src.valuation.py` computes depreciation value
8. `src.valuation.py` computes LRF value if lease rate exists
9. `src.valuation.py` computes reference value
10. `src.risk.py` computes technical risk
11. `src.finance.py` computes lease NPV
12. `src.finance.py` computes maintenance reserve proxy
13. `src.recommendation.py` produces BUY / WATCH / PASS
14. `src.explain.py` builds reasoning bullets
15. `app.py` displays all result sections
16. If user clicks `Run Web-Backed LLM Review`, the app:
    - collects public web snippets
    - builds a live market summary through DeepSeek
    - asks DeepSeek whether the conclusion looks reasonable
    - displays both the summary and the evidence used

## 10. Full Program Flow for Batch Analysis

1. User opens `Batch CSV Analysis`
2. User uploads CSV
3. App validates required columns
4. App loops through rows
5. Each row is sent through the same shared analysis pipeline
6. App builds an output table with:
   - reference value
   - lease NPV
   - reserve proxy
   - risk
   - recommendation
   - market outlook
   - engine assumption
   - notes
7. User can download the result CSV

## 11. What Comes From CSV vs What Comes From the Internet vs What Is Computed

### CSV-based

- aircraft base values
- engine overlays
- static market trend assumptions
- sample batch data

### Internet-based

- live market search snippets
- live market summary generated by DeepSeek from public search snippets
- post-analysis reasonability review generated by DeepSeek

### Computed inside the app

- age band
- aircraft family
- all valuation adjustments
- depreciation value
- LRF value
- reference value
- technical risk score
- lease NPV
- maintenance reserve proxy
- recommendation
- reasoning bullets

## 12. Important Interpretation Guidance

This app is best used as:

- a first-pass investment screening aid
- a portfolio / interview artifact
- a structured example of technical-to-financial thinking

It should not be treated as:

- a final appraisal
- a formal lease pricing tool
- a complete maintenance model
- a legal or transaction approval tool

## 13. Practical Summary

If someone wants to understand where a displayed number came from, the answer is:

- base asset values: `data/aircraft_base_values.csv`
- engine-specific effects: `data/engine_adjustments.csv`
- static family market tone: `data/market_trends.csv`
- live market tone: public internet search + DeepSeek in `src/web_review.py`
- valuation math: `src/valuation.py`
- technical risk: `src/risk.py`
- lease NPV and reserve proxy: `src/finance.py`
- final recommendation: `src/recommendation.py`
- reasoning text: `src/explain.py`
- full orchestration: `src/analysis.py`

That is the full logic path of the application.

---

# 中文说明

# 详细说明

## 1. 这份文档的目的

这份文档用于完整解释 Aircraft Asset Screening Tool V2 这套程序，让其他人能够清楚理解：

- 每一个输入参数代表什么
- 每一个数据是从哪里来的
- 哪些数据是用户手工输入的
- 哪些数据来自本地 CSV 假设文件
- 哪些数据来自互联网公开搜索
- 哪些结果是程序内部计算出来的
- 最终推荐结论是如何形成的

这套工具的定位是“筛选级”工具，不是正式飞机评估报告，不是完整租赁定价系统，也不是正式技术尽调替代品。

## 2. 程序的整体结构

主入口文件：

- `app.py`

主要业务逻辑模块：

- `src/analysis.py`
- `src/valuation.py`
- `src/risk.py`
- `src/recommendation.py`
- `src/explain.py`
- `src/finance.py`
- `src/market.py`
- `src/batch.py`
- `src/web_review.py`
- `src/utils.py`

主要假设和样例数据文件：

- `data/aircraft_base_values.csv`
- `data/engine_adjustments.csv`
- `data/market_trends.csv`
- `data/sample_batch_input.csv`

配置文件：

- `.env`

## 3. App 里的主要界面

这个 Streamlit 程序目前有 3 个主要功能区域：

### 3.1 Single Aircraft Analysis

用于手工输入一架飞机并做单机分析。

### 3.2 Batch CSV Analysis

用于上传一个 CSV，一次性分析多架飞机。

### 3.3 Market Trend Dashboard

用于展示：

- 来自本地 CSV 的静态市场假设
- 发动机假设表
- 通过公网搜索和 DeepSeek 生成的实时市场摘要

## 4. 每一个输入参数是什么意思，以及它从哪里来

下面这些参数会出现在 `Single Aircraft Analysis` 页面中，在 batch 模式下也需要提供。

### 4.1 `aircraft_type`

含义：

- 被分析的飞机型号

来源：

- 用户在界面中选择
- 下拉框的候选值来自 `data/aircraft_base_values.csv`

用途：

- 确定 aircraft family
- 查 base value
- 判断 flight hours / flight cycles 的阈值逻辑
- 决定默认 LRF
- 匹配发动机调整
- 匹配市场趋势
- 决定 maintenance reserve proxy 的基准逻辑
- 生成实时市场搜索关键词

### 4.2 `age_years`

含义：

- 飞机机龄，单位是年

来源：

- 用户手工输入
- 或者来自 batch CSV

用途：

- 映射 age band
- 技术风险评分

### 4.3 `flight_hours`

含义：

- 飞行小时数

来源：

- 用户输入
- 或 batch CSV

用途：

- valuation 中的使用强度调整
- risk 模块中的技术风险评分
- maintenance reserve proxy

### 4.4 `flight_cycles`

含义：

- 飞行循环数

来源：

- 用户输入
- 或 batch CSV

用途：

- valuation 中的循环敏感度调整
- technical risk 评分
- maintenance reserve proxy

### 4.5 `status`

含义：

- 飞机当前状态，是否在运营

允许值：

- `Active`
- `Stored`

来源：

- 用户选择
- 或 batch CSV

用途：

- valuation 的状态调整
- risk 的状态评分
- recommendation 决策逻辑

### 4.6 `engine_type`

含义：

- 发动机型号，例如 `CFM56-5B`、`LEAP-1A`、`GE90`、`TRENT XWB`

来源：

- 用户输入
- 或 batch CSV

用途：

- 去 `data/engine_adjustments.csv` 中匹配发动机假设
- 决定 engine-specific value adjustment
- 决定 engine risk adjustment
- 决定 maintenance reserve multiplier

### 4.7 `llp_remaining_pct`

含义：

- LLP 剩余比例

来源：

- 用户输入
- 或 batch CSV

用途：

- maintenance adjustment
- technical risk
- maintenance reserve proxy
- recommendation 规则

### 4.8 `next_shop_visit_years`

含义：

- 距离下一次主要 shop visit 还有多少年

来源：

- 用户输入
- 或 batch CSV

用途：

- valuation 中的 maintenance adjustment
- technical risk
- maintenance reserve proxy
- recommendation 规则

### 4.9 `market_demand_score`

含义：

- 内部主观市场需求评分，范围 1 到 5

来源：

- 用户输入
- 或 batch CSV

解释：

- `5` 表示需求强
- `1` 表示需求弱

用途：

- valuation 中的 demand adjustment
- recommendation 逻辑

注意：

- 这是人工输入的内部评分
- 它和联网生成的 live market summary 不是同一个东西

### 4.10 `monthly_lease_rate_usd`

含义：

- 当前或假设月租金，单位 USD

来源：

- 用户输入
- 或 batch CSV

用途：

- 计算 LRF Value
- 计算 lease scenario / NPV

### 4.11 `lrf_pct`

含义：

- Lease Rate Factor，小数形式输入

例如：

- `0.0075` 表示月租率 0.75%

来源：

- 界面默认值由程序给出
- 用户可以手动覆盖
- batch 模式下也可直接从 CSV 读取

默认值逻辑来源：

- `src/valuation.py`

### 4.12 `current_lease_status`

含义：

- 当前是否在租

允许值：

- `On Lease`
- `Off Lease`

来源：

- 用户输入
- 或 batch CSV

用途：

- lease adjustment
- LRF 调整值
- recommendation 规则

### 4.13 `operator_credit_score`

含义：

- 承租人 / operator 的简化信用评分

来源：

- 用户输入
- 或 batch CSV

范围：

- `1` 到 `5`

用途：

- credit adjustment
- LRF 调整

### 4.14 `remaining_lease_years`

含义：

- lease scenario 中假设的剩余租期

来源：

- 用户输入
- 或 batch CSV

用途：

- lease NPV 计算

### 4.15 `discount_rate_pct`

含义：

- lease NPV 使用的年化折现率

来源：

- 用户输入
- 或 batch CSV

用途：

- lease NPV 计算

### 4.16 `residual_value_pct_of_reference`

含义：

- 残值假设，占 reference value 的百分比

来源：

- 用户输入
- 或 batch CSV

用途：

- lease NPV 中的残值部分

## 5. 各个 CSV 文件分别是什么

### 5.1 `data/aircraft_base_values.csv`

作用：

- 存飞机基础价值，按机型和 age band 区分

主要字段：

- `aircraft_type`
- `age_band`
- `base_value_usd_m`

使用位置：

- `src/valuation.py`

这个文件是 depreciation valuation 的起点。

### 5.2 `data/engine_adjustments.csv`

作用：

- 按 aircraft family 给出发动机层面的修正

主要字段：

- `aircraft_family`
- `engine_pattern`
- `value_adj_pct`
- `risk_adj_score`
- `maintenance_reserve_multiplier`
- `notes`

使用位置：

- `src/market.py`
- `src/analysis.py`
- `src/valuation.py`
- `src/risk.py`
- `src/finance.py`

工作方式：

- 先把 `aircraft_type` 映射成 family
- 再拿用户输入的 `engine_type` 去匹配 `engine_pattern`
- 如果匹配成功，该行会提供：
  - 价值调整
  - 风险加分
  - reserve multiplier

### 5.3 `data/market_trends.csv`

作用：

- 存各 family 的静态市场趋势假设

主要字段：

- `aircraft_family`
- `market_segment`
- `demand_outlook`
- `lease_rate_trend_pct`
- `value_trend_pct`
- `commentary`

使用位置：

- valuation 调整
- dashboard 展示
- 联网实时市场摘要的静态上下文补充

这是静态假设层。

### 5.4 `data/sample_batch_input.csv`

作用：

- 作为 batch 上传格式示例

使用位置：

- 批量分析模板下载

## 6. 哪些数据来自互联网，在哪里使用

程序中的联网逻辑主要在 `src/web_review.py`。

互联网数据目前主要用于两个地方：

### 6.1 Live Market Summary

在 Market Trend Dashboard 里：

- 程序根据机型生成搜索 query
- 通过 DuckDuckGo HTML 获取公网搜索结果
- 提取 title、URL 和 snippet
- 把这些 snippet 发给 DeepSeek
- 让 DeepSeek 输出一份实时市场摘要

数据来源：

- 公网搜索结果 snippet
- 不是本地 CSV

### 6.2 Post-Analysis Reasonability Review

在单机分析跑完之后：

- 程序再次进行公网搜索
- 同时生成一份 live market summary
- 然后让 DeepSeek 判断当前模型给出的结论是否方向上合理

所以这个最终合理性审查使用的是：

- 程序内部计算结果
- 公网证据
- 基于公网证据生成的实时市场摘要

## 7. Aircraft Family 是怎么识别的

family mapping 定义在 `src/utils.py`。

例子：

- `A320-200`、`A321neo` -> `narrowbody_a320_family`
- `B737-800`、`B737 MAX 8` -> `narrowbody_b737_family`
- `A330-300` -> `widebody_a330_family`
- `A350-900` -> `widebody_a350_family`
- `B777-300ER` -> `widebody_b777_family`
- `B787-9` -> `widebody_b787_family`
- `E195-E2` -> `regional_ejet_family`

这个 family mapping 会影响：

- default LRF
- usage threshold
- trend assumption
- engine assumption
- reserve proxy 逻辑

## 8. 核心计算逻辑

### 8.1 Depreciation Value

实现位置：

- `src/valuation.py`

流程：

1. 用 `age_years` 映射 age band
2. 从 `aircraft_base_values.csv` 查 base value
3. 根据 FH / FC 算 usage adjustment
4. 应用 status adjustment
5. 应用 demand adjustment
6. 应用 lease adjustment
7. 应用 credit adjustment
8. 应用 maintenance adjustment
9. 应用 family calibration adjustment
10. 应用 engine adjustment
11. 应用 market trend adjustment
12. 用 base value 乘以总调整得到最终 depreciation value

重要说明：

- 这是启发式筛选模型
- 不是正式 appraiser 模型

### 8.2 Usage Adjustment

实现位置：

- `src/valuation.py`

逻辑：

- 不同 aircraft family 用不同阈值
- 窄体和支线机更偏向 cycle-sensitive
- 新一代宽体在 cycles 上更宽松

这是 V2 对 V1 的重要升级之一。

### 8.3 Family Calibration

实现位置：

- `src/valuation.py`

作用：

- 对不同 family 施加一个大类层面的校准偏置

例如：

- A350 / B787 之类较新平台给予更强的正向校准
- very large aircraft 给负向校准

### 8.4 Engine Adjustment

来源：

- `data/engine_adjustments.csv`

应用位置：

- depreciation valuation
- LRF valuation
- technical risk
- reserve proxy

### 8.5 Market Trend Adjustment

来源：

- `data/market_trends.csv`

应用位置：

- depreciation valuation 中使用 `value_trend_pct`
- LRF valuation 中使用 `lease_rate_trend_pct`

### 8.6 LRF Value

实现位置：

- `src/valuation.py`

原始公式：

- `raw_lrf_value_m = monthly_lease_rate_usd / lrf_pct / 1,000,000`

之后再叠加：

- maintenance adjustment
- status adjustment
- lease adjustment
- credit adjustment
- engine adjustment
- market trend lease adjustment

### 8.7 Reference Value

实现位置：

- `src/valuation.py`

逻辑：

- 如果有 LRF value，则 reference value = 50% depreciation + 50% LRF
- 如果没有 LRF value，则 reference value = depreciation value

### 8.8 Lease Scenario / NPV

实现位置：

- `src/finance.py`

输入：

- 月租金
- 剩余租期
- 折现率
- 残值

逻辑：

1. 折现每个月租金现金流
2. 折现租期末残值
3. 二者相加得到总 lease NPV

这是一个简化的 time-value screening 模块。

### 8.9 Maintenance Reserve Proxy

实现位置：

- `src/finance.py`

输入：

- aircraft family
- flight hours
- flight cycles
- LLP remaining
- next shop visit
- engine reserve multiplier

逻辑：

1. 先给一个 family-level 的 base reserve
2. 用 utilization 放大或缩小
3. 用 LLP condition 放大或缩小
4. 用 shop visit timing 放大或缩小
5. 用 engine multiplier 再做一次修正

输出：

- monthly reserve proxy
- annual reserve proxy

### 8.10 Technical Risk

实现位置：

- `src/risk.py`

风险驱动项：

- age
- flight hours
- flight cycles
- LLP remaining
- next shop visit
- status
- engine risk uplift

最终标签：

- `0-4` -> Low
- `5-9` -> Medium
- `10+` -> High

### 8.11 Recommendation

实现位置：

- `src/recommendation.py`

主要输入：

- reference value
- technical risk
- market demand
- asset status
- lease status
- LLP remaining
- next shop visit
- lease NPV
- maintenance reserve burden

逻辑：

- 当风险或短期技术压力过高时 -> `PASS`
- 当商业与技术特征都较强时 -> `BUY`
- 其他情况 -> `WATCH`

这个规则引擎是有意设计成可解释的。

### 8.12 Reasoning Bullets

实现位置：

- `src/explain.py`

程序会把内部结果转成可读的解释语句，覆盖：

- age / value positioning
- utilization
- maintenance condition
- status 和 lease context
- demand
- LRF reference
- engine assumption
- market trend
- lease NPV
- reserve proxy
- final risk 和 recommendation

## 9. 单机分析的完整运行流程

这是真正的程序运行顺序：

1. 用户打开 app
2. Streamlit 加载缓存的 CSV 文件
3. 用户输入飞机和市场参数
4. 用户点击 `Run V2 Analysis`
5. `app.py` 调用 `src.analysis.build_analysis_payload`
6. `src.market.py` 匹配 engine assumption 和 market trend assumption
7. `src.valuation.py` 计算 depreciation value
8. 如果有 lease rate，则 `src.valuation.py` 计算 LRF value
9. `src.valuation.py` 计算 reference value
10. `src.risk.py` 计算 technical risk
11. `src.finance.py` 计算 lease NPV
12. `src.finance.py` 计算 maintenance reserve proxy
13. `src.recommendation.py` 输出 BUY / WATCH / PASS
14. `src.explain.py` 生成 reasoning bullets
15. `app.py` 把结果展示出来
16. 如果用户点击 `Run Web-Backed LLM Review`，程序会：
   - 收集公网搜索 snippet
   - 通过 DeepSeek 先生成 live market summary
   - 再让 DeepSeek 判断当前模型结论是否方向合理
   - 展示总结和证据来源

## 10. Batch Analysis 的完整流程

1. 用户进入 `Batch CSV Analysis`
2. 上传 CSV
3. 程序验证字段是否完整
4. 程序逐行循环处理
5. 每一行都进入同一套共享分析主链
6. 程序生成结果表，包含：
   - reference value
   - lease NPV
   - reserve proxy
   - risk
   - recommendation
   - market outlook
   - engine assumption
   - notes
7. 用户可以下载结果 CSV

## 11. 哪些数据来自 CSV，哪些来自互联网，哪些是程序算出来的

### 来自 CSV 的

- aircraft base values
- engine overlays
- static market trend assumptions
- sample batch data

### 来自互联网的

- live market search snippets
- 基于公网搜索结果由 DeepSeek 生成的实时市场摘要
- 基于公网证据和模型输出由 DeepSeek 生成的合理性审查

### 由程序内部计算出来的

- age band
- aircraft family
- 所有 valuation adjustment
- depreciation value
- LRF value
- reference value
- technical risk score
- lease NPV
- maintenance reserve proxy
- recommendation
- reasoning bullets

## 12. 如何理解这个程序的定位

这个程序最适合被理解为：

- 一个 first-pass investment screening aid
- 一个 portfolio / interview artifact
- 一个把 technical 条件翻译成 financial screening 语言的示例

它不应该被理解为：

- 最终 appraisal
- 正式 lease pricing engine
- 完整 maintenance model
- 正式交易审批工具

## 13. 实务上怎么快速回答“这个数字是怎么来的”

如果别人问某个显示出来的数字是从哪里来的，可以这样回答：

- base asset values：来自 `data/aircraft_base_values.csv`
- engine-specific effects：来自 `data/engine_adjustments.csv`
- static family market tone：来自 `data/market_trends.csv`
- live market tone：来自公网搜索 + `src/web_review.py` 中的 DeepSeek 总结
- valuation 计算：在 `src/valuation.py`
- technical risk：在 `src/risk.py`
- lease NPV 和 reserve proxy：在 `src/finance.py`
- final recommendation：在 `src/recommendation.py`
- reasoning text：在 `src/explain.py`
- 全部 orchestration：在 `src/analysis.py`

这就是这个程序完整的数据来源和逻辑路径。

## 14. LLM / AI 深度交易评审

当前项目里已经有 LLM validation，主要在 `src/web_review.py`：

- `run_web_reasonability_review`：用于检查规则模型给出的估值、风险和 BUY / WATCH / PASS 结论是否方向上合理。
- `run_live_market_summary`：用于基于公网搜索 snippet 和配置好的 LLM 生成实时市场摘要。

在此基础上，项目新增了一个更深一层的 AI 交易评审步骤：

- `run_ai_transaction_review`

这个步骤不是简单重复规则判断，而是把以下信息一起交给 LLM：

- 用户输入的飞机参数
- depreciation value
- raw LRF value 和 adjusted LRF value
- reference value
- lease NPV
- maintenance reserve proxy
- technical risk score
- deterministic rule engine 的 BUY / WATCH / PASS 推荐
- reasoning bullets
- 静态 market trend assumption
- 可选的公网搜索 evidence 和 live market summary

AI 输出的定位更接近 investment committee review，会要求模型回答：

- 是否支持或挑战规则模型的推荐
- 估值区间是否方向合理
- LRF 和 depreciation 两种方法之间是否存在需要解释的差异
- 技术状态、LLP、shop visit、engine、reserve burden 是否支持交易
- 继续交易前需要问哪些 diligence questions
- 需要什么 deal conditions，例如价格折让、records review、inspection、maintenance compensation 等
- 当前数据有哪些不足，哪些内容不能由模型凭空判断

重要说明：

- AI review 是二次分析和思考工具，不是正式 appraisal。
- AI review 不替代 technical due diligence。
- AI review 不应该被理解为自动交易决策。
- 如果没有配置 LLM API key，这个模块会提示无法运行。
- 如果勾选公网 evidence，搜索结果只应视为弱证据，不应等同于专业市场数据库。

