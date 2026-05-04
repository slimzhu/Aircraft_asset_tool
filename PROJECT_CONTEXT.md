# PROJECT_CONTEXT.md
## Aircraft Asset Screening Tool V1

### Project Goal

Build a beginner-friendly but professionally structured GitHub project that demonstrates practical aircraft asset management thinking for secondary market screening.

This is **not** intended to be a full appraiser-grade valuation engine.
It is a **screening-level decision support tool** for used aircraft opportunities.

The tool should help answer:

- What is the approximate value of a used aircraft?
- What is the technical / maintenance risk level?
- Is this opportunity a BUY, WATCH, or PASS?

The project should be designed to help the owner present relevant capabilities for future roles at aircraft lessors, technical asset management teams, and lease management / transition functions.

---

# 1. Core Product Positioning

This project should look like:

> A Python-based aircraft asset screening tool that estimates used aircraft value, applies technical condition adjustments, assesses maintenance-related risk, and supports Buy / Watch / Pass screening decisions.

The project should reflect real lessor-style thinking:

- aircraft value is affected by age, utilization, market demand, lease context, and maintenance exposure
- technical condition should be translated into asset / investment implications
- the tool should be explainable, modular, and easy to expand later

This is a **portfolio project**, so code structure, README clarity, and business logic explanation matter a lot.

---

# 2. V1 Scope

## Include in V1

1. Manual aircraft data input
2. Two valuation methods:
   - Depreciation model
   - LRF model (Lease Rate Factor approach)
3. Maintenance / technical risk scoring
4. Final recommendation:
   - BUY
   - WATCH
   - PASS
5. Streamlit UI
6. Clear explanation text in result section
7. Modular code structure
8. CSV file for aircraft base values
9. README explaining business logic and formulas

## Do NOT include in V1

- automatic scraping from FlightAware / Planespotters
- email alerts
- engine teardown valuation
- full DCF / lease cash flow model
- database
- login system
- multi-user functionality
- API integrations
- deployment
- advanced front-end
- machine learning

V1 must stay simple, stable, and easy to explain.

---

# 3. Functional Requirements

## 3.1 User Inputs

The Streamlit app should allow the user to input:

- aircraft_type (string, selectbox)
- age_years (float or int)
- flight_hours (int)
- flight_cycles (int)
- status (Active / Stored)
- engine_type (string, text or optional selectbox)
- llp_remaining_pct (0 to 100)
- next_shop_visit_years (float)
- market_demand_score (1 to 5)
- monthly_lease_rate_usd (optional numeric input; used for LRF valuation)
- lrf_pct (optional numeric input; default by aircraft family if not entered)
- current_lease_status (On Lease / Off Lease)
- operator_credit_score (1 to 5, optional simple proxy)

For V1, engine_type can be displayed but does not need deep engine-family-specific modeling yet.

---

## 3.2 Outputs

The app should output:

- Depreciation-based value estimate
- LRF-based value estimate
- Blended / reference value
- Technical risk level
- Technical risk score
- Final recommendation
- Key reasoning bullets

Example output block:

- Depreciation Value: USD 24.8M
- LRF Value: USD 28.5M
- Reference Value: USD 26.7M
- Technical Risk: Medium
- Recommendation: WATCH

Reasoning example:

- Mid-life narrowbody with acceptable but not light utilization
- LLP remaining is moderate
- Next shop visit within 2 years increases near-term maintenance exposure
- Stored aircraft status would reduce value materially
- Market demand is supportive but not enough to offset all technical exposures

---

# 4. Business Logic

## 4.1 Important Positioning Statement

This project should explicitly state:

> This is not a full appraisal model.
> It is a screening-level valuation model designed to approximate used aircraft value using observable market logic, simplified depreciation assumptions, and technical condition adjustments.

This wording should appear in README and optionally in app info text.

---

## 4.2 Valuation Method 1: Depreciation Model

### Purpose
This is a simplified intrinsic / heuristic valuation approach.

### Logic
Start with a base aircraft value from CSV, then apply adjustments.

### Formula Concept

Depreciation Value =
Base Value
x Age Factor
x Usage Factor
x Status Factor
x Demand Factor
x Lease Factor
x Credit Factor
x Maintenance Factor

Not all factors need to be independent multipliers if code becomes messy.
It is acceptable to combine some factors into additive percentage adjustments and then apply once.

### 4.2.1 Base Value

Use a CSV file to store aircraft base values by type and age band.

Example CSV columns:

- aircraft_type
- age_band
- base_value_usd_m

Example sample rows:

- A320-200,0-5,45
- A320-200,6-10,35
- A320-200,11-15,25
- A320-200,16-20,18
- B737-800,0-5,43
- B737-800,6-10,33
- B737-800,11-15,24
- B737-800,16-20,17
- A330-300,0-5,70
- A330-300,6-10,55
- A330-300,11-15,40
- A330-300,16-20,28

These are not appraiser-certified numbers.
They are project assumptions and should be clearly labeled as screening proxies.

### 4.2.2 Age Band Mapping

Suggested age bands:

- 0 to 5
- 6 to 10
- 11 to 15
- 16 to 20
- over 20

The code should map age_years to one of these bands.

---

## 4.3 Usage Adjustment

Usage should consider both FH and FC.

For narrowbodies, FC should generally be weighted more heavily than widebodies.

V1 can use simple thresholds.

### Example thresholds for narrowbodies

For A320 / B737 families:

- FC <= 15000: no penalty
- 15001 to 25000: -3%
- 25001 to 35000: -6%
- >35000: -10%

- FH <= 25000: no penalty
- 25001 to 40000: -2%
- 40001 to 55000: -4%
- >55000: -7%

For widebodies, make thresholds a bit less cycle-sensitive.

This should be implemented cleanly in code and easy to adjust later.

---

## 4.4 Status Adjustment

Status factor should reflect market discount for non-operating aircraft.

Suggested V1 logic:

- Active: 1.00
- Stored: 0.85

Optional future enhancement:
- Parked short-term
- Long-term stored
- Part-out candidate

But do not add those in V1 UI unless simple.

---

## 4.5 Market Demand Adjustment

Use a 1 to 5 score.

Suggested mapping:

- 5 -> +8%
- 4 -> +4%
- 3 -> 0%
- 2 -> -5%
- 1 -> -10%

This is a simplified marketability proxy.

---

## 4.6 Lease Status Adjustment

Suggested mapping:

- On Lease -> +5%
- Off Lease -> -5%

Rationale:
leased aircraft usually carry stronger near-term cash-flow visibility and may trade differently from off-lease assets.

This is still simplified and should be described as screening logic.

---

## 4.7 Operator Credit Adjustment

Use a simple score from 1 to 5.

Suggested mapping:

- 5 -> +3%
- 4 -> +1%
- 3 -> 0%
- 2 -> -2%
- 1 -> -5%

This is only a rough proxy for lessee quality.

---

## 4.8 Maintenance Adjustment

This is very important because it reflects the owner's real asset management value-add.

Suggested V1 factors:

### LLP Remaining
- >= 80% -> 0%
- 60 to 79% -> -3%
- 40 to 59% -> -7%
- 20 to 39% -> -12%
- <20% -> -18%

### Next Shop Visit
- >5 years -> 0%
- 3 to 5 years -> -2%
- 2 to 3 years -> -5%
- 1 to 2 years -> -8%
- <1 year -> -12%

These can be combined into a total maintenance adjustment percentage.

---

# 5. Valuation Method 2: LRF Model

## 5.1 Purpose

The LRF model is a market-based valuation shortcut.

### Formula

LRF Value = Monthly Lease Rate / LRF

Where:

- Monthly Lease Rate is in USD per month
- LRF is expressed as a decimal

Example:
- Monthly lease rate = 220000
- LRF = 0.0075
- Value = 220000 / 0.0075 = 29.33M

The app should convert to USD millions for display when appropriate.

---

## 5.2 LRF Definition

Lease Rate Factor (LRF) is the monthly lease rate as a percentage of aircraft value.

Formula:
LRF = Monthly Lease Rate / Aircraft Value

This is a simplified screening metric, not a substitute for DCF.

---

## 5.3 Default LRF Assumptions

Since real-world LRF varies by market, aircraft type, age, credit, and cycle, V1 should support:

- user manual entry for LRF
- default LRF suggestion by aircraft family

Suggested V1 defaults:

- A320 family: 0.0075
- B737 NG family: 0.0075
- A330 family: 0.0065
- B777 family: 0.0060
- fallback default: 0.0070

These are project assumptions and should be clearly labeled configurable.

The UI can pre-fill the default but allow override.

---

## 5.4 LRF-based Adjustment Logic

The raw LRF value can optionally be adjusted for technical condition.
To keep V1 simple but useful:

Option A:
- Show raw LRF value only

Option B:
- Show adjusted LRF value by applying maintenance and status adjustments

Preferred V1:
- calculate raw LRF value
- calculate adjusted LRF reference value using:
  - maintenance adjustment
  - status adjustment
  - lease status adjustment
  - operator credit adjustment

This creates two sub-values if desired:
- Raw LRF Value
- Adjusted LRF Value

To keep output clean, V1 can just show:
- LRF Value
and internally include the adjustments.

---

## 5.5 Blended Value

The tool should generate a reference value by blending the two methods.

Suggested formula:

Reference Value =
(Depreciation Value x 0.5) + (LRF Value x 0.5)

If no monthly lease rate is provided:
- use Depreciation Value as Reference Value

If lease rate is provided:
- use equal weighting by default

This weighting should be easy to adjust later.

---

# 6. Technical Risk Model

## 6.1 Purpose

Generate a screening-level technical risk score and risk label.

This is not maintenance reserve forecasting.
It is an asset-level risk indicator.

## 6.2 Risk Drivers

Suggested scoring:

### Age
- <= 5 years -> 0
- 6 to 10 -> 1
- 11 to 15 -> 2
- 16 to 20 -> 3
- >20 -> 4

### Flight Hours
- <= 25000 -> 0
- 25001 to 40000 -> 1
- 40001 to 55000 -> 2
- >55000 -> 3

### Flight Cycles
For narrowbodies:
- <= 15000 -> 0
- 15001 to 25000 -> 1
- 25001 to 35000 -> 2
- >35000 -> 3

For widebodies:
- use softer thresholds

### LLP Remaining
- >= 80% -> 0
- 60 to 79% -> 1
- 40 to 59% -> 2
- 20 to 39% -> 3
- <20% -> 4

### Next Shop Visit
- >5 years -> 0
- 3 to 5 -> 1
- 2 to 3 -> 2
- 1 to 2 -> 3
- <1 -> 4

### Status
- Active -> 0
- Stored -> 2

## 6.3 Final Risk Label

Suggested mapping:

- 0 to 4 -> Low
- 5 to 9 -> Medium
- 10+ -> High

The app should also show score details.

Optional output:
- total risk score
- sub-scores by category

---

# 7. Recommendation Engine

## 7.1 Purpose

Output:
- BUY
- WATCH
- PASS

## 7.2 Logic

This should combine:
- reference value
- risk label
- market demand
- lease status

Suggested V1 logic:

### BUY
Use when:
- risk is Low
- demand score >= 4
- status is Active
- reference value is reasonably strong
- and no severe maintenance penalties

### WATCH
Use when:
- risk is Medium
- or demand is moderate
- or one or two issues need deeper diligence

### PASS
Use when:
- risk is High
- or stored + weak demand
- or LLP remaining is very low
- or next shop visit is very near
- or adjusted value is materially weak

This does not need to be overly mathematical in V1.
A clear rules-based engine is fine.

---

# 8. Explainability Requirements

The app must generate explanation bullets automatically.

Examples:

- Aircraft is in the 11-15 year age band, which reduces base value materially versus younger assets.
- Utilization is moderate-to-high, with flight cycles contributing a usage discount.
- LLP remaining is below 40%, increasing maintenance exposure.
- Next shop visit within 2 years adds near-term technical risk.
- Aircraft is currently on lease, which supports marketability.
- Demand score is strong, improving valuation resilience.

These bullets are very important because they make the project read-friendly.

---

# 9. Code Requirements

## 9.1 General

- Use Python
- Use Streamlit for UI
- Keep code simple, modular, and readable
- Add docstrings to important functions
- Use type hints where easy
- Avoid overengineering
- Add basic error handling
- Keep business logic separated from UI code

---

## 9.2 Suggested File Structure

aircraft-asset-screening-tool/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── aircraft_base_values.csv
├── src/
│   ├── __init__.py
│   ├── valuation.py
│   ├── risk.py
│   ├── recommendation.py
│   ├── explain.py
│   └── utils.py

---

## 9.3 File Responsibilities

### app.py
- Streamlit app
- handle user input
- call valuation, risk, recommendation, explanation functions
- display results

### src/valuation.py
Should contain:
- age band mapping
- base value lookup
- usage adjustment functions
- maintenance adjustment functions
- depreciation_value() function
- default_lrf_by_type() function
- lrf_value() function
- blended_reference_value() function

### src/risk.py
Should contain:
- technical risk scoring logic
- risk label logic
- sub-score helpers

### src/recommendation.py
Should contain:
- rules for BUY / WATCH / PASS

### src/explain.py
Should contain:
- build_reasoning_lines() function
- generate readable explanation bullets from input + outputs

### src/utils.py
Should contain:
- helper functions
- aircraft family identification
- safe numeric formatting
- age band helper
- CSV loading utility if needed

---

# 10. Detailed Requirements for valuation.py

This file is especially important.

## Required functions

### get_age_band(age_years: float) -> str
Returns:
- "0-5"
- "6-10"
- "11-15"
- "16-20"
- "20+"

### load_base_values(csv_path: str) -> pandas.DataFrame
Load the CSV file.

### lookup_base_value(aircraft_type: str, age_band: str, df: pandas.DataFrame) -> float
Returns the base value in USD millions.

### identify_aircraft_family(aircraft_type: str) -> str
Examples:
- A320-200 -> narrowbody_a320_family
- B737-800 -> narrowbody_b737_family
- A330-300 -> widebody_a330_family
- fallback -> other

### get_usage_adjustment_pct(aircraft_type: str, flight_hours: int, flight_cycles: int) -> float
Returns combined usage adjustment as a decimal percentage, negative if penalizing.

Example:
- -0.06 means -6%

### get_status_adjustment_pct(status: str) -> float
### get_demand_adjustment_pct(market_demand_score: int) -> float
### get_lease_adjustment_pct(current_lease_status: str) -> float
### get_credit_adjustment_pct(operator_credit_score: int) -> float
### get_llp_adjustment_pct(llp_remaining_pct: float) -> float
### get_shop_visit_adjustment_pct(next_shop_visit_years: float) -> float

### get_maintenance_adjustment_pct(llp_remaining_pct: float, next_shop_visit_years: float) -> float
Combine LLP + shop visit effects.

### calculate_depreciation_value(...)
Inputs should include all user fields needed.
Should return:
- estimated value in USD millions
- a dict of factor details / adjustment details

Recommended return type:
dict with keys such as:
- base_value
- age_band
- usage_adj_pct
- status_adj_pct
- demand_adj_pct
- lease_adj_pct
- credit_adj_pct
- maintenance_adj_pct
- final_value

### default_lrf_by_type(aircraft_type: str) -> float
Returns decimal, for example 0.0075

### calculate_lrf_value(
    monthly_lease_rate_usd: float,
    lrf_pct: float,
    status: str,
    current_lease_status: str,
    operator_credit_score: int,
    llp_remaining_pct: float,
    next_shop_visit_years: float
) -> dict

Return dict with:
- raw_lrf_value_m
- adjusted_lrf_value_m
- lrf_used
- maintenance_adj_pct
- status_adj_pct
- lease_adj_pct
- credit_adj_pct
- final_value_m

Notes:
- raw_lrf_value_m = monthly_lease_rate_usd / lrf_pct / 1_000_000
- adjusted_lrf_value_m = raw value multiplied by adjustment factors

### calculate_reference_value(
    depreciation_value_m: float,
    lrf_value_m: float | None
) -> float

If lrf_value_m is None:
- return depreciation_value_m

Else:
- use 50/50 blend

---

# 11. Detailed Requirements for risk.py

## Required functions

### calculate_technical_risk(...) -> dict

Should return:
- total_score
- risk_label
- score_breakdown

Example return:
{
  "total_score": 7,
  "risk_label": "Medium",
  "score_breakdown": {
    "age": 2,
    "flight_hours": 1,
    "flight_cycles": 2,
    "llp_remaining": 1,
    "next_shop_visit": 1,
    "status": 0
  }
}

Use simple rule-based scoring.

---

# 12. Detailed Requirements for recommendation.py

## Required function

### generate_recommendation(
    reference_value_m: float,
    technical_risk_label: str,
    technical_risk_score: int,
    market_demand_score: int,
    status: str,
    current_lease_status: str,
    llp_remaining_pct: float,
    next_shop_visit_years: float
) -> dict

Should return:
- recommendation
- summary_reason

Recommendation values:
- BUY
- WATCH
- PASS

A simple rules engine is enough.
Prefer explainability over complexity.

---

# 13. Detailed Requirements for explain.py

## Required function

### build_reasoning_lines(
    inputs: dict,
    depreciation_result: dict,
    lrf_result: dict | None,
    risk_result: dict,
    recommendation_result: dict
) -> list[str]

Should return a list of human-readable bullet strings.

Keep the tone professional and concise.

---

# 14. Streamlit UI Requirements

## Layout

Title:
Aircraft Asset Screening Tool V1

Subtitle:
Used aircraft screening tool for indicative valuation, technical risk assessment, and Buy / Watch / Pass decision support.

Sections:
1. Aircraft Inputs
2. Market / Lease Inputs
3. Results
4. Reasoning

Use Streamlit widgets:
- selectbox
- number_input
- slider
- button

When user clicks "Run Analysis":
- calculate all outputs
- display metrics in clean boxes
- show adjustment breakdown in tables or expanders
- show reasoning bullets

Recommended displayed metrics:
- Depreciation Value
- LRF Value
- Reference Value
- Technical Risk
- Recommendation

Optional:
- add an expander for "Valuation Breakdown"
- add an expander for "Risk Breakdown"

Use clear formatting in USD millions.

---

# 15. CSV Requirements

Create:
data/aircraft_base_values.csv

Sample content:

aircraft_type,age_band,base_value_usd_m
A320-200,0-5,45
A320-200,6-10,35
A320-200,11-15,25
A320-200,16-20,18
A320-200,20+,12
B737-800,0-5,43
B737-800,6-10,33
B737-800,11-15,24
B737-800,16-20,17
B737-800,20+,11
A330-300,0-5,70
A330-300,6-10,55
A330-300,11-15,40
A330-300,16-20,28
A330-300,20+,18

It is okay to start with only a few aircraft types.

---

# 16. requirements.txt

Use a minimal set:

streamlit
pandas

No unnecessary packages for V1.

---

# 17. README Requirements

The README should include:

1. Project title
2. What this project does
3. Why it matters for aircraft asset management
4. Key features
5. Valuation methodology
6. Risk methodology
7. Project structure
8. How to run locally
9. Important disclaimer
10. Future roadmap

Important disclaimer example:

> This project is a screening-level educational and portfolio tool. It does not replace professional aircraft appraisal, lease pricing, technical due diligence, or discounted cash flow analysis.

README tone should be professional and portfolio-friendly.

---

# 18. Coding Style

- clear variable names
- no unnecessary abstraction
- keep functions small
- add comments where business logic matters
- prioritize readability because the owner is a beginner coder
- avoid fancy frameworks
- avoid deeply nested code if possible

---

# 19. Acceptance Criteria

The project is complete for V1 if:

1. It runs locally with Streamlit
2. User can input aircraft data manually
3. Depreciation value is calculated correctly
4. LRF value is calculated correctly
5. Reference value is generated
6. Technical risk score and label are generated
7. Recommendation is generated
8. Reasoning bullets are displayed
9. README is complete
10. Code is modular and understandable

---

# 20. Example Test Case

Use at least one sample test case in code or README.

Example:

- aircraft_type: A320-200
- age_years: 10
- flight_hours: 38000
- flight_cycles: 24000
- status: Active
- engine_type: CFM56-5B
- llp_remaining_pct: 60
- next_shop_visit_years: 2
- market_demand_score: 4
- monthly_lease_rate_usd: 220000
- current_lease_status: On Lease
- operator_credit_score: 4

Expected general direction:
- depreciation value somewhere in the mid-20s to low-30s USD millions
- lrf value around high-20s to low-30s USD millions
- risk around Medium
- recommendation likely WATCH or BUY depending on final logic

Do not hard-code exact expected output if logic may evolve.

---

# 21. Future Roadmap (README and code comments can mention)

## V2 ideas
- batch analysis from CSV
- engine-specific valuation adjustment
- aircraft family calibration
- better narrowbody vs widebody usage thresholds
- lease scenario / NPV module
- maintenance reserve proxy
- market trend dashboard

## V3 ideas
- market listings ingestion
- opportunity alerts
- investment memo generator
- DCF and residual value modeling
- portfolio view

---

# 22. Important Instruction to Codex

Please generate the entire project framework and codebase according to this document.

Requirements for generated output:
- create all files
- write complete runnable code, not placeholders
- keep code simple and readable
- include docstrings
- use the exact project structure described above
- make sure Streamlit app runs end-to-end
- ensure no import path issues
- keep assumptions configurable
- produce a clean README
- provide helpful comments in business logic sections
- do not overcomplicate the architecture

---

# 23. Optional Nice-to-Have Improvements if Easy

Only include these if they do not complicate the project much:

- color-coded recommendation display
- color-coded risk label
- expander sections for methodology
- automatic default LRF selection based on aircraft type
- fallback warning if aircraft type is not in base value CSV
- simple formatting helper like "USD 26.7M"

---

# 24. Final Product Intent

This project should feel like a credible first-version portfolio artifact for someone targeting:

- aircraft lessors
- technical asset management roles
- lease transition / delivery / redelivery roles
- technical commercial aviation finance interfaces

The project should demonstrate:
- structured thinking
- business logic awareness
- aircraft technical-to-financial translation
- practical coding initiative

---

# 中文项目背景说明

## 项目目标

本项目的目标是构建一个初学者友好、但结构上尽量专业的飞机资产筛选工具，用来展示二手飞机机会评估中的资产管理思路。

它不是正式的飞机评估系统，也不是完整的 lease pricing engine。它的定位是：

> 用于二手飞机机会 first-pass screening 的决策辅助工具。

这个工具应该帮助回答：

- 一架二手飞机的大致价值区间是多少？
- 技术和维修风险大概处于什么水平？
- 这个机会应该初步判断为 BUY、WATCH 还是 PASS？

项目也服务于作品集展示，适合面向 aircraft lessor、technical asset management、lease management、delivery / redelivery、technical-commercial interface 等岗位。

## 核心产品定位

项目应该体现 lessor-style thinking：

- 飞机价值受机龄、使用强度、市场需求、租约状态和维修暴露影响。
- 技术状态需要被翻译成资产价值、现金流和交易风险语言。
- 估值逻辑需要可解释，而不是黑箱。
- 代码结构要清晰，方便后续扩展。

一句话概括：

> A Python-based aircraft asset screening tool that estimates used aircraft value, applies technical condition adjustments, assesses maintenance-related risk, and supports Buy / Watch / Pass screening decisions.

## V1 范围

V1 需要包含：

- 手工输入飞机数据
- depreciation model
- LRF model
- maintenance / technical risk scoring
- BUY / WATCH / PASS recommendation
- Streamlit UI
- 结果解释文字
- 模块化代码结构
- 基础价值 CSV
- 清楚说明业务逻辑和公式的 README

V1 不包含：

- FlightAware / Planespotters 自动抓取
- 邮件提醒
- 发动机拆解估值
- 完整 DCF
- 数据库
- 登录系统
- 多用户功能
- 复杂 API 集成
- 部署系统
- 高级前端
- 机器学习

## 用户输入

工具需要支持以下输入：

- `aircraft_type`
- `age_years`
- `flight_hours`
- `flight_cycles`
- `status`
- `engine_type`
- `llp_remaining_pct`
- `next_shop_visit_years`
- `market_demand_score`
- `monthly_lease_rate_usd`
- `lrf_pct`
- `current_lease_status`
- `operator_credit_score`

V2 后续扩展还加入：

- `remaining_lease_years`
- `discount_rate_pct`
- `residual_value_pct_of_reference`

## 输出结果

工具需要输出：

- depreciation-based value estimate
- LRF-based value estimate
- blended / reference value
- technical risk score
- technical risk label
- BUY / WATCH / PASS recommendation
- reasoning bullets

V2 还会输出：

- lease scenario NPV
- maintenance reserve proxy
- engine assumption
- market trend assumption
- optional web-backed LLM review
- optional AI deep transaction review

## 估值逻辑

### Depreciation Model

从 CSV 中读取机型和 age band 对应的基础价值，然后根据以下因素调整：

- age band
- flight hours / flight cycles
- active / stored status
- market demand score
- on lease / off lease
- operator credit score
- LLP remaining
- next shop visit timing

V2 中进一步加入：

- aircraft family calibration
- engine-specific adjustment
- market trend adjustment

这个模型是启发式筛选模型，不是正式 appraisal model。

### LRF Model

LRF 模型公式：

```text
LRF Value = Monthly Lease Rate / LRF
```

LRF 是月租金与飞机价值的比例。它是市场估值 shortcut，不是完整现金流模型。

### Reference Value

如果有 LRF value，则：

```text
Reference Value = 50% Depreciation Value + 50% LRF Value
```

如果没有租金输入，则 reference value 使用 depreciation value。

## 技术风险模型

技术风险模型关注：

- 机龄
- flight hours
- flight cycles
- LLP remaining
- next shop visit timing
- active / stored status

风险标签：

- 0-4：Low
- 5-9：Medium
- 10+：High

## 推荐规则

推荐结果为：

- BUY
- WATCH
- PASS

基本逻辑：

- Low risk、需求强、Active、On Lease、维修状态健康时更可能 BUY。
- Medium risk 或存在需要进一步尽调的问题时为 WATCH。
- High risk、Stored 且需求弱、LLP 很低、shop visit 很近或维修暴露过重时为 PASS。

V2 中 reserve 阈值已经改成 family-aware，避免窄体机和宽体机使用同一阈值。

## AI / LLM 扩展

项目现在支持可选 AI 接入。AI 不替代规则模型，而是作为二次判断层：

- 规则模型提供透明、可解释、可复现的 BUY / WATCH / PASS。
- LLM review 负责挑战规则模型结论是否方向合理。
- AI Deep Transaction Review 负责从交易视角评估估值、技术风险、维修风险、尽调问题和 deal conditions。

如果 `.env` 中配置了 DeepSeek，程序会优先使用 DeepSeek。

## 代码要求

代码应该：

- 使用 Python
- 使用 Streamlit
- 保持模块化
- 业务逻辑和 UI 分离
- 函数命名清楚
- 重要函数带 docstring
- 不过度抽象
- 假设参数尽量可配置
- README 和详细说明文档能解释每个数字从哪里来

## 最终项目意图

这个项目应该像一个可信的 first-version portfolio artifact，展示：

- 结构化思考能力
- 资产管理业务理解
- 把技术状态翻译成财务和交易判断的能力
- 基础 Python 工程能力
- 对模型边界和免责声明的清醒认识
