package tracker

// The page styling, copied from the first version of the tracker.

const pageCSS = `
:root{color-scheme:light dark;--bg:#fff;--subtle:#f6f8fa;--border:#d0d7de;--fg:#1f2328;--muted:#656d76;
--green:#1a7f37;--green-bg:#dafbe1;--attn:#9a6700;--attn-bg:#fff8c5;--gray:#6e7781;--gray-bg:#eaeef2;
--blue:#0969da;--purple:#8250df;--header:#24292f}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--subtle:#161b22;--border:#30363d;--fg:#e6edf3;--muted:#7d8590;
--green:#3fb950;--green-bg:#12261e;--attn:#d29922;--attn-bg:#272115;--gray:#7d8590;--gray-bg:#21262d;
--blue:#4493f8;--purple:#a371f7;--header:#161b22}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.top{background:var(--header);color:#fff;padding:14px 24px;display:flex;align-items:center;gap:12px}
.top svg{fill:#fff}.top b{font-weight:600}.top span{opacity:.7}
.wrap{max-width:880px;margin:0 auto;padding:24px 16px 48px}
.repo{display:flex;align-items:center;gap:8px;font-size:20px;margin:0 0 4px;flex-wrap:wrap}
.repo .sl{color:var(--muted)}.repo a{font-weight:600}
.pill{border:1px solid var(--border);border-radius:2em;padding:0 7px;font-size:12px;font-weight:500;color:var(--muted);line-height:18px}
.sub{color:var(--muted);margin:0 0 20px}
.box{border:1px solid var(--border);border-radius:6px;margin:0 0 20px;overflow:hidden}
.box>h2{margin:0;padding:12px 16px;background:var(--subtle);border-bottom:1px solid var(--border);font-size:14px;font-weight:600}
.pad{padding:16px}
.bigpct{font-size:32px;font-weight:600;line-height:1}
.segs{display:flex;gap:4px;margin:12px 0 8px}
.seg{height:8px;flex:1;border-radius:4px;background:var(--gray-bg)}
.seg.ready{background:var(--green)}.seg.draft{background:var(--attn)}
.stats{display:flex;gap:16px;color:var(--muted);flex-wrap:wrap}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}
.row{display:flex;gap:12px;padding:12px 16px;border-top:1px solid var(--border);align-items:flex-start}
.box>.row:first-of-type{border-top:0}
.row svg{flex:none;margin-top:3px}
.row .main{flex:1;min-width:0}.row .t{font-weight:600}.row .d{color:var(--muted);font-size:12px}
.row .n{color:var(--muted);font-size:12px;margin-top:2px}
.lbl{flex:none;border-radius:2em;padding:0 10px;font-size:12px;font-weight:500;line-height:22px;border:1px solid transparent}
.lbl.ready{color:var(--green);background:var(--green-bg);border-color:var(--green)}
.lbl.draft{color:var(--attn);background:var(--attn-bg);border-color:var(--attn)}
.lbl.not{color:var(--gray);background:var(--gray-bg);border-color:var(--border)}
.task{display:flex;gap:8px;padding:6px 16px;align-items:center}
.task input{margin:0}
.state{display:inline-flex;align-items:center;gap:6px;border-radius:2em;padding:4px 12px;color:#fff;font-weight:500}
.state.open{background:#1f883d}.state.merged{background:#8250df}.state.closed{background:#cf222e}.state.none{background:var(--gray)}
code{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--gray-bg);padding:2px 6px;border-radius:6px}
.foot{color:var(--muted);font-size:12px}
`

const githubMark = `<svg height="28" viewBox="0 0 16 16" width="28" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>`

var statusIcon = map[string]string{
	"Ready":       `<svg width="16" height="16" viewBox="0 0 16 16" fill="var(--green)"><path d="M8 16A8 8 0 108 0a8 8 0 000 16zm3.78-9.72a.751.751 0 00-.018-1.042.751.751 0 00-1.042-.018L6.75 9.19 5.28 7.72a.751.751 0 00-1.042.018.751.751 0 00-.018 1.042l2 2a.75.75 0 001.06 0z"/></svg>`,
	"Draft":       `<svg width="16" height="16" viewBox="0 0 16 16" fill="var(--attn)"><path d="M8 0a8 8 0 100 16A8 8 0 008 0zM1.5 8a6.5 6.5 0 1113 0 6.5 6.5 0 01-13 0z"/><path d="M8 4a4 4 0 100 8 4 4 0 000-8z"/></svg>`,
	"Not started": `<svg width="16" height="16" viewBox="0 0 16 16" fill="var(--gray)"><path d="M8 0a8 8 0 100 16A8 8 0 008 0zM1.5 8a6.5 6.5 0 1113 0 6.5 6.5 0 01-13 0z"/></svg>`,
}
