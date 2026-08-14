"""企脉｜中小企业经营画像 Agent - 可执行初赛 Demo。

标准库实现，无需安装第三方包。功能：
1. 读取模拟企业材料；
2. 结构化关键事实并保留来源；
3. 运行可审计的规则卡，生成经营信号；
4. 输出人工确认项、服务任务和 JSON/HTML 报告。

本 Demo 只做金融辅助，不输出授信审批、投资建议或保险赔付结论。
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = BASE_DIR / "sample_data" / "case.json"
DEFAULT_OUTPUT = BASE_DIR / "demo_output"
PUBLIC_SITE_DIR = BASE_DIR.parent / "企脉_公网网站"
DEFAULT_PUBLIC_TEMPLATE = PUBLIC_SITE_DIR / "index.template.html"
DEFAULT_PUBLIC_HTML = PUBLIC_SITE_DIR / "index.html"
DEFAULT_PUBLIC_JSON = PUBLIC_SITE_DIR / "report.json"


def parse_date(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def fmt_money(value: Any) -> str:
    if value is None:
        return "待核实"
    return f"¥{float(value):,.0f}"


def read_case(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def get_document(case: dict[str, Any], doc_type: str) -> dict[str, Any] | None:
    for document in case.get("documents", []):
        if document.get("type") == doc_type:
            return document
    return None


def evidence(document: dict[str, Any] | None, field: str, fallback: str = "") -> dict[str, str]:
    if not document:
        return {"source": "未找到来源", "field": field, "value": fallback}
    return {
        "source": f"{document.get('type', '材料')} / {document.get('id', '未编号')}",
        "field": field,
        "value": str(document.get("fields", {}).get(field, fallback)),
    }


def analyze(case: dict[str, Any]) -> dict[str, Any]:
    company = case.get("company", {})
    order_doc = get_document(case, "订单截图")
    cash_doc = get_document(case, "回款流水")
    contract_doc = get_document(case, "合同摘要")
    signals: list[dict[str, Any]] = []
    quality_warnings: list[str] = []

    order_fields = (order_doc or {}).get("fields", {})
    promised = order_fields.get("promised_delivery")
    updated = order_fields.get("updated_delivery")
    if promised and updated:
        promised_date = parse_date(promised)
        updated_date = parse_date(updated)
        if updated_date > promised_date:
            delay_days = (updated_date - promised_date).days
            signals.append({
                "id": "SIG-01",
                "title": "交付节点出现变动",
                "status": "待人工确认",
                "severity": "关注",
                "certainty": "规则命中，原因未确认",
                "rule": "updated_delivery > promised_delivery",
                "explanation": f"订单交付日期较原计划后移 {delay_days} 天，需核实是否为客户变更、产能安排或物流原因。",
                "evidence": [
                    evidence(order_doc, "promised_delivery", promised),
                    evidence(order_doc, "updated_delivery", updated),
                ],
                "questions": ["是否存在客户变更或补充协议？", "是否存在生产/物流异常记录？"],
                "actions": ["补充订单变更记录", "在客户回访中核实交付原因"],
            })
    else:
        quality_warnings.append("订单材料缺少 promised_delivery 或 updated_delivery，无法判断交付变化。")

    repayment_dates: list[dt.date] = []
    for item in case.get("repayments", []):
        try:
            repayment_dates.append(parse_date(item["date"]))
        except (KeyError, TypeError, ValueError):
            quality_warnings.append("存在无法解析日期的回款记录，已跳过该记录。")
    if len(repayment_dates) >= 2:
        repayment_dates.sort()
        gaps = [(b - a).days for a, b in zip(repayment_dates, repayment_dates[1:])]
        max_gap = max(gaps)
        if max_gap > 30:
            signals.append({
                "id": "SIG-02",
                "title": "相邻回款间隔拉长",
                "status": "待人工确认",
                "severity": "关注",
                "certainty": "规则命中，原因未确认",
                "rule": "max(repayment_gap_days) > 30",
                "explanation": f"样例回款时间线中最大相邻间隔为 {max_gap} 天，不能直接等同于风险，需要核实账期、争议款或季节性因素。",
                "evidence": [
                    evidence(cash_doc, "repayment_dates", ", ".join(item["date"] for item in case.get("repayments", []))),
                    {"source": "日期计算工具", "field": "max_gap_days", "value": str(max_gap)},
                ],
                "questions": ["是否存在已开票未到期？", "是否存在争议款或季节性回款？"],
                "actions": ["补充应收账款明细", "生成客户回访提纲"],
            })
    else:
        quality_warnings.append("回款记录少于 2 条，无法计算相邻回款间隔。")

    contract_fields = (contract_doc or {}).get("fields", {})
    customer_share = contract_fields.get("top_customer_share")
    if isinstance(customer_share, (int, float)):
        if customer_share >= 0.60:
            signals.append({
                "id": "SIG-03",
                "title": "客户集中情况需要核实",
                "status": "待人工确认",
                "severity": "关注",
                "certainty": "规则命中，经营影响未确认",
                "rule": "top_customer_share >= 0.60",
                "explanation": f"合同摘要记录单一客户贡献约 {customer_share:.0%}，需核实客户结构、订单稳定性与替代来源。",
                "evidence": [
                    evidence(contract_doc, "top_customer_share", str(customer_share)),
                    evidence(contract_doc, "customer", ""),
                ],
                "questions": ["该客户占比是否为季节性阶段值？", "是否存在其他稳定客户或在手订单？"],
                "actions": ["补充客户结构摘要", "生成订单来源核查清单"],
            })
    else:
        quality_warnings.append("合同材料缺少 top_customer_share，无法运行客户集中规则。")

    observed_facts = [
        {
            "field": "客户",
            "value": order_fields.get("customer", "待核实"),
            "source": evidence(order_doc, "customer")["source"],
            "status": "已识别" if order_fields.get("customer") else "待核实",
        },
        {
            "field": "订单金额",
            "value": fmt_money(order_fields.get("order_amount")),
            "source": evidence(order_doc, "order_amount")["source"],
            "status": "已识别" if order_fields.get("order_amount") is not None else "待核实",
        },
        {
            "field": "原计划交付",
            "value": promised or "待核实",
            "source": evidence(order_doc, "promised_delivery")["source"],
            "status": "已识别" if promised else "待核实",
        },
        {
            "field": "合同账期",
            "value": f"{contract_fields.get('payment_term_days', '待核实')} 天",
            "source": evidence(contract_doc, "payment_term_days")["source"],
            "status": "待确认" if contract_fields.get("term_note") else "已识别",
        },
    ]

    unique_actions: list[str] = []
    for signal in signals:
        for action in signal["actions"]:
            if action not in unique_actions:
                unique_actions.append(action)
    service_tasks = [
        {"type": "客户回访", "task": "核实回款、交付和账期变化", "status": "待人工确认"},
        {"type": "补充材料", "task": "收集订单变更、应收明细和客户结构摘要", "status": "待补充"},
        {"type": "跟踪提醒", "task": "将已确认信号纳入下一次经营复盘", "status": "待安排"},
    ]
    if unique_actions:
        service_tasks[0]["task"] = "；".join(unique_actions)

    return {
        "product": "企脉｜中小企业经营画像 Agent",
        "company_profile": {
            "name": company.get("name", "未命名企业"),
            "industry": company.get("industry", "待补充"),
            "period": company.get("period", "待补充"),
            "mode": "模拟数据",
        },
        "observed_facts": observed_facts,
        "signals": signals,
        "quality_warnings": quality_warnings,
        "service_tasks": service_tasks,
        "human_confirmation": {
            "required": True,
            "message": "以上内容仅为资料理解、规则匹配和风险提示，不替代授信审批、投资判断、保险赔付或其他专业机构决策。",
        },
        "audit": {
            "rules_version": "demo-0.1",
            "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "input_file": "sample_data/case.json",
            "data_policy": "自建模拟数据；不包含真实企业或个人敏感信息。",
        },
    }


def write_json(report: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)


def render_html(report: dict[str, Any]) -> str:
    profile = report["company_profile"]
    facts = report["observed_facts"]
    signals = report["signals"]
    tasks = report["service_tasks"]
    warning_html = "".join(f"<li>{html.escape(item)}</li>" for item in report["quality_warnings"]) or "<li>未发现输入完整性问题。</li>"
    fact_rows = "".join(
        f"<tr><td>{html.escape(str(f['field']))}</td><td>{html.escape(str(f['value']))}</td><td>{html.escape(str(f['source']))}</td><td>{html.escape(str(f['status']))}</td></tr>"
        for f in facts
    )
    signal_blocks = []
    for signal in signals:
        ev = "".join(
            f"<li><b>{html.escape(str(item['source']))}</b> · {html.escape(str(item['field']))} = {html.escape(str(item['value']))}</li>"
            for item in signal["evidence"]
        )
        questions = "".join(f"<li>{html.escape(q)}</li>" for q in signal["questions"])
        signal_blocks.append(
            f"<article class='signal'><div class='signal-head'><span>{html.escape(signal['id'])}</span><b>{html.escape(signal['title'])}</b><em>{html.escape(signal['status'])}</em></div>"
            f"<p>{html.escape(signal['explanation'])}</p><h4>证据链</h4><ul>{ev}</ul><h4>待核问题</h4><ul>{questions}</ul>"
            f"<div class='rule'>规则卡：{html.escape(signal['rule'])} · 确定性：{html.escape(signal['certainty'])}</div></article>"
        )
    task_rows = "".join(
        f"<li><b>{html.escape(t['type'])}</b>：{html.escape(t['task'])} <span>{html.escape(t['status'])}</span></li>" for t in tasks
    )
    return f"""<!doctype html>
<html lang='zh-CN'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>企脉经营画像｜{html.escape(profile['name'])}</title>
<style>
body{{margin:0;background:#f5f7fa;color:#101318;font-family:Arial,'Microsoft YaHei',sans-serif;line-height:1.55}}
.wrap{{max-width:1120px;margin:0 auto;padding:34px 26px 60px}}
h1{{font-size:34px;margin:0 0 8px}} h2{{font-size:24px;margin:34px 0 14px}} h3{{font-size:19px;margin:0}} h4{{font-size:15px;color:#1f5ec8;margin:14px 0 3px}}
.eyebrow{{color:#1f5ec8;font-weight:bold;font-size:14px}} .muted{{color:#5d6672}}
.hero{{display:flex;justify-content:space-between;gap:24px;align-items:flex-end;margin-bottom:24px}}
.tag{{background:#ddf1fc;color:#1f5ec8;border-radius:999px;padding:6px 12px;font-weight:bold;font-size:13px}}
.notice{{background:#fff4de;border:1px solid #ead49e;padding:13px 16px;border-radius:10px;margin:20px 0}}
.notice strong{{color:#8a5b00}} table{{width:100%;border-collapse:collapse;background:white;border:1px solid #d7dce2}} th,td{{padding:11px 12px;text-align:left;border-bottom:1px solid #e4e8ed;font-size:14px}} th{{color:#5d6672;font-weight:bold}}
.signal{{background:white;border:1px solid #b9e4f9;border-radius:12px;padding:18px 20px;margin:14px 0}} .signal-head{{display:flex;align-items:center;gap:12px}} .signal-head span{{color:#1f5ec8;font-weight:bold}} .signal-head em{{margin-left:auto;background:#eaf6fd;color:#1f5ec8;padding:4px 10px;border-radius:999px;font-style:normal;font-size:13px}} .signal p{{margin:12px 0 0;font-size:16px}} ul{{margin:4px 0 0;padding-left:20px}} li{{margin:4px 0}} .rule{{margin-top:14px;padding:9px 12px;background:#f1f3f5;color:#5d6672;font-size:13px;border-radius:7px}}
.tasks{{background:#eaf6fd;border:1px solid #c9e8f7;border-radius:12px;padding:17px 20px}} .tasks span{{float:right;color:#1f5ec8;font-size:13px}}
.footer{{color:#5d6672;font-size:13px;margin-top:34px;border-top:1px solid #c8ced6;padding-top:14px}}
@media(max-width:800px){{.hero{{display:block}} table{{font-size:12px}} th,td{{padding:8px}}}}
</style></head><body><main class='wrap'>
<div class='eyebrow'>AI+金融 / 企脉 · 初赛 Demo</div><div class='hero'><div><h1>{html.escape(profile['name'])} · 经营画像</h1><div class='muted'>{html.escape(str(profile['industry']))} · {html.escape(str(profile['period']))}</div></div><span class='tag'>{html.escape(profile['mode'])}</span></div>
<div class='notice'><strong>金融辅助边界：</strong>{html.escape(report['human_confirmation']['message'])}</div>
<h2>一、结构化事实</h2><table><thead><tr><th>字段</th><th>抽取结果</th><th>来源</th><th>状态</th></tr></thead><tbody>{fact_rows}</tbody></table>
<h2>二、经营信号与证据链</h2>{''.join(signal_blocks) if signal_blocks else '<p class="muted">当前没有命中规则；请检查输入完整性。</p>'}
<h2>三、服务任务</h2><div class='tasks'><ul>{task_rows}</ul></div>
<h2>四、数据质量与审计</h2><ul>{warning_html}</ul><p class='muted'>规则版本：{html.escape(report['audit']['rules_version'])} · 生成时间：{html.escape(report['audit']['generated_at'])} · {html.escape(report['audit']['data_policy'])}</p>
<div class='footer'>企脉 Demo 仅用于验证资料理解、规则匹配、风险提示与流程辅助闭环；不构成授信、投资、赔付或法律合规结论。</div>
</main></body></html>"""


def write_html(report: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html(report), encoding="utf-8")


def render_public_html(report: dict[str, Any], template_path: Path) -> str:
    """将 Demo 生成的报告注入公网网站模板。"""
    template = template_path.read_text(encoding="utf-8")
    marker = "__REPORT_JSON__"
    if marker not in template:
        raise ValueError(f"公网网站模板缺少占位符：{marker}")
    payload = json.dumps(report, ensure_ascii=False, separators=(",", ":"))
    # 防止输入材料中的尖括号意外结束 script 标签。
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return template.replace(marker, payload)


def write_public_site(
    report: dict[str, Any],
    template_path: Path,
    html_path: Path,
    json_path: Path,
) -> None:
    """根据本次 Demo 报告更新公网网站和可导入的 JSON。"""
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(render_public_html(report, template_path), encoding="utf-8")
    write_json(report, json_path)


def serve(output_dir: Path, port: int, start_page: str = "report.html") -> None:
    handler = lambda *args, **kwargs: SimpleHTTPRequestHandler(*args, directory=str(output_dir), **kwargs)
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    url = f"http://127.0.0.1:{port}/{start_page}"
    print(f"企脉 Demo 已启动：{url}")
    print("按 Ctrl+C 停止服务。")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    finally:
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser(description="企脉中小企业经营画像 Agent Demo")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="输入 JSON 样例路径")
    parser.add_argument("--json", type=Path, default=DEFAULT_OUTPUT / "report.json", help="JSON 输出路径")
    parser.add_argument("--html", type=Path, default=DEFAULT_OUTPUT / "report.html", help="HTML 输出路径")
    parser.add_argument("--public-template", type=Path, help="公网网站模板路径；默认自动查找同级网站目录")
    parser.add_argument("--public-html", type=Path, help="公网网站 HTML 输出路径")
    parser.add_argument("--public-json", type=Path, help="公网网站可导入的 JSON 输出路径")
    parser.add_argument("--serve", action="store_true", help="生成报告并启动本地网页")
    parser.add_argument("--port", type=int, default=8765, help="本地网页端口")
    args = parser.parse_args()

    case = read_case(args.input)
    report = analyze(case)
    write_json(report, args.json)
    write_html(report, args.html)
    print(f"已生成 JSON：{args.json}")
    print(f"已生成 HTML：{args.html}")
    print(f"命中经营信号：{len(report['signals'])} 条；需人工确认：{report['human_confirmation']['required']}")

    public_template = args.public_template or DEFAULT_PUBLIC_TEMPLATE
    public_html = args.public_html or DEFAULT_PUBLIC_HTML
    public_json = args.public_json or DEFAULT_PUBLIC_JSON
    public_generated = False
    if args.public_template and not public_template.exists():
        raise FileNotFoundError(f"找不到公网网站模板：{public_template}")
    if public_template.exists():
        write_public_site(report, public_template, public_html, public_json)
        public_generated = True
        print(f"已根据本次 Demo 报告更新公网网站：{public_html}")
        print(f"已生成公网网站数据：{public_json}")
    if args.serve:
        if public_generated:
            serve(public_html.parent, args.port, public_html.name)
        else:
            serve(args.html.parent, args.port)


if __name__ == "__main__":
    main()
