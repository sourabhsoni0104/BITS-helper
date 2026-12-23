"""Shared look for the workbench and the demo page."""
from __future__ import annotations

from pathlib import Path

FONT_PATH = "/static/schibsted-grotesk.woff2"
FONT_FILE = Path(__file__).with_name("static") / "schibsted-grotesk.woff2"

CSS = """
@font-face{font-family:Schibsted;src:url(/static/schibsted-grotesk.woff2) format('woff2');font-weight:400 900;font-display:swap}
:root{color-scheme:light;--ink:#14203c;--soft:#4d5872;--line:#cfd5e1;--paper:#fff;--wash:#eef1f7;--gold:#ffc72c;--blue:#1f3f9c;--red:#d63d2c;
--compre:#1f3f9c;--midsem:#d63d2c;--quiz:#ffc72c;--lab:#1a8573;--project:#86b8ec;--other:#b9c1d1;
font-family:Schibsted,"Helvetica Neue",Arial,sans-serif;font-size:17px;line-height:1.5;color:var(--ink);background:var(--paper)}
*{box-sizing:border-box}body{margin:0}
.wrap{max-width:1080px;margin:auto;padding:0 24px}
header.top{background:var(--ink);color:#fff}
header.top .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:0 6px;min-height:60px}
header.top a{color:#fff;text-decoration:none;font-weight:600;padding:0 11px;min-height:44px;display:inline-flex;align-items:center;border-radius:6px}
header.top a.home{font-size:1.3rem;font-weight:850;letter-spacing:-.03em;padding-left:0;margin-right:14px}
header.top a:not(.home):hover{background:#2b3a60}header.top a[aria-current]{background:var(--gold);color:var(--ink)}
.account{margin-left:auto;display:flex;align-items:center;gap:6px}header.top .wrap{max-width:1240px}header.top button{margin:0;background:none;color:#fff;border:1px solid #6b789b;min-height:44px;padding:0 13px}
main{padding:44px 0 90px}
h1{overflow-wrap:anywhere;font-size:clamp(2.1rem,5.2vw,3.4rem);line-height:1.04;letter-spacing:-.04em;font-weight:850;margin:0 0 14px;text-wrap:balance}
h2{font-size:1.4rem;line-height:1.2;letter-spacing:-.02em;font-weight:800;margin:0 0 8px}h3{font-size:1.12rem;line-height:1.3;margin:0 0 4px;font-weight:750}
p{margin:0 0 14px;max-width:68ch}.lede{font-size:1.15rem;color:var(--soft)}.muted,.meta,.sources{color:var(--soft);font-size:.95rem}
a,.link{color:var(--blue);font-weight:650;text-underline-offset:3px}
.panel{border-top:3px solid var(--ink);padding:22px 0 8px;margin:34px 0 0}
.panel .panel{border-top-width:1px}
.card{padding:18px 0;border-top:1px solid var(--line)}
label{display:block;font-weight:700;font-size:.95rem;margin:16px 0 6px}
input,select,textarea{font:inherit;color:inherit;background:#fff;border:1.5px solid #7d88a3;border-radius:6px;padding:9px 12px;width:100%;min-height:46px}
textarea{min-height:100px;resize:vertical}input[type=file]{padding:10px;border-style:dashed}input[type=checkbox]{width:20px;height:20px;min-height:0;margin:0;accent-color:var(--blue)}
:focus-visible{outline:3px solid var(--gold);outline-offset:2px;box-shadow:0 0 0 2px var(--ink)}
button,.button{font:inherit;font-weight:750;background:var(--blue);color:#fff;border:0;border-radius:6px;min-height:46px;padding:9px 20px;margin-top:18px;cursor:pointer;display:inline-flex;align-items:center;text-decoration:none}
button:hover,.button:hover{background:#17317c}button[aria-busy=true]{opacity:.65;cursor:progress}
.secondary{background:var(--wash);color:var(--ink)}.secondary:hover{background:#dde3ef}header.top button:hover{background:#2b3a60}
.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:0 24px}
.error,.ok,.banner{padding:13px 16px;border-radius:6px;max-width:none}.error{background:#fbe0dc;color:#7c1a10}.ok{background:#d9f0e9;color:#0c4e41}.banner{background:var(--gold);font-weight:650;margin:20px 0}
.empty{background:var(--wash);padding:22px;border-radius:6px;margin:20px 0;color:var(--soft)}
table{border-collapse:collapse;width:100%;display:block;overflow-x:auto}th,td{text-align:left;vertical-align:top;padding:8px 8px 8px 0;border-bottom:1px solid var(--line);min-width:100px}th{font-size:.9rem}
td:first-child{min-width:200px}td button{margin:0}
pre{font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--wash);padding:16px;border-radius:6px;overflow-x:auto;margin:12px 0}pre.wrapped{white-space:pre-wrap;overflow-wrap:anywhere}
.pill{display:inline-block;background:var(--gold);border-radius:4px;padding:2px 9px;font-size:.88rem;font-weight:700;margin:0 6px 6px 0}
code{background:var(--wash);padding:2px 5px;border-radius:4px}summary{cursor:pointer;font-weight:650;padding:10px 0}
/* how a course splits its 100 marks */
.marks{display:flex;width:100%;height:46px;border-radius:5px;overflow:hidden;gap:2px}
.marks span{display:flex;align-items:center;justify-content:center;min-width:0;font-weight:750;font-size:.95rem;color:#fff;overflow:hidden}
.k-compre{background:var(--compre)}.k-midsem{background:var(--midsem)}.k-lab{background:var(--lab)}
.marks .k-quiz,.marks .k-project,.marks .k-other{color:var(--ink)}.k-quiz{background:var(--quiz)}.k-project{background:var(--project)}.k-other{background:var(--other)}
.key{display:flex;flex-wrap:wrap;gap:4px 20px;list-style:none;padding:0;margin:18px 0;font-size:.95rem}.key li{display:flex;align-items:center;gap:7px}.key i{width:16px;height:16px;border-radius:3px}
.course{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:6px 30px;padding:18px 0;border-top:1px solid var(--line);align-items:center}
.course h3{font-size:1.15rem}.course h3 b{font-weight:850;white-space:nowrap}.course p{margin:0}.course details{grid-column:1/-1}.course ul{margin:4px 0;padding-left:20px;columns:2 260px}
.course details,.course>*,.turn{min-width:0}main a{overflow-wrap:anywhere}.nomarks{color:var(--soft);font-size:.95rem}
.find{display:grid;grid-template-columns:2fr 1fr 1.3fr auto;gap:0 14px;align-items:end}.find button{margin:0}
.toggles{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:0 24px;margin-top:8px;border:0;padding:0}.toggles label{display:flex;align-items:center;gap:9px;min-height:44px;margin:0;font-weight:550}
.pager{display:flex;gap:12px;align-items:center;margin-top:20px}
.start{background:var(--gold);margin:-44px 0 0;padding:58px 0 48px}.start .lede{color:var(--ink)}.start .marks{height:clamp(54px,8vw,84px);margin-top:8px;border-radius:0;gap:0}.start .marks .k-quiz{background:#fff}
.start .strip{margin-top:22px}.start .strip p{margin:0;font-weight:650;max-width:none}.start .actions{display:flex;flex-wrap:wrap;gap:12px;margin:8px 0 14px}.start .actions button,.start .actions a{margin:0}
.start .button{background:var(--ink)}.start .button:hover{background:#26365e}
.split{display:grid;grid-template-columns:1fr 1fr;gap:0 44px}
.turn{margin:0 0 30px}.turn .ask{background:var(--wash);border-radius:6px;padding:13px 16px;font-weight:650;max-width:none}.turn .reply{max-width:72ch}
.turn blockquote{margin:0 0 16px;padding:0;max-width:72ch}.try{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}.try button{margin:0;font-weight:600;text-align:left}
.grid{display:grid;grid-template-columns:minmax(270px,.8fr) minmax(0,1.4fr);gap:20px 44px}
.progress{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px}.progress div{border-left:4px solid var(--gold);padding-left:10px}
@media(max-width:820px){.course,.split,.grid{grid-template-columns:1fr}.find{grid-template-columns:1fr 1fr}.find>div:first-child{grid-column:1/-1}.find button{margin-top:14px}}
@media(max-width:600px){:root{font-size:16px}.wrap{padding:0 16px}header.top .wrap{padding-top:6px;padding-bottom:8px}header.top a{padding:0 9px}header.top a.home{margin-right:auto}header.top nav{order:2;width:100%}header.top nav a:first-child{margin-left:-9px}.account a{display:none!important}main{padding:28px 0 70px}.start{margin-top:-28px;padding:36px 0}.course ul{columns:1}}
header.top nav{display:flex;flex-wrap:wrap}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
"""
