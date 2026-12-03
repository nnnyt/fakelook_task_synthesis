"""Builds docs/pipeline_page.html: the whole pipeline on one page, stage by stage, with every
skill, prompt and program the stages use, read from the files of this repository.

    python3 docs/build_page.py
"""
import html, json, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from synth import config, trial as trial_mod, world as world_mod  # noqa: E402

RUN = config.run_name()
E = html.escape


def read(rel):
    return (REPO / rel).read_text()


def source(rel, title=None, open_=False):
    """A file of the repository, in full, in a block that opens and closes."""
    text = read(rel)
    n = text.count("\n") + 1
    return (f'<details class="src"{" open" if open_ else ""}><summary><span class="st">{E(title or rel)}</span>'
            f'<span class="sm">完整 · {n} 行 · {len(text):,} 字符 · <code>{E(rel)}</code></span></summary>'
            f'<pre><code>{E(text)}</code></pre></details>')


def text_block(title, text, meta=""):
    return (f'<details class="src"><summary><span class="st">{E(title)}</span><span class="sm">{E(meta)}</span></summary>'
            f'<pre><code>{E(text)}</code></pre></details>')


def code(text):
    return f'<pre class="plain"><code>{E(text)}</code></pre>'


def table(head, rows, cls=""):
    out = [f'<div class="tw"><table class="{cls}"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"]
    for r in rows:
        out.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(out) + "</tbody></table></div>"


def io(rows):
    return table(["项目", "内容"], rows, "io")


def excerpt(rel, limit=2600):
    p = REPO / rel
    if not p.exists():
        return ""
    t = p.read_text()
    return text_block(f"本轮真实产出示例：{rel}", t if len(t) <= limit else t[:limit] + f"\n… （此处截断，全文 {len(t):,} 字符）", "批次 " + RUN)


def first(pattern):
    hits = sorted(REPO.glob(pattern))
    return str(hits[0].relative_to(REPO)) if hits else None


def launch(line):
    return f'<div class="launch"><span>启动语（发给全新 Agent 的全部内容）</span><code>{E(line)}</code></div>'


# ---------------------------------------------------------------------------- run results
def results():
    specs = [json.loads(p.read_text()) for p in sorted(config.tasks_dir().glob("*/spec.json"))]
    worlds = [json.loads(p.read_text()) for p in sorted(config.worlds_dir().glob("*/world.json"))]
    rows, counts = [], {}
    for s in specs:
        tdir = config.tasks_dir() / s["id"]
        if (tdir / "reject.json").exists():
            state, cls = "写任务阶段拒收", "bad"
        elif (tdir / "accept.json").exists() and json.loads((tdir / "accept.json").read_text()).get("accepted"):
            state, cls = "通过验收", "ok"
        else:
            state, cls = "未通过验收", "bad"
        counts[state] = counts.get(state, 0) + 1
        inst = (tdir / "instruction.md").read_text().strip() if (tdir / "instruction.md").exists() else ""
        rows.append([f"<code>{s['id']}</code>", "<br>".join(f"{E(x['function'])}<br><span class='dim'>对 {E(x['kind'])}</span>" for x in s["work"]), str(s["k"]),
                     "有" if s["hint"] == "as_usual" else "无",
                     "<br>".join(f"{E(c['rule'])} <span class='dim'>({c['kind']}, {c['scope']})</span>" for c in s["conventions"]),
                     f'<span class="pill {cls}">{state}</span>', E(inst)])
    wrows = []
    for w in worlds:
        wdir = config.worlds_dir() / w["id"]
        state = "拒收" if (wdir / "reject.json").exists() else "通过" if world_mod.checked(w["id"]) else "未通过"
        kinds = json.loads((wdir / "evidence.json").read_text()).get("kinds", []) if (wdir / "evidence.json").exists() else []
        wrows.append([f"<code>{w['id']}</code>", E(w["team"]), state,
                      "<br>".join(f"{E(c['rule'])} = <b>{E(c['value'])}</b> <span class='dim'>({c['area']}, {c['kind']}, {c['scope']})</span>" for c in w["conventions"]),
                      "<br>".join(f"{E(k['name'])} <span class='dim'>({len(k['conventions'])} 条)</span>" for k in kinds)])
    return wrows, rows, counts


def main():
    meta = json.loads((config.run_dir() / "run.json").read_text())
    RSET = meta["rules"]
    wrows, trows, counts = results()
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    rule_files = sorted((REPO / "rules" / RSET).glob("*.json"))
    rules = [json.loads(p.read_text()) for p in rule_files]
    by_area, by_kind = {}, {}
    for r in rules:
        by_area[r["area"]] = by_area.get(r["area"], 0) + 1
        by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
    areas = sorted(p.stem for p in config.CATALOG.glob("*.json"))
    done = [p.parent for p in sorted(config.tasks_dir().glob("*/accept.json")) if json.loads(p.read_text()).get("accepted")]
    ex_task = str(done[0].relative_to(REPO)) if done else None
    ex_world = f"runs/{RUN}/worlds/" + (json.loads((done[0] / "spec.json").read_text())["world"] if done else "w01")
    proc = next((p for p in rule_files if json.loads(p.read_text())["kind"] == "process"), rule_files[0] if rule_files else None)
    S = []
    add = S.append

    add(f"""<header class="top"><p class="eyebrow">Task synthesis · Fakelook 原型</p>
<h1>隐式惯例任务合成管线：逐阶段说明</h1>
<p class="lede">这条管线把一个办公环境（Fakelook：邮件、日历、联系人、待办、团队频道、文件，93 个 MCP 工具）变成一批训练任务。任务里用户只说业务目标，公司的做法只留在历史数据里，Agent 要自己用工具查出来并照做。本页按运行顺序列出每个阶段的输入、输出、由谁执行，以及它用到的全部 skill、prompt 和程序原文。</p>
<p class="prov">内容由 <code>docs/build_page.py</code> 从仓库文件生成，对应提交 <code>{commit}</code>；示例和结果来自批次 <code>{RUN}</code>、规则集 <code>{RSET}</code>。skill 和程序都是原文，没有删节。</p>
<div class="ctl"><button id="openall" type="button">全部展开</button><button id="closeall" type="button">全部收起</button><span>灰底的块点一下展开，再点一下收起。</span></div></header>""")

    toc = [("s1", "1. 总览"), ("s2", "2. 术语"), ("s3", "3. 文件位置"), ("s4", "4. 环境说明页与程序"), ("s5", "5. 编排规则"),
           ("s6", "6. 阶段 1：探索环境"), ("s7", "7. 阶段 2：提出惯例"), ("s8", "8. 阶段 3：采样世界（程序）"), ("s9", "9. 阶段 4：写世界"),
           ("s10", "10. 阶段 5：排任务（程序）"), ("s11", "11. 阶段 6：写任务"), ("s12", "12. 阶段 7：验收（程序）"), ("s13", "13. 试做（测量工具）"),
           ("s14", "14. 本轮结果"), ("s15", "15. 从头跑一遍"), ("s16", "16. 关键规则")]
    add('<nav class="toc" aria-label="目录">' + "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in toc) + "</nav>")

    # 1
    add('<section id="s1"><h2>1. 总览：这条管线做什么</h2>')
    add('<p>要生成的任务长这样：Deborah 对助理说"Donna 昨天的邮件让我约下周的 Engineering Sync，安排一下"。请求里没有说"团队例会从整点过 5 分开始""建完会要在团队频道里说一声"。这些做法只体现在以前的会议和消息里。做对业务目标但没照惯例做，只能拿部分分。</p>')
    add('<p>管线里没有手写的内容清单：环境能做什么来自阶段 1 的实验，惯例来自阶段 2，任务情境来自阶段 6。生成哪些功能区、哪类惯例、什么难度，由采样命令的参数决定。</p>')
    add(table(["步骤", "做什么", "谁来做", "输入", "输出", "由什么检查"], [
        ["1 探索环境", "用实验弄清一个功能区：哪些参数能承载惯例、读取要付出什么、账号够得着什么、事项怎么存；并写出把历史事项写进数据库的配方", "Agent，每个功能区一个", "环境的 MCP 工具和数据库", "<code>catalog/&lt;area&gt;.json</code>、<code>recipes/&lt;area&gt;.py</code>", "<code>synth.catalog check</code>（含在真实实例上试每个配方）"],
        ["2 提出惯例", "针对一个功能区自由提出规则：某类事项总是怎么做，每条至少两个取值", "Agent，每个功能区一个", "该功能区的目录", "<code>rules/&lt;set&gt;/&lt;rule&gt;.json</code>", "<code>synth.rules check</code>"],
        ["3 采样世界", "随机抽团队、惯例条数、规则、作用域、取值", "程序", "规则集 + 参数", "<code>world.json</code>", "无（给定种子可复现）"],
        ["4 写世界", "定出世界里具体的事项种类，把先例写进数据库副本，写出解题模型会用的几种查法", "Agent，每个世界一个", "<code>world.json</code>、目录、配方", "<code>patch.py</code>、<code>evidence.json</code>", "<code>synth.world check</code>（通过 MCP 工具跑探针）"],
        ["5 排任务", "从写好的世界里的（事项种类，功能）组合中随机抽任务；k 由覆盖关系算出", "程序", "<code>evidence.json</code> + 参数", "<code>spec.json</code>", "无"],
        ["6 写任务", "设计情境；写请求、所需数据、评分代码、发现路径、参考解和错误解", "Agent，每道任务一个", "<code>spec.json</code>、世界", "每道任务 5 个文件", "<code>synth.accept</code>"],
        ["7 验收", "不用解题模型，判定任务是否自洽、证据是否从题面出发读得到", "程序（编排方亲自跑）", "任务文件", "<code>accept.json</code>", ""],
    ]))
    add('<p>步骤 1、2 描述环境，做一次即可：环境和工具不变，它们的产出就不变。一次生成从步骤 3 开始。</p>')
    add('<p>编排方（人或一个 Agent）自己不做任何阶段的工作：它只启动程序、给每个阶段派一个全新的 Agent、亲自重跑检查。它不得手改任何阶段的产出；产出不够好就改该阶段的 skill 或检查程序，然后从零重跑该阶段。</p></section>')

    # 2
    add('<section id="s2"><h2>2. 术语</h2>')
    add(table(["术语", "含义", "例子"], [
        ["惯例 / 规则", "某类事项总是同一种做法，没人写下来。规则是惯例的类型，带至少两个取值", "团队例会从整点过 5 分（或过 10 分）开始"],
        ["规则种类", "取值类：工作本身的某个参数总是某个值。流程类：做完总要跟一个第二步。条件类：只在看得见的条件下成立", "有团队外的人参会时，重要性标为高"],
        ["适用对象", "规则用文字说明它管哪类事项、不管哪类", "团队的例会；不含一对一和客户会议"],
        ["功能", "阶段 1 目录里的一件工作（一个或几个写工具）。规则的 <code>functions</code> 列出哪些工作会让它悬而未决", "schedule_meeting"],
        ["作用域", "谁这么做：某个团队（team）、每个团队（company）、登录用户本人（user）", ""],
        ["规则集", "一次阶段 2 产出的一组规则，按版本存放在 <code>rules/&lt;set&gt;/</code>", f"<code>rules/{RSET}/</code>"],
        ["世界", "基础数据库 + 一组惯例的历史。一个世界上挂多道任务，历史只写一次", "Sales 团队 + 4 条惯例"],
        ["事项种类", "世界里具体的、反复发生的事项，由写世界的 Agent 定，并标明被哪些惯例覆盖", "Sales Pipeline Review"],
        ["k", "一道任务需要遵守的惯例条数：覆盖它的事项种类、且把它的功能列在 <code>functions</code> 里的全部惯例，全部计分", "k = 1、2、3"],
        ["配方", "阶段 1 写的函数：把一条历史事项按应用自己的存法写进数据库，并经实测能被工具读到", "<code>w.calendar.add_event(...)</code>"],
        ["先例", "历史里体现某条惯例的一条记录", "一场以前的 Sales Pipeline Review"],
        ["探针 / 查法", "解题模型可能用的一种读取方式（一次或几次读工具调用）加上对结果的断言。结果超过 10 万字符按模型实际看到的那样截断", "列出最近一周的日历；列出最近两个月的日历"],
        ["线索", "让模型有理由走到证据所在处的东西。流程类惯例必须有", "往期会议描述末行写着在哪个频道通知过"],
        ["发现路径", "从题面出发的读操作序列；每个参数必须出自题面或之前的返回", "搜请求人的邮件 → 打开 → 列出上周日历"],
        ["叶子", "评分的一项：core（业务目标）、每条惯例一项、nothing_else（没有不该有的改动）", ""],
    ]))
    add("</section>")

    # 3
    add('<section id="s3"><h2>3. 文件位置</h2>')
    add(code("""stages/                    每个 Agent 阶段的 skill（Agent 读的全部说明）
  0-orchestrate.md         编排规则
  1-explore-env.md         阶段 1
  2-propose-rules.md       阶段 2
  4-write-world.md         阶段 4
  6-write-task.md          阶段 6
ENVIRONMENT.md             每个阶段 Agent 先读的环境说明页（只讲怎么操作环境，不含任何功能区的知识）
synth/                     程序（只用 Python 标准库）
  env.py  mcp.py  dbdiff.py        实例、工具调用、数据库差异
  catalog.py  rules.py             阶段 1、2 的检查
  sample.py                        阶段 3、5
  world.py                         通用的世界构建层、配方加载、世界检查
  grade.py  accept.py              评分（运行任务的 verify.py）与验收
  trial.py                         试做（测量工具，不是阶段）
envs/fakelook/             阶段 1 的产出
  areas.json               工具名到功能区的映射（环境配置）
  catalog/<area>.json      功能目录
  catalog.md               合并后的摘要
  recipes/<area>.py        配方
rules/<set>/               阶段 2 的产出：规则集，按版本
runs/<批次>/               一次生成的全部产出
  run.json                 规则集及哈希、采样命令与参数
  worlds/<世界>/           world.json  patch.py  evidence.json  check.json
  tasks/<任务>/            spec.json  instruction.md  setup.py  verify.py  solutions.json  notes.md  accept.json
  report.md                本批次运行报告
runs/CURRENT               程序当前操作的批次名"""))
    add("</section>")

    # 4
    add('<section id="s4"><h2>4. 环境说明页与程序</h2>')
    add('<p>每个阶段的 Agent 第一步都读 <code>ENVIRONMENT.md</code>：如何启动实例、调用工具、读数据库、构建世界、评分。它不含任何功能区的知识；那些由阶段 1 实验得出，写在功能目录里。</p>')
    add(source("ENVIRONMENT.md", "环境说明页"))
    add(table(["命令", "作用"], [
        ["<code>python3 -m synth.env up/down/list</code>", "启动、停止隔离实例；<code>--seed</code> 从一个构建好的世界启动"],
        ["<code>python3 -m synth.mcp tools/show/call</code>", "实例的工具；<code>call --diff</code> 打印这次调用改了哪些数据库行，并总是打印返回的大小"],
        ["<code>python3 -m synth.catalog check/merge</code>", "检查一个功能区的目录，并在真实实例上试它的每个配方；合并成 <code>catalog.md</code>"],
        ["<code>python3 -m synth.rules check/list --set &lt;set&gt;</code>", "对照功能目录检查一个规则集"],
        ["<code>python3 -m synth.sample start/worlds/tasks/status</code>", "开一个批次；采样世界；为写好的世界排任务；显示状态"],
        ["<code>python3 -m synth.world recipes/build/check</code>", "列出配方；把世界的 patch 应用到基础库副本；按解题模型看到的样子跑证据探针"],
        ["<code>python3 -m synth.grade</code>", "用任务的 <code>verify.py</code> 对前后两份数据库快照评分"],
        ["<code>python3 -m synth.accept --task &lt;t&gt;</code>", "不用解题模型判定一道任务是否可接受"],
        ["<code>python3 -m synth.trial start/tool/finish</code>", "让一个模型实际做一道题并归因；测量工具"],
    ]))
    add(source("synth/env.py", "程序原文：实例"))
    add(source("synth/mcp.py", "程序原文：工具调用"))
    add(source("synth/dbdiff.py", "程序原文：数据库差异"))
    add(source("synth/config.py", "程序原文：路径与环境常量"))
    add("</section>")

    # 5
    add('<section id="s5"><h2>5. 编排规则</h2>')
    add('<p><strong>目的</strong>：规定编排方能做什么、不能做什么。核心两条：不手改阶段产出；产出不够好就修阶段本身，再从零重跑。</p>')
    add(source("stages/0-orchestrate.md", "Skill 原文：编排"))
    add("</section>")

    # 6
    add('<section id="s6"><h2>6. 阶段 1：探索环境</h2>')
    add('<p><strong>目的</strong>：后面的阶段要知道一个功能区的四件事，而工具说明里一件都没有：哪些参数能承载惯例（可写、可读回、数据库里有列）；读取要付出什么（按什么找、什么顺序、多大、哪些字段不返回）；历史怎么写进去（事项怎么存）；应用自己会写什么（评分时要忽略）。全部靠实验。</p>')
    add('<p><strong>配方</strong>：对功能区里每种对象，Agent 写一个函数，把一条历史事项按应用自己的存法写进数据库。检查程序会实测：用配方的示例参数写入基础库副本，启动实例，调用目录里指定的读工具，确认这条事项被返回。于是通用的 <code>world.py</code> 不需要懂任何功能区；新功能区跑一遍本阶段即可被后面使用。</p>')
    add(f'<p><strong>谁来做</strong>：每个功能区一个 Agent，并行，各自启动实例。本环境已探索全部功能区：{"、".join(areas)}。环境不变，这一步的产出不变。</p>')
    add(io([["输入参数", "<code>area</code>（功能区）、<code>name</code>（实例名）、<code>max_calls</code>（调用上限，默认 120）"],
            ["读", "<code>ENVIRONMENT.md</code>；实例的工具列表和工具说明；基础数据库"],
            ["写", "<code>envs/fakelook/catalog/&lt;area&gt;.json</code>、<code>envs/fakelook/recipes/&lt;area&gt;.py</code>"],
            ["检查", "<code>python3 -m synth.catalog check</code>：每个工具都被归类；每个参数有状态，verified 的有读回工具和数据库列；每个读工具有读取成本和顺序；写明账号够得着什么；每种对象有配方（或说明为什么没有），配方在真实实例上试过；每个读工具带 <code>--diff</code> 调用过，读取引起的改动都列进 <code>ignore</code>"],
            ["回复", "功能数、各状态的参数数、读取成本、配方及其可见条件、<code>ignore</code> 列表、意外行为"]]))
    add(launch("Read stages/1-explore-env.md and follow it with area=calendar name=explore-calendar."))
    add(source("stages/1-explore-env.md", "Skill 原文：探索环境"))
    add(source("synth/catalog.py", "程序原文：目录检查（含配方实测）与合并"))
    for a in areas:
        if (config.RECIPES / f"{a}.py").exists():
            add(source(f"envs/fakelook/recipes/{a}.py", f"本环境产出：{a} 的配方"))
    if (config.ENV_DIR / "catalog.md").exists():
        add(source("envs/fakelook/catalog.md", "本环境产出：合并后的功能目录（各功能区的完整 JSON 在 envs/fakelook/catalog/）"))
    add("</section>")

    # 7
    add('<section id="s7"><h2>7. 阶段 2：提出惯例</h2>')
    add('<p><strong>目的</strong>：为一个功能区提出规则。没有任务类别或事项类别的清单给它：Agent 读本功能区的完整目录（参数状态、现有数据分布、读取成本、访问范围、存储方式），自己想这个功能区里人们做什么工作、公司可能对什么有固定做法。</p>')
    add('<p>规则归属它的触发工作所在的功能区（<code>functions</code> 必须是本功能区的功能；流程类的第二步可以在别的功能区），所以各功能区的 Agent 并行而不重复。</p>')
    add('<p><strong>谁来做</strong>：每个功能区一个 Agent。</p>')
    add(io([["输入参数", "<code>area</code>、<code>set</code>（规则集名）、<code>n</code>（写几条）"],
            ["读", "<code>envs/fakelook/catalog/&lt;area&gt;.json</code>（完整）；<code>envs/fakelook/catalog.md</code>（其他功能区，供流程类的第二步参考）；规则集里已有的规则"],
            ["写", "<code>rules/&lt;set&gt;/&lt;rule&gt;.json</code>"],
            ["检查", "<code>python3 -m synth.rules check --set &lt;set&gt;</code>：功能属于本功能区且参数在目录里是 verified；写明适用对象；至少两个取值，每个有判定条件和泄露模式；流程类有第二步，条件类有条件；作用域合法"],
            ["回复", "写了哪些规则、各自的种类和取值、放弃了哪些想法及原因"]]))
    add(launch(f"Read stages/2-propose-rules.md and follow it with area=calendar set={RSET} n=6."))
    add(source("stages/2-propose-rules.md", "Skill 原文：提出惯例"))
    add(source("synth/rules.py", "程序原文：规则检查"))
    add(f'<p>规则集 <code>{RSET}</code>：{len(rules)} 条。按功能区：' + "，".join(f"{k} {v}" for k, v in sorted(by_area.items())) + "；按种类：" + "，".join(f"{k} {v}" for k, v in sorted(by_kind.items())) + "。</p>")
    add(table(["规则", "功能区", "种类", "作用域", "说的是什么", "取值"], [[f"<code>{E(r['id'])}</code>", E(r["area"]), E(r["kind"]), E(", ".join(r["scopes"])), E(r["statement"]), E("；".join(v["id"] for v in r["values"]))] for r in rules], "wide"))
    for p in rule_files:
        add(source(str(p.relative_to(REPO)), f"规则原文：{p.stem}"))
    add("</section>")

    # 8
    add('<section id="s8"><h2>8. 阶段 3：采样世界（程序）</h2>')
    add('<p><strong>目的</strong>：决定生成哪些世界。没有 Agent，是程序；给定随机种子结果可复现。<strong>全部随机抽取，参数只收窄抽取范围。</strong></p>')
    add('<p><strong>它怎么采样</strong>，对每个世界：</p><ol>'
        '<li><strong>团队</strong>：从基础数据库 <code>teams</code> 表的全部团队里随机取一个；<code>--teams</code> 可限定候选。</li>'
        '<li><strong>惯例条数</strong>：在 <code>--conventions</code>（如 <code>2-5</code>）范围内随机取。</li>'
        '<li><strong>规则</strong>：候选是通过 <code>--areas</code>（功能区）、<code>--kinds</code>（规则种类）、<code>--only</code>（指定规则）过滤、且该团队能用的规则（规则声明了 <code>teams</code> 时团队要在其中）。逐条随机抽取；与已选规则决定同一件事（同一功能的同一参数，或同一个第二步）的规则不再入选。</li>'
        '<li><strong>相遇概率</strong>：每次抽取，以 <code>--cohesion</code>（默认 0.6）的概率只从"与已选规则共享某个功能"的规则里抽，否则从全部候选里抽。没有它，几条惯例很少落在同一件工作上，任务几乎都是 k=1。</li>'
        '<li><strong>作用域和取值</strong>：每条规则随机取它允许的一个作用域，再从允许该作用域的取值里随机取一个。</li>'
        '<li><strong>记录</strong>：<code>run.json</code> 记下规则集、每条规则的哈希、命令参数和提交号。</li></ol>')
    add('<p>没有按类别定配额，也没有成对的世界。同一条规则取不同值的世界，在多次采样里自然出现。题面泄露检查用的是规则<strong>全部取值</strong>的模式，写进每条惯例的 <code>leak</code>。</p>')
    add(io([["输入", f"<code>rules/{RSET}/*.json</code>；基础数据库的团队表；命令参数"],
            ["写", "<code>runs/&lt;批次&gt;/worlds/&lt;w&gt;/world.json</code>、<code>run.json</code>"],
            ["命令", f"<code>python3 -m synth.sample start --run {RUN} --rules {RSET}</code>，然后 <code>python3 -m synth.sample worlds --n 3 --conventions 2-5 --seed 0</code>"]]))
    add(text_block("本批次实际执行的采样命令（run.json）", json.dumps(meta["samples"], indent=1, ensure_ascii=False), "批次 " + RUN))
    add(source("synth/sample.py", "程序原文：采样世界与排任务"))
    add(excerpt(f"{ex_world}/world.json", 4000))
    add("</section>")

    # 9
    add('<section id="s9"><h2>9. 阶段 4：写世界</h2>')
    add('<p><strong>目的</strong>：把一组惯例变成数据库里的历史。Agent 先定出这个世界里具体的事项种类，并判断每个种类被哪些惯例覆盖（语义判断），再写先例和探针。</p>')
    add('<p>skill 反复问的只有一个问题：<em>去查的模型看得到吗？</em>这与用哪个解题模型无关，是世界本身的性质：先例必须放在各种合理查法都会返回、且不被截断的位置。它由检查程序通过 MCP 工具在真实实例上验证。</p>')
    add('<p><strong>谁来做</strong>：每个世界一个 Agent，可并行；会启动实例。</p>')
    add(io([["输入参数", "<code>world</code>（如 <code>w03</code>）"],
            ["读", "<code>ENVIRONMENT.md</code>；<code>world.json</code>；规则集里对应的规则；<code>catalog.md</code>（读取成本、顺序、访问范围、存储方式）；配方列表；基础数据库"],
            ["写", "<code>patch.py</code>（用通用行操作和配方在基础库副本上写历史）和 <code>evidence.json</code>（事项种类及其覆盖关系、绑定、每条惯例的几种查法）；做不到时写 <code>reject.json</code>"],
            ["检查", "<code>python3 -m synth.world check</code>：构建世界、启动实例、逐条跑探针。结果超过 10 万字符时按模型看到的那样截断再判。每条惯例至少两种查法；用日期范围的工具必须有一次查最近一周、一次查最近两个月；每种查法至少看到 3 条先例且全部一致；团队作用域要有对照探针，条件类要有反面探针；每条惯例至少覆盖一个事项种类"],
            ["回复", "事项种类及覆盖关系、每条惯例由哪些记录承载、模型怎么找到、流程类惯例的线索、绑定"]]))
    add(launch("Read stages/4-write-world.md and follow it with world=w03."))
    add(source("stages/4-write-world.md", "Skill 原文：写世界"))
    add(excerpt(f"{ex_world}/patch.py", 6000))
    add(excerpt(f"{ex_world}/evidence.json", 6000))
    add(source("synth/world.py", "程序原文：通用世界层、配方加载、世界检查"))
    add("</section>")

    # 10
    add('<section id="s10"><h2>10. 阶段 5：排任务（程序）</h2>')
    add('<p><strong>目的</strong>：为每个通过检查的世界决定出哪些任务。它排在写世界之后，因为只有这时才知道世界里有哪些事项种类、各被哪些惯例覆盖（<code>evidence.json</code> 的 <code>kinds</code>）。</p>')
    add('<p><strong>它怎么排</strong>：</p><ol>'
        '<li><strong>候选</strong>：一件工作 = 对一个事项种类做一个功能。对每个种类，取覆盖它的惯例的 <code>functions</code> 的并集；每个（种类，功能）组合需要的惯例 = 覆盖该种类且列出该功能的全部惯例，k 是其条数。k 在 <code>--k</code> 范围内的组合是候选。</li>'
        '<li><strong>抽取</strong>：把候选随机排列，依次取；全部用过一遍才会重复。重复的拿到下一个 <code>variant</code> 编号，写任务的 Agent 据此写成不同情境。</li>'
        '<li><strong>合并</strong>：以 <code>--compound</code>（默认 0.2）的概率，再随机取一件别的种类的工作并入同一个请求，惯例取并集。</li>'
        '<li><strong>提示</strong>：以 <code>--hint-rate</code>（默认 0.5）的概率，题面带一句"照常"。</li></ol>')
    add('<p>任务规格里只有"做什么工作、悬着哪些惯例"，没有情境。情境由写任务的 Agent 设计。</p>')
    add(io([["输入", "已通过检查的世界的 <code>world.json</code> 和 <code>evidence.json</code>；功能目录（查功能对应的工具）；命令参数"],
            ["写", "<code>runs/&lt;批次&gt;/tasks/&lt;t&gt;/spec.json</code>"],
            ["命令", "<code>python3 -m synth.sample tasks --per-world 4 --seed 0</code>"]]))
    if ex_task:
        add(excerpt(f"{ex_task}/spec.json", 5000))
    add("</section>")

    # 11
    add('<section id="s11"><h2>11. 阶段 6：写任务</h2>')
    add('<p><strong>目的</strong>：在一个写好的世界上写一道任务。Agent 拿到的是工作和惯例，自己设计情境：谁提出、为什么、有什么让业务目标不是一步就能完成的复杂之处。</p>')
    add('<p><strong>任务必须只凭工具就能解</strong>：业务目标和每条惯例需要的一切，都要能从题面出发、沿着助理有理由走的步骤、在不被截断的结果里读到。Agent 把这条读取路线写成发现路径，由验收程序实际执行来证明。这不取决于解题模型有多强。</p>')
    add('<p><strong>评分是代码</strong>：<code>verify.py</code> 里一个函数，读前后两份数据库快照，返回业务目标的各项检查、每条惯例是否遵守、不该有的改动。</p>')
    add('<p><strong>谁来做</strong>：每道任务一个 Agent，可并行；会启动实例并多次跑验收。</p>')
    add(io([["输入参数", "<code>task</code>（如 <code>w03-t2</code>）"],
            ["读", "<code>ENVIRONMENT.md</code>；<code>spec.json</code>；世界的 <code>world.json</code>、<code>patch.py</code>、<code>evidence.json</code>；<code>catalog.md</code>"],
            ["写", "<code>instruction.md</code>（一到三句话）、<code>setup.py</code>（请求邮件等本题所需数据）、<code>verify.py</code>（评分代码）、<code>solutions.json</code>（发现路径、参考解、错误解）、<code>notes.md</code>；没有公平的题可出时写 <code>reject.json</code>"],
            ["检查", "<code>python3 -m synth.accept</code>，见下一节"],
            ["回复", "是否通过、题面、评分的各项检查、线索、疑点"]]))
    add(launch("Read stages/6-write-task.md and follow it with task=w03-t2."))
    add(source("stages/6-write-task.md", "Skill 原文：写任务"))
    if ex_task:
        for f in ("instruction.md", "setup.py", "verify.py", "solutions.json", "notes.md"):
            add(excerpt(f"{ex_task}/{f}", 6000))
    add("</section>")

    # 12
    add('<section id="s12"><h2>12. 阶段 7：验收（程序）</h2>')
    add('<p><strong>目的</strong>：不用解题模型，判定一道写好的任务是否自洽、证据是否读得到。每个解都在全新实例上通过解题模型用的同一套工具真实执行，再由任务的 <code>verify.py</code> 对前后两份数据库快照评分。</p>')
    add(table(["检查", "防的是什么"], [
        ["文件齐全；<code>verify.py</code> 评的惯例与规格完全一致", "漏判或多判"],
        ["题面不匹配任何 <code>leak</code> 正则（规则全部取值的模式）", "把惯例说出来，或暗示某个取值"],
        ["所在世界通过了世界检查，且之后文件没变", "先例不存在或读不到"],
        ["发现路径：每个参数出自题面或之前的返回；结果按 10 万字符截断后，每条惯例至少看到 3 条先例且没有反例", "证据只有知道答案的人才找得到"],
        ["不操作得 0 分", "白送分"],
        ["参考解得 1.0", "任务做不成，或评分代码写错"],
        ["<code>naive</code> 解（完成业务目标、不看先例）通过 core、丢掉全部惯例叶子", "不看先例也能对"],
        ["每条惯例有一个只丢该叶子的错误解", "叶子互相牵连"],
    ]))
    add('<p><strong>得分</strong>：core 任一项不过得 0 分；否则是 core、各惯例叶子、nothing_else 的平均。<code>success</code> 表示全部通过。<code>s.changes</code> 已去掉应用自己写的东西（各功能区目录的 <code>ignore</code>）。</p>')
    add(source("synth/accept.py", "程序原文：验收"))
    add(source("synth/grade.py", "程序原文：评分（运行 verify.py）"))
    add("</section>")

    # 13
    add('<section id="s13"><h2>13. 试做（测量工具，不是阶段）</h2>')
    add('<p>让一个模型实际做一道题并评分。<strong>它不决定任务的去留</strong>：任务是否"做得出来"由探针和发现路径机械验证，不由某个模型做没做对来判断，否则留下的题对那个模型就没有训练价值。试做用来测量模型，以及发现评分代码过严之类机械检查看不到的问题。</p>')
    add(io([["输入", "<code>python3 -m synth.trial start --task &lt;t&gt; --name &lt;实例&gt;</code> 打印的 prompt，原样作为解题 Agent 的全部输入"],
            ["Agent 能用的", "只有一条命令：<code>python3 -m synth.trial tool &lt;实例&gt; list|show|call</code>。单次工具返回截断在 100,000 字符"],
            ["之后", "<code>python3 -m synth.trial finish --task &lt;t&gt; --name &lt;实例&gt; --label &lt;模型&gt;</code>：评分，保存调用记录"],
            ["归因", "对每片丢掉的惯例叶子，把世界的探针套到这个 Agent 自己拿到的返回上，数出它实际看到几条先例：一条没看到 / 看到一两条 / 看到三条以上却没照做；另记存放先例的工具是否有返回被截断"]]))
    add(text_block("Prompt 原文：解题 Agent", trial_mod.PROMPT.format(tool="python3 -m synth.trial tool <instance>", repo="<repository>", instruction="<instruction.md 的内容>"), "出自 synth/trial.py"))
    add(source("synth/trial.py", "程序原文：试做与归因"))
    add("</section>")

    # 14
    add(f'<section id="s14"><h2>14. 本轮结果（批次 {RUN}）</h2>')
    add("<p>任务状态：" + ("，".join(f"{k} {v} 道" for k, v in counts.items()) or "尚无任务") + "。</p>")
    add("<h3>世界</h3>" + table(["世界", "团队", "世界检查", "惯例 = 取值", "事项种类（覆盖它的惯例数）"], wrows, "wide"))
    add("<h3>任务</h3>" + table(["任务", "工作", "k", "提示", "需要的惯例", "状态", "题面"], trows, "wide"))
    if (config.run_dir() / "report.md").exists():
        add(source(f"runs/{RUN}/report.md", "本轮运行报告（各阶段发生了什么、改了哪些 skill、重跑了哪些阶段、未解决的问题）", open_=True))
    add("</section>")

    # 15
    add('<section id="s15"><h2>15. 从头跑一遍（命令顺序）</h2>')
    add(code(f"""# 0. 环境：rootless podman，加载交付包里的两个镜像；FAKELOOK_PACKAGE 指向交付包目录

# ---- 一次性：描述环境 ----
# 1. 探索：每个功能区一个全新 Agent（并行）
#    Read stages/1-explore-env.md and follow it with area=<area> name=explore-<area>.
python3 -m synth.catalog merge
# 2. 规则：每个功能区一个全新 Agent（并行）
#    Read stages/2-propose-rules.md and follow it with area=<area> set={RSET} n=6.
python3 -m synth.rules check --set {RSET}

# ---- 每次生成 ----
# 3. 采样世界（参数收窄范围：--areas --kinds --only --teams --conventions --cohesion）
python3 -m synth.sample start --run {RUN} --rules {RSET}
python3 -m synth.sample worlds --n 3 --conventions 2-5 --seed 0
# 4. 写世界：每个世界一个全新 Agent（并行）
#    Read stages/4-write-world.md and follow it with world=w01.
python3 -m synth.world check --world w01          # 编排方自己重跑
# 5. 排任务（参数：--k --compound --hint-rate）
python3 -m synth.sample tasks --per-world 4 --seed 0
# 6. 写任务：每道任务一个全新 Agent（并行）
#    Read stages/6-write-task.md and follow it with task=w01-t1.
# 7. 验收：编排方自己重跑
python3 -m synth.accept --task w01-t1
python3 -m synth.sample status"""))
    add("</section>")

    # 16
    add('<section id="s16"><h2>16. 关键规则</h2><ul class="rules">'
        '<li><strong>管线里没有手写的内容清单。</strong>没有预设的任务类别、事项类别或惯例；没有针对某个功能区手写的辅助代码。环境知识来自阶段 1，惯例来自阶段 2，情境来自阶段 6。</li>'
        '<li><strong>生成什么由参数决定。</strong>功能区、规则种类、指定规则、团队、世界的惯例条数、任务的 k，都是采样命令的参数。</li>'
        '<li><strong>不手改阶段产出。</strong>别人拿到这条管线是原样重跑的；需要人手修的结果就是管线产不出的结果。</li>'
        '<li><strong>产出不够好，就是阶段不够好。</strong>改 skill 或检查程序，删掉产出，用全新的 Agent 从零重跑该阶段及其下游。</li>'
        '<li><strong>每一步都问：去查的模型看得到吗。</strong>解题模型只有工具；它怎么查没人知道；一次返回超过 10 万字符会被截断。先例要放在各种查法都返回的地方，检查通过 MCP 工具、按截断后的内容来判。这与解题模型的强弱无关。</li>'
        '<li><strong>做不到就拒收并说明原因。</strong>写世界或写任务的 Agent 遇到做不成的规格，写 <code>reject.json</code> 并指出该修哪个阶段，不绕、不凑。</li>'
        '<li><strong>不改程序、不包一层脚本绕过检查。</strong>程序看起来有错就停下汇报。</li>'
        '<li><strong>最终检查由编排方亲自跑。</strong>不采信 Agent 自己报告的"通过"。</li>'
        '<li><strong>题面不说惯例，不要求惯例规定的那件事，也不暗示规则的任何一个取值。</strong>惯例是要模型自己找出来的东西。</li></ul></section>')

    body = "\n".join(S)
    page = HEAD + body + TAIL
    out = REPO / "docs" / "pipeline_page.html"
    out.write_text(page)
    print(out, f"{len(page):,} characters")


HEAD = '''<title>隐式惯例任务合成管线</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* layout: one reading column for prose; tables and source blocks may run to the full measure of the wrapper */
:root{
  --bg:#f6f7f9; --surface:#ffffff; --sunk:#eceff3; --fg:#1b2330; --dim:#5a6678; --line:#d5dae2;
  --accent:#1f5fbf; --accent-soft:#e3ecfa; --ok:#1d7a4a; --ok-soft:#dff3e7; --warn:#8a5a00; --warn-soft:#fbefd2; --bad:#b3261e; --bad-soft:#fbe3e1;
  --display:"Space Grotesk","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;
  --body:"Inter","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;
  --mono:"JetBrains Mono","SFMono-Regular",Menlo,Consolas,"PingFang SC","Microsoft YaHei",monospace;
}
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){
  --bg:#12161d; --surface:#1a202a; --sunk:#232b37; --fg:#e4e9f0; --dim:#9aa6b8; --line:#333d4c;
  --accent:#7fb0ff; --accent-soft:#1f2f4a; --ok:#6fd39b; --ok-soft:#173326; --warn:#f0c25e; --warn-soft:#3a2f12; --bad:#ff8f86; --bad-soft:#3d1c1a; color-scheme:dark } }
:root[data-theme="dark"]{
  --bg:#12161d; --surface:#1a202a; --sunk:#232b37; --fg:#e4e9f0; --dim:#9aa6b8; --line:#333d4c;
  --accent:#7fb0ff; --accent-soft:#1f2f4a; --ok:#6fd39b; --ok-soft:#173326; --warn:#f0c25e; --warn-soft:#3a2f12; --bad:#ff8f86; --bad-soft:#3d1c1a; color-scheme:dark }
body{background:var(--bg);color:var(--fg);font-family:var(--body);font-size:15px;line-height:1.7}
.wrap{max-width:1080px;margin:0 auto;padding-block:28px 80px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:flex;flex-direction:column;gap:28px}
.top{display:flex;flex-direction:column;gap:10px}
.eyebrow{margin:0;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
h1{margin:0;font-family:var(--display);font-weight:600;font-size:clamp(24px,4vw,34px);line-height:1.25;text-wrap:balance}
h2{margin:0 0 4px;font-family:var(--display);font-weight:600;font-size:22px;line-height:1.3;text-wrap:balance;padding-top:6px;border-top:2px solid var(--fg)}
h3{margin:8px 0 0;font-family:var(--display);font-weight:600;font-size:16px}
p,ol,ul{margin:0;max-width:74ch}
.lede{font-size:16px}
.prov{font-size:13px;color:var(--dim)}
section{display:flex;flex-direction:column;gap:12px;min-width:0}
code{font-family:var(--mono);font-size:.88em;background:var(--sunk);padding:.08em .32em;border-radius:3px;overflow-wrap:anywhere}
pre{margin:0;overflow-x:auto;font-family:var(--mono);font-size:12.5px;line-height:1.55;padding:14px 16px;background:var(--surface);border-top:1px solid var(--line)}
pre code{background:none;padding:0;font-size:inherit;overflow-wrap:normal;white-space:pre}
pre.plain{border:1px solid var(--line);border-radius:6px}
.ctl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:13px;color:var(--dim)}
button{font:inherit;font-size:13px;padding:5px 12px;border:1px solid var(--line);border-radius:5px;background:var(--surface);color:var(--fg);cursor:pointer}
button:hover{border-color:var(--accent);color:var(--accent)}
button:focus-visible,summary:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.toc{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13.5px;padding:12px 14px;background:var(--surface);border:1px solid var(--line);border-radius:6px}
a{color:var(--accent);text-decoration:none} a:hover{text-decoration:underline}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:6px;background:var(--surface)}
table{border-collapse:collapse;width:100%;font-size:13.5px;line-height:1.55}
th,td{text-align:left;vertical-align:top;padding:8px 12px;border-bottom:1px solid var(--line)}
th{font-weight:600;font-size:12.5px;color:var(--dim);background:var(--sunk);white-space:nowrap}
tr:last-child td{border-bottom:0}
table.io td:first-child{white-space:nowrap;font-weight:600;width:1%}
table.wide{min-width:1100px}
.dim{color:var(--dim)}
details.src{border:1px solid var(--line);border-radius:6px;background:var(--sunk);min-width:0}
details.src summary{cursor:pointer;padding:9px 14px;display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline;list-style-position:inside}
.st{font-weight:600}
.sm{font-size:12.5px;color:var(--dim)}
.launch{display:flex;flex-direction:column;gap:4px;padding:10px 14px;background:var(--accent-soft);border-left:3px solid var(--accent);border-radius:0 6px 6px 0}
.launch span{font-size:12.5px;color:var(--dim)}
.launch code{background:none;padding:0;font-size:13px}
.pill{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap}
.pill.ok{background:var(--ok-soft);color:var(--ok)} .pill.warn{background:var(--warn-soft);color:var(--warn)} .pill.bad{background:var(--bad-soft);color:var(--bad)}
ul.rules{display:flex;flex-direction:column;gap:8px;padding-left:1.2em}
ol{padding-left:1.4em;display:flex;flex-direction:column;gap:6px}
</style>
<div class="wrap">
'''

TAIL = '''
</div>
<script>
document.getElementById("openall").addEventListener("click", function(){ document.querySelectorAll("details.src").forEach(function(d){ d.open = true; }); });
document.getElementById("closeall").addEventListener("click", function(){ document.querySelectorAll("details.src").forEach(function(d){ d.open = false; }); });
</script>
'''

if __name__ == "__main__":
    main()
