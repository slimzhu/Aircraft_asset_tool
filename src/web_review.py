"""Internet-backed LLM review helpers for screening-result reasonability."""

from __future__ import annotations

import html
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def run_web_reasonability_review(
    inputs: dict[str, Any],
    depreciation_result: dict[str, Any],
    lrf_result: dict[str, Any] | None,
    risk_result: dict[str, Any],
    recommendation_result: dict[str, Any],
    reasoning_lines: list[str],
    market_trend: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Search the web and ask an LLM to assess whether the screening view is reasonable."""
    queries = build_search_queries(inputs)
    evidence = collect_web_evidence(queries)
    if not evidence:
        return {
            "success": False,
            "error": "No web search evidence could be retrieved.",
            "queries": queries,
            "evidence": [],
        }

    market_summary = run_live_market_summary(
        aircraft_type=inputs["aircraft_type"],
        market_trend=market_trend,
    )
    prompt = build_review_prompt(
        inputs=inputs,
        depreciation_result=depreciation_result,
        lrf_result=lrf_result,
        risk_result=risk_result,
        recommendation_result=recommendation_result,
        reasoning_lines=reasoning_lines,
        evidence=evidence,
        market_summary_payload=market_summary,
    )
    llm_result = call_llm(
        prompt,
        system_prompt=(
            "You are a disciplined aviation asset screening reviewer. "
            "Ground your assessment in the supplied evidence, and use any provided "
            "live market summary as context rather than as proof."
        ),
    )
    llm_result["queries"] = queries
    llm_result["evidence"] = evidence
    llm_result["market_summary"] = market_summary
    return llm_result


def run_ai_transaction_review(
    inputs: dict[str, Any],
    depreciation_result: dict[str, Any],
    lrf_result: dict[str, Any] | None,
    risk_result: dict[str, Any],
    recommendation_result: dict[str, Any],
    reasoning_lines: list[str],
    market_trend: dict[str, Any] | None = None,
    lease_npv_result: dict[str, Any] | None = None,
    reserve_result: dict[str, Any] | None = None,
    include_web_evidence: bool = True,
) -> dict[str, Any]:
    """
    Ask an LLM for a deeper transaction-oriented second opinion.

    This does not replace the deterministic rules. It gives an analyst-style review
    that challenges assumptions, highlights missing diligence, and states whether
    the BUY / WATCH / PASS view should be kept or challenged.
    """
    queries = build_search_queries(inputs) if include_web_evidence else []
    evidence = collect_web_evidence(queries) if include_web_evidence else []
    market_summary = None
    if include_web_evidence and evidence:
        market_summary = run_live_market_summary(
            aircraft_type=inputs["aircraft_type"],
            market_trend=market_trend,
        )

    prompt = build_transaction_review_prompt(
        inputs=inputs,
        depreciation_result=depreciation_result,
        lrf_result=lrf_result,
        risk_result=risk_result,
        recommendation_result=recommendation_result,
        reasoning_lines=reasoning_lines,
        market_trend=market_trend,
        lease_npv_result=lease_npv_result,
        reserve_result=reserve_result,
        evidence=evidence,
        market_summary_payload=market_summary,
    )
    result = call_llm(
        prompt,
        system_prompt=(
            "You are an aviation investment committee reviewer. Think like an aircraft "
            "lessor, technical asset manager, and transaction underwriter. Be skeptical, "
            "explicit about uncertainty, and do not treat the screening model as appraisal evidence."
        ),
    )
    result["queries"] = queries
    result["evidence"] = evidence
    result["market_summary"] = market_summary
    result["review_type"] = "ai_transaction_review"
    return result


def load_env_file(env_path: str | Path = ".env") -> None:
    """Load simple KEY=VALUE pairs from a local .env file into os.environ."""
    env_file = Path(env_path)
    if not env_file.exists():
        return

    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def build_search_queries(inputs: dict[str, Any]) -> list[str]:
    """Build focused web-search queries from the screening input."""
    aircraft_type = inputs["aircraft_type"]
    return [
        f"{aircraft_type} market demand lease rate secondary market",
        f"{aircraft_type} operator demand used aircraft value trends",
        f"{aircraft_type} maintenance cost shop visit LLP overview",
    ]


def build_market_summary_queries(aircraft_type: str) -> list[str]:
    """Build focused web-search queries for a live market summary."""
    return [
        f"{aircraft_type} market update lease rates demand outlook",
        f"{aircraft_type} secondary market value operators news",
        f"{aircraft_type} maintenance reliability fleet trends",
    ]


def collect_web_evidence(queries: list[str], per_query: int = 3) -> list[dict[str, str]]:
    """Collect lightweight evidence snippets from DuckDuckGo HTML results."""
    evidence: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    for query in queries:
        for item in duckduckgo_search(query, max_results=per_query):
            if item["url"] in seen_urls:
                continue
            seen_urls.add(item["url"])
            evidence.append(item)
    return evidence


def duckduckgo_search(query: str, max_results: int = 3) -> list[dict[str, str]]:
    """Search DuckDuckGo HTML and return title, url, and snippet results."""
    encoded_query = urllib.parse.quote_plus(query)
    url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            )
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            body = response.read().decode("utf-8", errors="ignore")
    except (urllib.error.URLError, TimeoutError):
        return []

    anchor_pattern = re.compile(
        r'<a[^>]*class="result__a"[^>]*href="(?P<href>[^"]+)"[^>]*>(?P<title>.*?)</a>',
        flags=re.IGNORECASE | re.DOTALL,
    )
    snippet_pattern = re.compile(
        r'<a[^>]*class="result__snippet"[^>]*>(?P<snippet>.*?)</a>|'
        r'<div[^>]*class="result__snippet"[^>]*>(?P<snippet_div>.*?)</div>',
        flags=re.IGNORECASE | re.DOTALL,
    )

    anchors = list(anchor_pattern.finditer(body))
    snippets = list(snippet_pattern.finditer(body))
    results: list[dict[str, str]] = []

    for index, anchor_match in enumerate(anchors[:max_results]):
        raw_href = html.unescape(anchor_match.group("href"))
        parsed = urllib.parse.urlparse(raw_href)
        if "uddg" in urllib.parse.parse_qs(parsed.query):
            target_url = urllib.parse.parse_qs(parsed.query)["uddg"][0]
        else:
            target_url = raw_href

        title = _clean_html(anchor_match.group("title"))
        snippet = ""
        if index < len(snippets):
            snippet = _clean_html(
                snippets[index].group("snippet") or snippets[index].group("snippet_div") or ""
            )

        if title and target_url:
            results.append(
                {
                    "query": query,
                    "title": title,
                    "url": target_url,
                    "snippet": snippet,
                }
            )

    return results


def _clean_html(text: str) -> str:
    """Remove HTML tags and normalize whitespace."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def build_review_prompt(
    inputs: dict[str, Any],
    depreciation_result: dict[str, Any],
    lrf_result: dict[str, Any] | None,
    risk_result: dict[str, Any],
    recommendation_result: dict[str, Any],
    reasoning_lines: list[str],
    evidence: list[dict[str, str]],
    market_summary_payload: dict[str, Any] | None = None,
) -> str:
    """Build a prompt that asks the model to challenge the screening output."""
    evidence_text = "\n".join(
        [
            f"- {item['title']} | {item['url']} | {item['snippet']}"
            for item in evidence[:8]
        ]
    )
    reasoning_text = "\n".join([f"- {line}" for line in reasoning_lines])
    lrf_value = "N/A" if lrf_result is None else f"{lrf_result['final_value_m']:.2f}M"
    market_summary_text = "No live market summary available."
    if market_summary_payload and market_summary_payload.get("success"):
        market_summary_text = market_summary_payload.get("summary_text", "").strip() or market_summary_text

    return f"""
You are reviewing whether an aircraft screening tool's conclusion looks reasonable.
Be skeptical. Use both the internal calculation summary and the external web evidence.

Return plain text with the following sections:
1. Verdict: Supportive / Mixed / Questionable
2. Overall assessment: 2-4 sentences
3. What supports the conclusion: bullets
4. What weakens or limits the conclusion: bullets
5. Suggested analyst follow-up: bullets
6. Source notes: cite the most relevant URLs

Internal screening inputs:
- Aircraft type: {inputs['aircraft_type']}
- Age years: {inputs['age_years']}
- Flight hours: {inputs['flight_hours']}
- Flight cycles: {inputs['flight_cycles']}
- Status: {inputs['status']}
- Engine type: {inputs['engine_type']}
- LLP remaining pct: {inputs['llp_remaining_pct']}
- Next shop visit years: {inputs['next_shop_visit_years']}
- Market demand score: {inputs['market_demand_score']}
- Monthly lease rate usd: {inputs['monthly_lease_rate_usd']}
- LRF pct: {inputs['lrf_pct']}
- Current lease status: {inputs['current_lease_status']}
- Operator credit score: {inputs['operator_credit_score']}

Internal outputs:
- Depreciation value: {depreciation_result['final_value']:.2f}M
- LRF value: {lrf_value}
- Reference value: {(depreciation_result['final_value'] if lrf_result is None else (depreciation_result['final_value'] + lrf_result['final_value_m']) / 2):.2f}M
- Technical risk: {risk_result['risk_label']} ({risk_result['total_score']})
- Recommendation: {recommendation_result['recommendation']}
- Recommendation summary: {recommendation_result['summary_reason']}

Internal reasoning lines:
{reasoning_text}

Live market summary:
{market_summary_text}

External web evidence:
{evidence_text}

Important constraints:
- Do not claim certainty.
- If web evidence is thin, say so clearly.
- Focus on whether the conclusion is directionally reasonable, not precise appraisal accuracy.
""".strip()


def build_transaction_review_prompt(
    inputs: dict[str, Any],
    depreciation_result: dict[str, Any],
    lrf_result: dict[str, Any] | None,
    risk_result: dict[str, Any],
    recommendation_result: dict[str, Any],
    reasoning_lines: list[str],
    market_trend: dict[str, Any] | None = None,
    lease_npv_result: dict[str, Any] | None = None,
    reserve_result: dict[str, Any] | None = None,
    evidence: list[dict[str, str]] | None = None,
    market_summary_payload: dict[str, Any] | None = None,
) -> str:
    """Build the prompt for the deeper AI transaction review."""
    evidence = evidence or []
    evidence_text = "\n".join(
        [
            f"- {item['title']} | {item['url']} | {item['snippet']}"
            for item in evidence[:8]
        ]
    ) or "No external web evidence was supplied."
    reasoning_text = "\n".join([f"- {line}" for line in reasoning_lines])
    lrf_value = "N/A" if lrf_result is None else f"{lrf_result['final_value_m']:.2f}M"
    lrf_raw = "N/A" if lrf_result is None else f"{lrf_result['raw_lrf_value_m']:.2f}M"
    lease_npv_text = "N/A"
    if lease_npv_result is not None:
        lease_npv_text = (
            f"{lease_npv_result['total_npv_m']:.2f}M "
            f"(cash flow {lease_npv_result['lease_cash_flow_npv_m']:.2f}M, "
            f"residual {lease_npv_result['residual_npv_m']:.2f}M)"
        )
    reserve_text = "N/A"
    if reserve_result is not None:
        reserve_text = (
            f"monthly {reserve_result['monthly_reserve_usd']:,.0f} USD, "
            f"annual {reserve_result['annual_reserve_usd']:,.0f} USD"
        )
    trend_text = "No static market trend assumption supplied."
    if market_trend is not None:
        trend_text = (
            f"{market_trend['demand_outlook']} demand, "
            f"lease trend {market_trend['lease_rate_trend_pct']:.1%}, "
            f"value trend {market_trend['value_trend_pct']:.1%}; "
            f"{market_trend['commentary']}"
        )
    market_summary_text = "No live market summary available."
    if market_summary_payload and market_summary_payload.get("success"):
        market_summary_text = market_summary_payload.get("summary_text", "").strip() or market_summary_text

    reserve_thresholds = recommendation_result.get("reserve_thresholds", {})

    return f"""
You are performing a second-pass aircraft transaction review.
The deterministic model already produced a screening recommendation. Your job is to challenge it, not rubber-stamp it.

Return plain text with these sections:
1. AI Investment View: Support / Challenge / Insufficient Evidence
2. Keep or Override Rule Recommendation: Keep BUY/WATCH/PASS or suggest a different one, with reasoning
3. Valuation Reasonableness: discuss depreciation value, LRF value, reference value, and any gap between methods
4. Technical and Maintenance View: discuss LLP, shop visit timing, reserve burden, utilization, and engine assumption
5. Transaction Diligence Questions: concrete questions an analyst should ask before trading
6. Deal Conditions: price, lease, records, inspection, or maintenance conditions required before proceeding
7. Evidence Limits: what the model cannot know from the supplied data

Internal inputs:
- Aircraft type: {inputs['aircraft_type']}
- Age years: {inputs['age_years']}
- Flight hours: {inputs['flight_hours']}
- Flight cycles: {inputs['flight_cycles']}
- Status: {inputs['status']}
- Engine type: {inputs['engine_type']}
- LLP remaining pct: {inputs['llp_remaining_pct']}
- Next shop visit years: {inputs['next_shop_visit_years']}
- Market demand score: {inputs['market_demand_score']}
- Monthly lease rate usd: {inputs['monthly_lease_rate_usd']}
- LRF pct: {inputs['lrf_pct']}
- Current lease status: {inputs['current_lease_status']}
- Operator credit score: {inputs['operator_credit_score']}
- Remaining lease years: {inputs['remaining_lease_years']}
- Discount rate pct: {inputs['discount_rate_pct']}
- Residual value pct of reference: {inputs['residual_value_pct_of_reference']}

Internal model outputs:
- Depreciation value: {depreciation_result['final_value']:.2f}M
- Raw LRF value: {lrf_raw}
- Adjusted LRF value: {lrf_value}
- Reference value: {(depreciation_result['final_value'] if lrf_result is None else (depreciation_result['final_value'] + lrf_result['final_value_m']) / 2):.2f}M
- Lease NPV: {lease_npv_text}
- Maintenance reserve proxy: {reserve_text}
- Technical risk: {risk_result['risk_label']} ({risk_result['total_score']})
- Rule recommendation: {recommendation_result['recommendation']}
- Rule summary: {recommendation_result['summary_reason']}
- Family reserve thresholds used by rule engine: {reserve_thresholds}
- Static market trend: {trend_text}

Internal reasoning:
{reasoning_text}

Live market summary, if available:
{market_summary_text}

External web evidence, if available:
{evidence_text}

Important constraints:
- Do not invent market comparables, lease rates, maintenance costs, or transaction prices.
- If the supplied data is insufficient, say exactly what is missing.
- Treat public search snippets as weak evidence.
- Output should support a human analyst's decision, not replace appraisal or technical due diligence.
""".strip()


def run_live_market_summary(
    aircraft_type: str,
    market_trend: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a live market summary from public search evidence and the configured LLM."""
    queries = build_market_summary_queries(aircraft_type)
    evidence = collect_web_evidence(queries)
    if not evidence:
        return {
            "success": False,
            "error": "No market evidence could be retrieved from public search results.",
            "queries": queries,
            "evidence": [],
            "summary_text": None,
        }

    static_context = ""
    if market_trend is not None:
        static_context = (
            f"\nStatic family assumption:\n"
            f"- Demand outlook: {market_trend['demand_outlook']}\n"
            f"- Lease rate trend pct: {market_trend['lease_rate_trend_pct']}\n"
            f"- Value trend pct: {market_trend['value_trend_pct']}\n"
            f"- Commentary: {market_trend['commentary']}\n"
        )

    evidence_text = "\n".join(
        [
            f"- {item['title']} | {item['url']} | {item['snippet']}"
            for item in evidence[:10]
        ]
    )
    prompt = f"""
Prepare a concise live market summary for the aircraft type {aircraft_type}.
Use the public search evidence below to summarize:
1. Current demand tone
2. Lease rate and asset value direction
3. Any notable fleet, reliability, maintenance, or operator themes
4. Main caveats and data quality limitations
5. A short analyst takeaway
{static_context}
Public search evidence:
{evidence_text}

Return plain text with short headings and bullet points. Be careful about uncertainty.
""".strip()

    result = call_llm(
        prompt,
        system_prompt=(
            "You are an aviation market analyst writing concise, evidence-aware market "
            "snapshots for aircraft investors."
        ),
    )
    result["queries"] = queries
    result["evidence"] = evidence
    result["summary_text"] = result.get("review_text")
    return result


def call_llm(prompt: str, system_prompt: str | None = None) -> dict[str, Any]:
    """Call a configured LLM provider. Prefer DeepSeek, then Ollama, then OpenAI-compatible."""
    load_env_file()
    system_prompt = system_prompt or (
        "You are a disciplined aviation asset screening reviewer. "
        "Ground your assessment in the supplied evidence."
    )

    deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
    if deepseek_api_key:
        return call_deepseek(
            prompt=prompt,
            api_key=deepseek_api_key,
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
            system_prompt=system_prompt,
        )

    ollama_model = os.getenv("OLLAMA_MODEL")
    if ollama_model:
        return call_ollama(prompt, ollama_model, system_prompt=system_prompt)

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if openai_api_key:
        return call_openai_compatible(
            prompt=prompt,
            api_key=openai_api_key,
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            system_prompt=system_prompt,
        )

    return {
        "success": False,
        "error": (
            "No LLM provider is configured. Fill DEEPSEEK_API_KEY in .env, or set "
            "OLLAMA_MODEL, or configure OPENAI_API_KEY."
        ),
        "provider": None,
        "model": None,
        "review_text": None,
    }


def call_deepseek(
    prompt: str,
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
) -> dict[str, Any]:
    """Call DeepSeek's OpenAI-compatible chat completions API."""
    url = f"{base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {"role": "user", "content": prompt},
        ],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {
            "success": False,
            "error": f"DeepSeek request failed: {exc}",
            "provider": "deepseek",
            "model": model,
            "review_text": None,
        }

    review_text = (
        body.get("choices", [{}])[0]
        .get("message", {})
        .get("content", "")
        .strip()
    )
    return {
        "success": True,
        "error": None,
        "provider": "deepseek",
        "model": model,
        "review_text": review_text,
    }


def call_ollama(prompt: str, model: str, system_prompt: str) -> dict[str, Any]:
    """Call a local Ollama model."""
    payload = {
        "model": model,
        "prompt": f"System instruction:\n{system_prompt}\n\nUser request:\n{prompt}",
        "stream": False,
    }
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {
            "success": False,
            "error": f"Ollama request failed: {exc}",
            "provider": "ollama",
            "model": model,
            "review_text": None,
        }

    return {
        "success": True,
        "error": None,
        "provider": "ollama",
        "model": model,
        "review_text": body.get("response", "").strip(),
    }


def call_openai_compatible(
    prompt: str,
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
) -> dict[str, Any]:
    """Call a chat-completions compatible API."""
    url = f"{base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {"role": "user", "content": prompt},
        ],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {
            "success": False,
            "error": f"OpenAI-compatible request failed: {exc}",
            "provider": "openai-compatible",
            "model": model,
            "review_text": None,
        }

    review_text = (
        body.get("choices", [{}])[0]
        .get("message", {})
        .get("content", "")
        .strip()
    )
    return {
        "success": True,
        "error": None,
        "provider": "openai-compatible",
        "model": model,
        "review_text": review_text,
    }
