"""Render a fictional bid review locally; never calls or signs into a vendor service."""
import argparse
import json
from pathlib import Path
import tempfile
import webbrowser

BASE = Path(__file__).resolve().parent

COPY = {
    "en": {
        "brand": "Bid Review Lab", "mode": "LOCAL SIMULATION", "boundary": "Fictional data · No vendor connection",
        "workspace": "DEMO WORKSPACE", "navigation": "Case workflow", "navReview": "Review & approval",
        "navRecon": "Reconciliation", "policy": "Team rule for this lab", "limit": "Maximum increase: +15%",
        "rule": "Illustrative team policy", "device": "Training workspace", "scope": "US only", "manual": "Manual max CPT",
        "reviewTitle": "Review an Apple Ads bid", "reviewLead": "Compare the suggested bid with the amount the reviewer will authorise",
        "reconTitle": "Reconcile a bid update", "reconLead": "Inspect the request outcome and later observation separately",
        "keyword": "Keyword", "campaign": "Campaign", "adgroup": "Ad group", "currency": "Currency",
        "baseline": "Current bid before the change", "proposal": "Original agent recommendation", "draft": "Amount for approval",
        "proposed": "Original proposal", "approval": "Approval card", "editable": "Edit the amount", "reviewer": "Simulated reviewer",
        "fromBase": "Increase from baseline", "expires": "Approval expires", "timebase": "UTC in this example",
        "apply": "Apply in lab", "reject": "Reject", "read": "Read back in lab", "reset": "Reset demo",
        "writeMode": "Simulated read & write", "readMode": "Simulated read only", "block": "Above the lab’s 15% limit",
        "ok": "Within the sample rule", "badAmt": "Enter a valid positive amount", "rejectStatus": "Rejected in the lab",
        "noWrite": "Read-only access · Cannot apply", "source": "Evidence for the suggestion",
        "estimate": "Hourly SoV estimate", "ending": "Window ending", "previous": "Prior Apple reading · fictional",
        "desiredShare": "Team target", "sumTitle": "Approved bid", "sentTitle": "Payload sent in lab",
        "statusTitle": "Latest observed bid", "auditTitle": "Audit timeline", "approvalRow": "Approval recorded",
        "requestRow": "Request sent · Response timed out", "afterRow": "Bid read from the fixture",
        "outTitle": "What the evidence supports", "targetSeen": "Target value observed", "different": "Different bid observed",
        "pending": "Read-back pending", "requestUnknown": "Request outcome unresolved",
        "matchingHelp": "A matching amount shows the bid at read-back time · It does not identify the writer",
        "differentHelp": "The observed value is different · The original request still needs reconciliation",
        "pendingHelp": "Read the same keyword in the lab to obtain the independent observation",
        "noAck": "No success response tied to the request", "observed": "Observed", "terminalFooter": "Sample data from case N06",
        "separate": "No automatic retry", "labOnly": "This is a runnable teaching interface, not an Apple Ads or AppsFlyer screen",
        "step1": "01", "step2": "02"
    },
    "zh": {
        "brand": "出价审核演练台", "mode": "本地教学仿真", "boundary": "虚构数据 · 不连接厂商账户",
        "workspace": "教学工作区", "navigation": "案例流程", "navReview": "复核与批准", "navRecon": "超时对账",
        "policy": "本演练的团队规则", "limit": "单次涨幅上限 +15%",
        "rule": "团队规则示例", "device": "演练工作区", "scope": "仅美国市场", "manual": "手动 Max CPT",
        "reviewTitle": "复核 Apple Ads 出价", "reviewLead": "对照 Agent 原建议和审批人实际要授权的价格",
        "reconTitle": "核验出价变更", "reconLead": "把请求结果和随后读到的价格分别记录",
        "keyword": "关键词", "campaign": "广告系列", "adgroup": "广告组", "currency": "币种",
        "baseline": "变更前读取的出价", "proposal": "Agent 原建议", "draft": "待批准出价",
        "proposed": "原建议", "approval": "审批记录", "editable": "修改金额", "reviewer": "模拟审批人",
        "fromBase": "相对原价的涨幅", "expires": "批准有效期", "timebase": "示例时间为 UTC",
        "apply": "模拟应用", "reject": "拒绝", "read": "模拟读回", "reset": "重置演练",
        "writeMode": "模拟读写权限", "readMode": "模拟只读权限", "block": "超过演练的 15% 涨幅上限",
        "ok": "符合本演练规则", "badAmt": "请输入有效的正数金额", "rejectStatus": "已在演练中拒绝",
        "noWrite": "只有只读权限，不能应用", "source": "建议依据",
        "estimate": "小时展示份额估计", "ending": "统计窗截至", "previous": "前一日报表读数 · 模拟",
        "desiredShare": "团队目标", "sumTitle": "已批准的出价", "sentTitle": "请求发出的值",
        "statusTitle": "最新读回的出价", "auditTitle": "审计时间线", "approvalRow": "批准已记录",
        "requestRow": "已发出模拟请求 · 等待响应超时", "afterRow": "从演练数据读回出价",
        "outTitle": "目前证据能证明什么", "targetSeen": "已读到目标值", "different": "读到其他价格",
        "pending": "待读回", "requestUnknown": "原请求结果待核实",
        "matchingHelp": "金额匹配只说明读回时的价格，无法确认是谁写入",
        "differentHelp": "读回金额不同，原请求仍需对账",
        "pendingHelp": "对同一个关键词执行模拟读回，取得独立的观测值",
        "noAck": "没有能关联到原请求的成功响应", "observed": "已观测", "terminalFooter": "使用本地 N06 示例数据",
        "separate": "暂停自动重试", "labOnly": "这是可运行的教学界面，并非 Apple Ads 或 AppsFlyer 后台截图",
        "step1": "01", "step2": "02"
    }
}

PAGE = r"""<!doctype html>
<html lang="__LANG__"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Bid Review Lab · mingmingcodes</title>
<style>
:root{--bg:#f1f4f6;--paper:#fff;--text:#162934;--muted:#4c616e;--edge:#d9e1e4;--blue:#184a6a;--deep:#142c3c;
--positive:#145c4d;--ok:#e8f4ee;--amber:#784c15;--aw:#fbf0da;--pale:#eaf2f8;--code:ui-monospace,'DejaVu Sans Mono',monospace}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:18px/1.52 system-ui,'Noto Sans CJK SC',sans-serif}
.hidden,[hidden]{display:none!important}a{color:inherit}
header{display:flex;align-items:center;justify-content:space-between;gap:24px;background:var(--deep);color:#fff;height:83px;padding:0 45px}
.mark{display:inline-grid;place-items:center;width:44px;height:44px;border-radius:8px;background:#285167;font:700 19px var(--code)}
.brand{display:flex;align-items:center;gap:16px;font-size:26px;font-weight:700;letter-spacing:-.02em}
.banner{display:flex;align-items:center;gap:16px;color:#cfe1e7;font-weight:560;font-size:16px}
.badge{display:inline-block;padding:5px 12px;border-radius:5px;font-size:15px;font-weight:700;background:var(--pale);color:var(--blue);white-space:nowrap}
.banner .badge{background:#305167;color:#ecf4f8;letter-spacing:.08em}
.layout{display:grid;grid-template-columns:270px minmax(0,1fr);min-height:calc(100vh - 83px)}
aside{padding:41px 25px;background:#e9eef1;border-right:1px solid var(--edge);display:flex;flex-direction:column;gap:21px}
.overline{font-size:14px;font-weight:800;color:var(--muted);letter-spacing:.1em;text-transform:uppercase}
.subnav{padding:13px 14px;border:1px solid transparent;border-radius:7px;color:#3d5563;font-weight:650;font-size:17px}
.subnav span{font:600 15px var(--code);color:#526a79;margin-right:10px}
.subnav.on{background:#dce9f1;border-color:#bbd2e0;color:#18384d}
.asidefoot{margin-top:20px;border-top:1px solid #d1dbdf;padding-top:19px;color:var(--muted);font-size:16px}
.asidefoot strong{display:block;color:#253b49;font-weight:700;margin:8px 0}
.container{padding:39px 54px 26px;max-width:1660px;width:100%;margin:0 auto}
.crumb{display:flex;gap:13px;align-items:center;color:var(--muted);font:600 14px var(--code);letter-spacing:.045em}
h1,h2,p{margin:0}h1{font-size:49px;letter-spacing:-.034em;line-height:1.2;margin:9px 0 8px}
.lead{font-size:20px;color:var(--muted);margin-bottom:22px}
.workspace{display:flex;align-items:center;gap:20px;justify-content:space-between;background:#f9fbfd;border:1px solid var(--edge);
border-radius:10px;padding:14px 21px;margin-bottom:20px;min-height:76px}
.workspace dl{margin:0;display:grid;grid-template-columns:1.25fr 1fr 0.8fr .55fr;column-gap:23px;flex:1}
.workspace dt{color:var(--muted);font-size:14px;font-weight:600}
.workspace dd{margin:2px 0 0;font:650 17px var(--code)}
.badges{display:flex;gap:8px;flex-wrap:wrap}
.totals{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:20px}
.tile{border:1px solid var(--edge);border-radius:12px;padding:18px 23px 17px;background:var(--paper);min-height:112px}
.tile em{font-size:17px;font-style:normal;color:var(--muted);font-weight:650}
.tile strong{display:block;font:700 41px/1.2 var(--code);margin-top:5px}
.tile.accent{background:#edf5fa;border-color:#bfd5e4;color:#184b6a}
.cols{display:grid;grid-template-columns:1.18fr .82fr;gap:19px;align-items:stretch}
.card{border:1px solid var(--edge);border-radius:12px;background:var(--paper);padding:21px 24px}
.card h2{font-size:24px;letter-spacing:-.02em;margin-bottom:11px}
.card-header{display:flex;justify-content:space-between;gap:12px;align-items:baseline}
.line{padding:12px 0;border-bottom:1px solid #e7ecee;display:flex;justify-content:space-between;gap:16px;align-items:baseline}
.line span{color:var(--muted);font-size:17px}.line strong{font-weight:650;white-space:nowrap}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px 24px;margin:13px 0}
label{font-weight:650;display:block;margin-bottom:8px;font-size:17px}
.inputrow{display:flex;align-items:center;gap:10px;border:1px solid #9fb9c9;border-radius:8px;padding:0 13px;max-width:285px;margin-bottom:4px;background:#fff}
.inputrow span{color:var(--muted);font:650 17px var(--code)}
input{font:700 27px/1.2 var(--code);min-width:0;width:100%;padding:11px 0;border:0;background:transparent;color:var(--text)}
input:focus{outline:none}.inputrow:focus-within,button:focus-visible{outline:3px solid #659ac0;outline-offset:2px}
.metric{font:700 22px var(--code);color:var(--text);min-height:31px}
.changed{color:var(--positive);background:var(--ok);font-weight:650;border-radius:6px;padding:9px 11px;margin:10px 0 13px;font-size:16px}
.changed.warn{background:var(--aw);color:var(--amber)}
.actions{display:flex;flex-wrap:wrap;gap:11px;margin-top:11px}
button{cursor:pointer;border:1px solid #b5c6ce;border-radius:7px;font:700 16px/1.3 inherit;
font-size:16px;font-family:inherit;font-weight:700;background:#fff;color:var(--text);padding:11px 17px}
button.primary{background:var(--blue);border-color:var(--blue);color:#fff}button:disabled{cursor:not-allowed;color:#667780;background:#ecf0f2;border-color:#dce3e6}
.note{color:var(--muted);font-size:16px;margin-top:12px}
.audit{list-style:none;padding:0;margin:9px 0 0}
.audit li{display:grid;grid-template-columns:115px 1fr;gap:13px;border-bottom:1px solid #e6ecee;padding:11px 0}
.audit time{color:var(--muted);font:650 16px var(--code);margin-top:4px}
.audit strong{display:block;font-size:18px}.audit small{display:block;color:var(--muted);font-size:16px}
.state-notice{padding:12px 14px;background:var(--ok);color:var(--positive);border-radius:9px;font-weight:750;margin:7px 0 10px}
.state-notice.warn{background:var(--aw);color:var(--amber)}
.footer{display:flex;justify-content:space-between;gap:20px;border-top:1px solid #d5dfe3;color:#4b616d;font-size:15px;font-weight:585;margin:22px 0 0;padding-top:13px}
footer strong{color:#244b60}
@media(max-width:1220px){.layout{grid-template-columns:220px minmax(0,1fr)}.container{padding:29px}.workspace dl{column-gap:14px}.workspace{flex-wrap:wrap}}
@media(max-width:850px){header{padding:16px;height:auto;min-height:78px;flex-wrap:wrap}.banner{font-size:13px;gap:8px}.banner .badge{font-size:12px}
.layout{display:block}aside{display:flex;flex-direction:row;border-right:0;border-bottom:1px solid var(--edge);padding:8px 16px;gap:8px}.sidetitle,.asidefoot{display:none}
.subnav{font-size:14px;padding:8px 9px}.container{padding:19px 15px 23px}h1{font-size:35px}.lead{font-size:17px}
.workspace dl{grid-template-columns:1fr 1fr;justify-content:stretch;row-gap:10px;width:100%}.workspace dd{font-size:13px}
.totals{gap:6px}.tile{padding:9px;min-height:86px}.tile strong{font-size:24px}.tile em{font-size:13px}
.cols{grid-template-columns:1fr}.card{padding:16px}.audit li{grid-template-columns:82px 1fr;gap:9px}.footer{flex-direction:column;gap:4px}
.card-header{align-items:flex-start}}
</style></head><body>
<header><div class="brand"><span class="mark" aria-hidden="true">mc</span><span data-t="brand"></span></div>
<div class="banner"><span class="badge" data-t="mode"></span><span data-t="boundary"></span></div></header>
<div class="layout">
<aside><div class="sidetitle"><div class="overline" data-t="workspace"></div><p>DEMO-01 / N06</p></div>
<div class="subnav on" id="nav-review" aria-current="step"><span>01</span><b data-t="navReview"></b></div>
<div class="subnav" id="nav-recon"><span>02</span><b data-t="navRecon"></b></div>
<div class="asidefoot"><div class="overline" data-t="policy"></div><strong data-t="limit"></strong><p data-t="timebase"></p></div>
</aside>
<main class="container">
<div class="crumb"><span data-t="device"></span><span aria-hidden="true">/</span><span>N06</span><span aria-hidden="true">/</span><span>2026-12-11</span></div>
<section id="review">
<h1 data-t="reviewTitle"></h1><p class="lead" data-t="reviewLead"></p>
<div class="workspace target"></div>
<div class="totals">
<div class="tile"><em data-t="baseline"></em><strong id="baseline"></strong></div>
<div class="tile"><em data-t="proposal"></em><strong id="proposal"></strong></div>
<div class="tile accent"><em data-t="draft"></em><strong id="draft"></strong></div>
</div>
<div class="cols">
<div class="card">
<div class="card-header"><h2 data-t="approval"></h2><span class="badge" id="permission"></span></div>
<div class="grid"><div>
<label for="amount" data-t="editable"></label><div class="inputrow"><span>USD</span><input id="amount" inputmode="decimal" maxlength="10" autocomplete="off"></div>
</div><div><label data-t="fromBase"></label><div class="metric" id="delta"></div></div></div>
<div class="line"><span data-t="reviewer"></span><strong id="reviewer"></strong></div>
<div class="line"><span data-t="expires"></span><strong id="expiry"></strong></div>
<div class="changed" id="validation" aria-live="polite"></div>
<div class="actions"><button class="primary" id="apply" data-t="apply" type="button"></button><button id="reject" data-t="reject" type="button"></button></div>
</div>
<div class="card"><h2 data-t="source"></h2>
<div class="line"><span data-t="estimate"></span><strong id="estimate"></strong></div>
<div class="line"><span data-t="ending"></span><strong id="ending"></strong></div>
<div class="line"><span data-t="previous"></span><strong id="previous"></strong></div>
<div class="line"><span data-t="desiredShare"></span><strong id="desired"></strong></div>
<p class="note" data-t="rule"></p></div>
</div>
</section>
<section id="recon" hidden>
<h1 data-t="reconTitle"></h1><p class="lead" data-t="reconLead"></p>
<div class="workspace target"></div>
<div class="totals">
<div class="tile"><em data-t="sumTitle"></em><strong id="approved"></strong></div>
<div class="tile"><em data-t="sentTitle"></em><strong id="sent"></strong></div>
<div class="tile accent"><em data-t="statusTitle"></em><strong id="readback">—</strong></div>
</div>
<div class="cols">
<div class="card"><h2 data-t="auditTitle"></h2><ol class="audit" id="timeline"></ol>
<div class="actions"><button class="primary" id="read" data-t="read" type="button"></button><button id="reset" data-t="reset" type="button"></button></div>
</div>
<div class="card"><h2 data-t="outTitle"></h2>
<div id="current-state" class="state-notice" aria-live="polite" data-t="pending"></div>
<div class="state-notice warn" data-t="requestUnknown"></div>
<p class="note" id="explanation"></p><div class="line"><span data-t="noAck"></span></div>
<p class="note" data-t="separate"></p></div>
</div></section>
<footer class="footer"><span data-t="labOnly"></span><strong>mingmingcodes.com</strong></footer>
</main></div>
<script>
'use strict';
const { lang, L, caseData: D, readOnly } = __DATA__;
const $ = id => document.getElementById(id);
for (const node of document.querySelectorAll('[data-t]')) node.textContent = L[node.dataset.t];
function el(tag, value) { const e=document.createElement(tag); if(value!==undefined)e.textContent=value; return e; }
for (const n of document.querySelectorAll('.target')) {
  const dl=el('dl');
  for (const [l,v] of [[L.keyword,D.target.keyword],[L.campaign,D.target.campaign],[L.adgroup,D.target.ad_group],[L.currency,D.target.currency]]) {
    const p=el('div');p.append(el('dt',l),el('dd',v));dl.append(p);
  }
  const p=el('div');p.className='badges';
  for(const a of [L.scope,L.manual]){ const tag=el('span',a);tag.className='badge';p.append(tag); }
  n.append(dl,p);
}
function displayAmount(value) { return '$'+Number(value).toFixed(2); }
function time(s) { return s.slice(11,16)+' UTC'; }
function band(a) { return a[0]+'–'+a[1]+'%'; }
function cents(s) { if(!/^\d{1,6}(\.\d{1,2})?$/.test(s))return 0;return Math.round(Number(s)*100); }
$('baseline').textContent=displayAmount(D.baseline);
$('proposal').textContent=displayAmount(D.proposed);
$('reviewer').textContent=D.approval.approved_by;
$('expiry').textContent=time(D.approval.expires_at);
$('permission').textContent=readOnly?L.readMode:L.writeMode;
$('estimate').textContent=band(D.evidence.band_percent);
$('ending').textContent=time(D.evidence.period_end);
$('previous').textContent=D.evidence.daily_mock.percent+'% · '+D.evidence.daily_mock.date;
$('desired').textContent=band(D.evidence.target_percent);
$('amount').value=D.proposed;
let amount=null, applied=false, rejected=false, didRead=false;
function refresh() {
 const price=cents($('amount').value), base=cents(D.baseline), increase=((price-base)*100/base);
 const block=(price-base)*100>15*base;
 $('draft').textContent=price>0?displayAmount(price/100):'—';
 $('delta').textContent=price>0 ? (increase>=0?'+':'')+increase.toFixed(1)+'%' : '—';
 $('validation').textContent=rejected?L.rejectStatus:readOnly?L.noWrite:!price?L.badAmt:block?L.block:L.ok;
 $('validation').classList.toggle('warn',rejected||readOnly||!price||block);
 $('apply').disabled=rejected||readOnly||!price||block;
 $('amount').disabled=rejected||readOnly;
 $('reject').disabled=rejected;
 return price;
}
function row(when,title,brief) {
 const v=el('li'), body=el('div');
 body.append(el('strong',title),el('small',brief));
 v.append(el('time',time(when)),body); $('timeline').append(v);
}
$('amount').addEventListener('input',refresh);
$('reject').addEventListener('click',()=>{rejected=true;refresh();});
$('apply').addEventListener('click',()=>{
 const p=refresh(); if(applied||$('apply').disabled)return;
 amount=p;applied=true;
 $('approved').textContent=displayAmount(amount/100);
 $('sent').textContent=displayAmount(amount/100);
 $('explanation').textContent=L.pendingHelp;
 row(D.approval.approved_at,L.approvalRow,'USD '+(amount/100).toFixed(2)+' · '+D.revision);
 row(D.preflight.attempt_at,L.requestRow,'N06 · '+D.target.id);
 $('review').hidden=true;$('recon').hidden=false;
 $('nav-review').classList.remove('on');$('nav-review').removeAttribute('aria-current');
 $('nav-recon').classList.add('on');$('nav-recon').setAttribute('aria-current','step');
});
$('read').addEventListener('click',()=>{
 if(!applied||didRead)return;
 didRead=true;
 const n=cents(D.observation.read_bid), same=n===amount;
 $('readback').textContent=displayAmount(n/100);
 $('current-state').textContent=same?L.targetSeen:L.different;
 $('current-state').classList.toggle('warn',!same);
 $('explanation').textContent=same?L.matchingHelp:L.differentHelp;
 row(D.observation.read_at,L.afterRow,D.observation.read_currency+' '+D.observation.read_bid+' · '+D.observation.read_target_id);
 $('read').disabled=true;
});
$('reset').addEventListener('click',()=>location.reload());
refresh();
</script></body></html>
"""

def html_for(lang: str, read_only: bool = False) -> str:
    if lang not in COPY:
        raise ValueError("lang must be en or zh")
    items = json.loads((BASE / "synthetic-traces_R3.json").read_text(encoding="utf-8"))
    item = next(t for t in items if t["case"] == "N06")
    assert item["observation"]["response"] == "TIMEOUT" and item["observation"]["correlated"] is False
    data = json.dumps(dict(lang=lang, L=COPY[lang], caseData=item, readOnly=read_only), ensure_ascii=False)
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return PAGE.replace("__LANG__", "zh-CN" if lang == "zh" else "en-GB").replace("__DATA__", data)

def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--lang", choices=("en", "zh"), default="en")
    args.add_argument("--read-only", action="store_true")
    args.add_argument("--out", type=Path, help="Write a local HTML view to this new path without opening it")
    cfg = args.parse_args()
    built = html_for(cfg.lang, cfg.read_only)
    if cfg.out:
        p = cfg.out.resolve()
        with p.open("x", encoding="utf-8") as f:
            f.write(built)
        print(p)
    else:
        with tempfile.NamedTemporaryFile(prefix="mingmingcodes-bid-review-", suffix=".html", mode="w", encoding="utf-8", delete=False) as f:
            f.write(built)
            p = Path(f.name)
        print(p)
        webbrowser.open(p.as_uri())

if __name__ == "__main__":
    main()
