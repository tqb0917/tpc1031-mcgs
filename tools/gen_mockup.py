# -*- coding: utf-8 -*-
"""Generate TPC1031 HMI mockup HTML and variable binding CSV."""
import csv, os, re, html, random

BASE = r'D:\McgsPro\Work'
OUT = r'C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output'

GROUPS = [
    ('overview', '总览', None, '总览', '各机组关键运行参数与通讯状态'),
    ('meter', '电表', 'imp_meter.csv', 'M', '三相电压、电流、功率与电能'),
    ('tb', '天平', 'imp_tb.csv', 'TB', '称重/天平频率与状态'),
    ('dry', '干燥', 'imp_dry.csv', 'DR', '干燥机温度与运行状态'),
    ('n2', '氮气', 'imp_n2.csv', 'N2', '氮气纯度与流量'),
    ('wz', '温控振动', 'imp_wz3.csv', 'WZ', '温度、振动、位移与加速度'),
    ('ac', '交流电', 'imp_ac.csv', 'AC', '交流电参数与配电状态'),
    ('chl', '冷水机', 'imp_chl_a.csv', 'C', '冷水机运行、温度与压缩机参数'),
]


def read_csv(name):
    if not name:
        return []
    path = os.path.join(BASE, name)
    raw = open(path, 'rb').read().decode('gbk', 'ignore')
    lines = raw.splitlines()
    rows = []
    for line in lines[5:]:
        parts = line.split(',')
        if len(parts) < 8 or not parts[1].strip():
            continue
        rows.append({
            'name': parts[1].strip(),
            'type': parts[2].strip(),
            'ch': parts[3].strip(),
            'rw': parts[4].strip(),
            'reg': parts[5].strip(),
            'dt': parts[6].strip(),
            'addr': parts[7].strip(),
        })
    return rows


def sample_value(row, i):
    n = row['name']
    dt = row['dt']
    if '浮点' in dt:
        if any(k in n for k in ('Temp', 'T', 'Purity')):
            return f'{random.uniform(20, 90):.1f}'
        if any(k in n for k in ('Ua', 'Ub', 'Uc', 'Vel', 'Acc')):
            return f'{random.uniform(0, 380):.2f}'
        return f'{random.uniform(0, 100):.2f}'
    if any(k in n for k in ('State', 'Run', 'Ctrl', 'On', 'Online', 'Alarm', 'Fault')):
        return random.choice(['0', '1', '运行', '停止'])
    return str(random.randint(0, 1000))


def esc(s):
    return html.escape(str(s))


def table_html(rows, limit=14):
    out = ['<table class="tbl"><thead><tr><th>变量名</th><th>类型</th><th>寄存器</th><th>程序地址</th><th>当前值</th><th>状态</th></tr></thead><tbody>']
    for i, r in enumerate(rows[:limit]):
        val = sample_value(r, i)
        ok = 'normal' if i % 7 else 'warn'
        out.append(f'<tr><td class="var">{esc(r["name"])}</td><td>{esc(r["dt"])}</td><td>{esc(r["reg"])}</td><td>{esc(r["addr"])}</td><td class="val">{esc(val)}</td><td><span class="dot {ok}"></span>{ "正常" if ok=="normal" else "关注"}</td></tr>')
    out.append('</tbody></table>')
    return '\n'.join(out)


def kpi(title, value, unit, tone='blue'):
    return f'<div class="kpi {tone}"><div class="kpi-t">{esc(title)}</div><div class="kpi-v">{esc(value)}<small>{esc(unit)}</small></div></div>'


def build_screen(gid, title, rows, prefix):
    if gid == 'overview':
        data = read_csv('imp_chl_a.csv')
        cards = ''.join([
            kpi('冷水机运行 / 总数', '12 / 15', '台', 'green'),
            kpi('电表总功率', '286.4', 'kW', 'blue'),
            kpi('氮气纯度', '99.92', '%', 'cyan'),
            kpi('天平在线', '14 / 15', '台', 'purple'),
            kpi('干燥温度', '78.5', '℃', 'orange'),
            kpi('通讯状态', '7 / 7', '设备', 'green'),
        ])
        body = f'''<div class="cards">{cards}</div>
        <div class="panel"><h3>关键变量一览</h3>{table_html(data, 12)}</div>
        <div class="side"><h3>系统状态</h3><ul><li>TPC1031Nt 1024×600</li><li>西门子 S7-1200 以太网</li><li>7 组设备 / 约 1800 变量</li><li>采集周期 1 s</li></ul><div class="alarm">当前无未确认报警</div></div>'''
    else:
        cards = ''.join([
            kpi(f'{prefix} 在线', f'{min(len(rows),15)}', '点', 'green'),
            kpi('正常', f'{max(1,len(rows)-3)}', '点', 'blue'),
            kpi('关注', '3', '点', 'orange'),
            kpi('通讯', 'OK', '', 'cyan'),
        ])
        body = f'''<div class="cards">{cards}</div>
        <div class="panel"><h3>{esc(title)} — 变量监控</h3>{table_html(rows, 14)}</div>
        <div class="side"><h3>操作提示</h3><ul><li>点击变量行查看趋势</li><li>双击数值可下发设定</li><li>黄色状态表示接近报警限</li></ul><div class="alarm">报警记录：0 条未确认</div></div>'''
    return f'''<section class="screen" id="{gid}">
      <header><div class="logo">TPC1031 · 离心机监控</div><div class="title">{esc(title)}</div><div class="clock">2026-12-04 14:20:30</div></header>
      <div class="content">{body}</div>
      <footer><span>设备：7 组西门子 S7-1200</span><span>分辨率 1024×600</span><span>MCGS Pro 3.3.6</span></footer>
    </section>'''


def main():
    os.makedirs(OUT, exist_ok=True)
    random.seed(7)
    data = {}
    for gid, title, csvname, prefix, _ in GROUPS:
        data[gid] = (title, read_csv(csvname), prefix)
    screens = '\n'.join(build_screen(gid, *data[gid]) for gid, _, _, _, _ in GROUPS)
    nav = '\n'.join(f'<button onclick="show(\'{gid}\')">{esc(title)}</button>' for gid, title, _, _, _ in GROUPS)
    html_doc = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>TPC1031 离心机监控画面方案</title>
<style>
*{{box-sizing:border-box;font-family:"Microsoft YaHei",sans-serif}}
body{{background:#eef2f7;margin:0;padding:20px;color:#1f2937}}
.wrap{{max-width:1080px;margin:0 auto}}
.tabs{{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px}}
.tabs button{{border:1px solid #cbd5e1;background:#fff;color:#334155;padding:8px 14px;border-radius:6px;cursor:pointer}}
.tabs button:hover{{background:#2563eb;color:#fff;border-color:#2563eb}}
.screen{{width:1024px;height:600px;background:#f8fafc;margin:0 auto;border:2px solid #94a3b8;border-radius:8px;overflow:hidden;display:none;box-shadow:0 8px 24px rgba(15,23,42,.12)}}
.screen.active{{display:block}}
header{{height:52px;background:linear-gradient(90deg,#1e3a8a,#2563eb);color:#fff;display:flex;align-items:center;padding:0 18px;justify-content:space-between}}
.logo{{font-size:14px;opacity:.9}} .title{{font-size:22px;font-weight:700;letter-spacing:2px}} .clock{{font-size:13px;opacity:.9}}
.content{{height:500px;padding:14px;display:grid;grid-template-columns:1fr 240px;grid-template-rows:auto 1fr;gap:12px}}
.cards{{grid-column:1/3;display:flex;gap:10px}}
.kpi{{flex:1;background:#fff;border-radius:8px;padding:10px 14px;border-left:5px solid #3b82f6}}
.kpi.green{{border-color:#16a34a}} .kpi.cyan{{border-color:#0891b2}} .kpi.orange{{border-color:#f59e0b}} .kpi.purple{{border-color:#7c3aed}}
.kpi-t{{font-size:12px;color:#64748b}} .kpi-v{{font-size:24px;font-weight:700;margin-top:4px}} .kpi-v small{{font-size:12px;margin-left:4px;color:#64748b}}
.panel{{background:#fff;border-radius:8px;padding:10px 12px;overflow:hidden}}
.panel h3,.side h3{{margin:0 0 8px;font-size:14px;color:#0f172a}}
.side{{background:#fff;border-radius:8px;padding:10px 12px;font-size:13px}}
.side ul{{padding-left:18px;margin:4px 0}} .side li{{margin:5px 0;color:#475569}}
.alarm{{margin-top:14px;background:#dcfce7;color:#166534;padding:8px;border-radius:6px}}
.tbl{{width:100%;border-collapse:collapse;font-size:12px}}
.tbl th{{background:#e2e8f0;text-align:left;padding:5px 6px;color:#334155}}
.tbl td{{border-bottom:1px solid #eef2f7;padding:4px 6px}}
.tbl .var{{color:#1d4ed8;font-family:Consolas,monospace}} .tbl .val{{font-weight:700;color:#0f172a}}
.dot{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px}} .dot.normal{{background:#22c55e}} .dot.warn{{background:#f59e0b}}
footer{{height:34px;background:#e2e8f0;display:flex;align-items:center;justify-content:space-between;padding:0 18px;font-size:12px;color:#475569}}
</style></head><body><div class="wrap"><h2>MCGS TPC1031 画面方案（1024×600）</h2>
<div class="tabs">{nav}</div>{screens}</div>
<script>function show(id){{document.querySelectorAll('.screen').forEach(s=>s.classList.remove('active'));document.getElementById(id).classList.add('active')}}show('overview')</script>
</body></html>'''
    hp = os.path.join(OUT, 'TPC1031_离心机监控_画面方案.html')
    open(hp, 'w', encoding='utf-8').write(html_doc)
    # binding csv
    cp = os.path.join(OUT, '变量绑定表.csv')
    with open(cp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['画面', '控件类型', '控件名称', '变量名', '数据类型', '寄存器', '程序地址', '读写', '备注'])
        for gid, title, csvname, prefix, desc in GROUPS:
            if not csvname:
                continue
            for r in data[gid][1]:
                w.writerow([title, '数值显示(显示输出)', r['name'], r['name'], r['dt'], r['reg'], r['addr'], r['rw'], desc])
    print(hp, cp)


if __name__ == '__main__':
    main()
