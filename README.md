# Aircraft Asset Screening Tool V2

Screening tool for indicative valuation, technical risk, lease scenario analysis, batch screening, and market trend review.

## What This Project Does

This project is a Python and Streamlit portfolio tool for used aircraft opportunity screening. It combines simplified valuation, maintenance-driven risk thinking, lease scenario modeling, and explainable recommendation logic in a format that is practical for lessor-style first-pass review.

V2 extends the original V1 tool with:

- batch analysis from CSV
- engine-specific valuation and risk adjustments
- aircraft family calibration
- more tailored narrowbody and widebody utilization thresholds
- lease scenario and NPV module
- maintenance reserve proxy
- market trend dashboard
- live internet-updated market summary
- optional web-backed LLM reasonability review
- optional AI deep transaction review for second-pass investment judgment

## Core Outputs

For a single aircraft, the app now produces:

- depreciation value
- LRF value
- blended reference value
- lease scenario NPV
- technical risk score and label
- monthly maintenance reserve proxy
- BUY / WATCH / PASS recommendation
- reasoning bullets
- optional AI investment-committee style review

For batch analysis, it exports a screening table across multiple aircraft rows.

## V2 Methodology

### 1. Depreciation Model

The depreciation model still starts from `data/aircraft_base_values.csv`, then applies:

- usage adjustment
- status adjustment
- market demand adjustment
- lease status adjustment
- operator credit adjustment
- maintenance adjustment
- family calibration adjustment
- engine-specific adjustment
- market trend adjustment

### 2. LRF Model

The LRF model uses entered monthly rent and LRF assumptions, then applies:

- maintenance adjustment
- status adjustment
- lease status adjustment
- credit adjustment
- engine adjustment
- market trend lease adjustment

### 3. Lease Scenario / NPV

V2 adds a simple lease scenario module:

- projected monthly lease cash flow
- remaining lease term
- discount rate
- residual value as a percentage of reference value

This is still a simplified screening NPV, not a full DCF.

### 4. Maintenance Reserve Proxy

The reserve proxy estimates a directional monthly reserve burden based on:

- aircraft family
- utilization
- LLP remaining
- next shop visit timing
- engine reserve multiplier

### 5. Technical Risk

The risk model now also supports:

- family-aware flight hour thresholds
- family-aware flight cycle thresholds
- engine risk uplift where applicable

### 6. Market Trend Dashboard

Market trend assumptions live in `data/market_trends.csv` and provide:

- demand outlook by family
- lease rate trend bias
- value trend bias
- commentary for explainability

V2 now combines those static family assumptions with an optional live market summary:

- public web search evidence is collected from DuckDuckGo HTML results
- DeepSeek summarizes recent demand, lease rate, value, and maintenance themes
- the same live summary is then fed into the reasonability review chain

## Project Structure

```text
aircraft_asset_tool/
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|-- .env.example
|-- data/
|   |-- aircraft_base_values.csv
|   |-- engine_adjustments.csv
|   |-- market_trends.csv
|   `-- sample_batch_input.csv
`-- src/
    |-- __init__.py
    |-- analysis.py
    |-- batch.py
    |-- explain.py
    |-- finance.py
    |-- market.py
    |-- recommendation.py
    |-- risk.py
    |-- utils.py
    |-- valuation.py
    `-- web_review.py
```

## How to Run Locally

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill it if you want the optional LLM review:

```bash
DEEPSEEK_API_KEY=your_key
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

4. Start the app:

```bash
streamlit run app.py
```

5. In the app:

- `Single Aircraft Analysis` runs the full V2 screening chain
- `Batch CSV Analysis` screens uploaded CSV rows
- `Market Trend Dashboard` shows static assumption tables and can refresh a live web-backed market summary

## Batch CSV Columns

The batch uploader expects these columns:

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
- `remaining_lease_years`
- `discount_rate_pct`
- `residual_value_pct_of_reference`

Use `data/sample_batch_input.csv` as the template.

## Assumption Files

- `data/aircraft_base_values.csv`: base aircraft values by age band
- `data/engine_adjustments.csv`: engine-specific value, risk, and reserve overlays
- `data/market_trends.csv`: family-level trend outlook assumptions

These are project assumptions, not appraisal-certified market values.

## Live Market Summary and DeepSeek Integration

The live market summary and final reasonability review both use the same review infrastructure in `src/web_review.py`.

Flow:

1. Search public web snippets related to the selected aircraft type
2. Send those snippets to DeepSeek
3. Generate a concise market summary
4. Reuse that market summary inside the final screening reasonability review

This means the dashboard and the post-analysis LLM review are now connected rather than being separate features.

## AI Deep Transaction Review

The app includes an optional AI second-pass review after the deterministic screening model has run.

This is different from the rule-based recommendation:

- the rule engine produces a transparent BUY / WATCH / PASS result from fixed thresholds
- the AI review challenges that result using the full internal output package
- the AI review can optionally include public web snippets and the live market summary
- the output is framed like an investment committee review, not a hard-coded calculation

The AI prompt asks the model to review:

- valuation reasonableness across depreciation value, raw LRF value, adjusted LRF value, and reference value
- technical and maintenance exposure, including LLP, shop visit timing, reserve burden, utilization, and engine assumptions
- whether to keep or challenge the rule-based BUY / WATCH / PASS recommendation
- diligence questions and deal conditions before proceeding
- evidence limits and missing data

This review is intentionally advisory. It should support analyst judgment but should not be treated as appraisal evidence or an automated trading decision.

## Detailed Documentation

For a full explanation of every parameter, data source, CSV, and calculation step, see [`Detailed instruction.md`](Detailed%20instruction.md).

## Important Disclaimer

This project is a screening-level educational and portfolio tool. It does not replace professional aircraft appraisal, lease pricing, technical due diligence, maintenance forecasting, or discounted cash flow modeling used in live transactions.

The LLM review is only a plausibility check based on public web search evidence and should not be treated as authoritative market research.

---

# 飞机资产筛选工具 V2

用于二手飞机机会初筛的工具，覆盖指示性估值、技术风险、租约情景分析、批量筛选、市场趋势查看，以及可选的 AI 深度交易评审。

## 项目用途

这是一个基于 Python 和 Streamlit 的作品集项目，用来展示飞机资产管理和二手飞机交易初筛思路。它把简化估值、维修风险、租约现金流、市场假设和可解释推荐逻辑结合在一起，适合作为 lessor / technical asset management / lease transition 相关岗位的项目展示。

这个项目的定位是 screening-level decision support tool，不是正式 appraisal、不是完整 lease pricing engine，也不是技术尽调替代品。

## V2 核心功能

- 单机手工分析
- CSV 批量分析
- depreciation value 估值
- LRF value 估值
- blended reference value
- lease scenario / NPV
- maintenance reserve proxy
- technical risk score 和 risk label
- BUY / WATCH / PASS 推荐
- reasoning bullets
- 发动机特定估值、风险和 reserve 修正
- aircraft family calibration
- 市场趋势 dashboard
- DeepSeek / OpenAI-compatible / Ollama 可选 LLM 接入
- AI Deep Transaction Review，用于二次交易判断

## 核心方法

### Depreciation Model

模型从 `data/aircraft_base_values.csv` 读取机型和 age band 对应的基础价值，然后叠加以下调整：

- 使用强度调整
- 运行状态调整
- 市场需求调整
- 租约状态调整
- 承租人信用调整
- LLP 和 shop visit 维修调整
- family calibration
- engine-specific adjustment
- market trend adjustment

### LRF Model

LRF 模型使用月租金和 lease rate factor 估算价值：

```text
LRF Value = Monthly Lease Rate / LRF
```

随后再应用维修、状态、租约、信用、发动机和市场趋势调整。

### Lease NPV

租约 NPV 模块折现剩余租金现金流和残值。它是简化版 time-value screening，不是完整 DCF。

### Technical Risk

技术风险模型考虑：

- 机龄
- flight hours
- flight cycles
- LLP remaining
- next shop visit timing
- aircraft status
- engine risk uplift

### Recommendation

规则引擎输出 BUY / WATCH / PASS。它是透明、可解释的基线判断。V2 中 maintenance reserve 阈值已经按 aircraft family 区分，避免宽体机被窄体机阈值误伤。

## AI 深度交易评审

项目已经接入 LLM。`.env` 中配置 DeepSeek 后，程序会优先使用 DeepSeek。

AI 功能不是默认自动运行，而是在界面里点击按钮触发：

- `Run Web-Backed LLM Review`：检查规则模型结论是否方向合理
- `Run AI Deep Transaction Review`：让 LLM 像投资委员会一样挑战估值和交易结论
- `Refresh Live Market Summary`：基于公网搜索 evidence 生成市场摘要

AI Deep Transaction Review 会把以下内容交给模型：

- 输入参数
- depreciation value
- raw LRF value 和 adjusted LRF value
- reference value
- lease NPV
- reserve proxy
- technical risk
- 规则推荐
- reasoning bullets
- 静态市场趋势
- 可选公网 evidence

AI 输出会覆盖：

- 是否支持或挑战 BUY / WATCH / PASS
- 估值是否合理
- 技术和维修风险是否可接受
- 交易前需要问的问题
- 需要什么 deal conditions
- 当前数据不足和证据限制

## 本地运行

1. 创建并激活虚拟环境。
2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 如需使用 DeepSeek，将 `.env.example` 复制为 `.env`，然后配置：

```bash
DEEPSEEK_API_KEY=your_key
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

4. 启动应用：

```bash
streamlit run app.py
```

## 数据文件

- `data/aircraft_base_values.csv`：按机型和 age band 存放基础价值假设
- `data/engine_adjustments.csv`：发动机层面的价值、风险和 reserve 修正
- `data/market_trends.csv`：family-level 市场趋势假设
- `data/sample_batch_input.csv`：批量分析模板

这些数据都是项目假设，不是认证评估值或正式市场数据库。

## 重要免责声明

本项目是筛选级、教育级、作品集性质工具。它不能替代专业飞机评估、租约定价、技术尽调、维修预测、市场数据库或正式交易审批。

LLM / AI review 只能作为二次分析和合理性检查，不能被视为正式 appraisal evidence，也不能作为自动交易决策。
