"""Builds docs/pipeline_page.html: the whole pipeline on one page, stage by stage, with every
skill, prompt and program the stages use, read from the files of this repository.

    python3 docs/build_page.py
"""
import html, json, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from synth import config, solve as solve_mod, world as world_mod  # noqa: E402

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
    rules = json.loads((config.run_dir() / "run.json").read_text())["samples"][-1]["rules"]
    rows, counts = [], {}
    for s in specs:
        tdir = config.tasks_dir() / s["id"]
        if (tdir / "reject.json").exists():
            state, cls = "写任务阶段拒收", "bad"
        elif (tdir / "accept.json").exists() and json.loads((tdir / "accept.json").read_text()).get("accepted"):
            f = solve_mod.feasible(s["id"])
            state, cls = ("可用", "ok") if f else ("已验收，未做可行性尝试", "warn") if f is None else ("已验收，但不可行", "bad")
        else:
            state, cls = "未通过验收", "bad"
        counts[state] = counts.get(state, 0) + 1
        feas = ""
        fp = tdir / "feasible.json"
        if fp.exists():
            a = json.loads(fp.read_text())["attempts"]
            feas = "、".join(f"{x['score']}" for x in a)
        inst = (tdir / "instruction.md").read_text().strip() if (tdir / "instruction.md").exists() else ""
        rows.append([f"<code>{s['id']}</code>", E(s["family"]["id"]), str(s["k"]), "有" if s["hint"] == "as_usual" else "无",
                     "<br>".join(f"{E(r['rule'])} <span class='dim'>({r['kind']}, {r['scope']})</span>" for r in s["rules"]),
                     f'<span class="pill {cls}">{state}</span>', feas, E(inst)])
    wrows = [[f"<code>{w['id']}</code>", E(w["team"]), "通过" if world_mod.checked(w["id"]) else "未通过",
              "<br>".join(f"{E(c['rule'])} = <b>{E(c['value'])}</b> <span class='dim'>({c['kind']}, {c['scope']})</span>" for c in w["conventions"])] for w in worlds]
    return rules, wrows, rows, counts


def main():
    notes_path = REPO / "runs" / RUN / "report.md"
    rules, wrows, trows, counts = results()
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    rule_files = sorted((REPO / "rules").glob("*.json"))
    kinds = {}
    for p in rule_files:
        r = json.loads(p.read_text()); kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    ex_rule = first("rules/*channel*.json") or first("rules/*.json")
    ex_world = first(f"runs/{RUN}/worlds/*a/world.json")
    ex_patch = first(f"runs/{RUN}/worlds/*a/patch.py")
    ex_ev = first(f"runs/{RUN}/worlds/*a/evidence.json")
    usable = [p.parent for p in sorted(config.tasks_dir().glob("*a-t*/accept.json"))]
    ex_task = str(usable[0].relative_to(REPO)) if usable else None
    S = []
    add = S.append

    add(f'''<header class="top"><p class="eyebrow">Task synthesis · Fakelook 原型</p>
<h1>隐式惯例任务合成管线：逐阶段说明</h1>
<p class="lede">这条管线把一个办公环境（Fakelook：邮件、日历、团队频道等，93 个 MCP 工具）变成一批训练任务。任务里用户只说业务目标，公司的做法只留在历史记录里，Agent 要自己查出来并照做。本页按运行顺序列出每个阶段的输入、输出、由谁执行，以及它用到的全部 skill、prompt 和程序原文。</p>
<p class="prov">内容由 <code>docs/build_page.py</code> 从仓库文件生成，对应提交 <code>{commit}</code>，结果部分来自批次 <code>{RUN}</code>。skill 和程序都是原文，没有删节。</p>
<div class="ctl"><button id="openall" type="button">全部展开</button><button id="closeall" type="button">全部收起</button><span>灰底的块点一下展开，再点一下收起。</span></div></header>''')

    toc = [("s1", "1. 总览"), ("s2", "2. 术语"), ("s3", "3. 文件位置"), ("s4", "4. 环境说明页与程序"), ("s5", "5. 编排规则"),
           ("s6", "6. 阶段 1：探索环境"), ("s7", "7. 阶段 2：提出惯例"), ("s8", "8. 阶段 3：采样（程序）"), ("s9", "9. 阶段 4：写世界"),
           ("s10", "10. 阶段 5：写任务"), ("s11", "11. 验收（程序）"), ("s12", "12. 阶段 6：可行性尝试与试做"), ("s13", "13. 本轮结果"),
           ("s14", "14. 从头跑一遍"), ("s15", "15. 关键规则")]
    add('<nav class="toc" aria-label="目录">' + "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in toc) + "</nav>")

    # 1
    add('<section id="s1"><h2>1. 总览：这条管线做什么</h2>')
    add('<p>要生成的任务长这样：Deborah 对助理说"Donna 昨天的邮件让我约下周的 Engineering Sync，照常安排一下"。请求里没有说"团队例会从整点过 5 分开始""建完会要给助理发一封确认"。这些做法只体现在以前的会议和邮件里。做对业务目标但没照惯例做，只能拿部分分。</p>')
    add(table(["步骤", "做什么", "谁来做", "输入", "输出", "由什么检查"], [
        ["1 探索环境", "对每个写工具的每个参数做实验：能写、能读回、数据库里看得到；量出每个读工具返回多大、什么顺序、账号能访问什么", "Agent，每个功能区一个", "环境的 MCP 工具", "<code>envs/fakelook/catalog/&lt;area&gt;.json</code>", "<code>synth.catalog check</code>"],
        ["2 提出惯例", "从功能目录提出规则：某类事项总是怎么做，每条至少两个取值", "Agent，一个", "功能目录、任务族", "<code>rules/&lt;id&gt;.json</code>", "<code>synth.rules check</code>"],
        ["3 采样", "抽出若干对孪生世界（团队 + 一组惯例），并为每对排若干道任务", "程序", "规则库、任务族", "<code>world.json</code>、<code>spec.json</code>", "无（确定性程序）"],
        ["4 写世界", "把先例写进数据库副本，并写出解题模型会用的几种查法", "Agent，每对孪生世界一个", "两份 <code>world.json</code>", "<code>patch.py</code>、<code>evidence.json</code>", "<code>synth.world check</code>"],
        ["5 写任务", "写请求、所需数据、评分规则、发现路径、参考解和错误解", "Agent，每对孪生任务一个", "两份 <code>spec.json</code>、两个世界", "每道任务 5 个文件", "<code>synth.accept</code>"],
        ["6 可行性尝试", "一个什么都没见过的 Agent 拿到题面和工具，被告知要先看以前怎么做，实际做一遍", "全新 Agent，每道任务一个", "题面 + 工具", "<code>feasible.json</code>、调用记录", "<code>synth.judge</code>"],
    ]))
    add('<p>只有<strong>通过验收</strong>且<strong>可行</strong>的任务才算可用。可行性尝试失败的任务退回阶段 5 修一次；原因在世界或规则上时拒收，并写明该修哪个阶段。</p>')
    add('<p>编排方（人或一个 Agent）自己不做任何阶段的工作：它只启动程序、给每个阶段派一个全新的 Agent、亲自重跑最终检查。它不得手改任何阶段的产出；产出不够好就改该阶段的 skill 或检查程序，然后从零重跑该阶段。</p></section>')

    # 2
    add('<section id="s2"><h2>2. 术语</h2>')
    add(table(["术语", "含义", "例子"], [
        ["惯例 / 规则", "某类事项总是同一种做法，没人写下来。规则是惯例的类型，带至少两个取值", "团队例会从整点过 5 分（或过 10 分）开始"],
        ["规则种类", "取值类：某个参数总是某个值。流程类：做完总要跟一个第二步。条件类：只在看得见的条件下成立", "有团队外的人参会时，重要性标为高"],
        ["适用对象", "规则对哪类事项成立；程序用它判断一道任务需不需要这条规则", "团队例会；团队例行邮件；会议通知邮件"],
        ["作用域", "谁这么做：只有这个团队（team），或每个团队（company）", ""],
        ["世界", "基础数据库 + 一组惯例的先例。一个世界上挂多道任务，先例只写一次", "Marketing 团队 + 5 条惯例"],
        ["孪生世界", "同一家公司、同样的规则、每条规则换一个取值。孪生任务的题面一字不差，只有历史和正确答案不同", "世界 a 过 5 分开始，世界 b 过 10 分开始"],
        ["k", "一道任务需要遵守的惯例条数：世界里所有与这道任务的工作相关的惯例，全部计分", "k = 1、2、3"],
        ["先例", "历史里体现某条惯例的一条记录", "一场以前的 Marketing Sync"],
        ["探针 / 查法", "解题模型可能用的一种读取方式（一次或几次读工具调用）加上对结果的断言。结果超过 10 万字符按模型实际看到的那样截断", "列出最近一周的日历；列出最近两个月的日历"],
        ["线索", "让模型有理由走到证据所在处的东西。流程类惯例必须有", "往期会议描述末行写着 Announced in #planning"],
        ["发现路径", "从题面出发的读操作序列；每个参数必须出自题面或上一步的返回", "搜 Donna 的邮件 → 打开 → 列出上周日历"],
        ["叶子", "评分的一项：core（业务目标）、每条惯例一项、no_collateral（没动别的数据）", ""],
        ["可行", "被告知要查先例的全新 Agent 至少有一次把整道题全部做对", ""],
    ]))
    add("</section>")

    # 3
    add('<section id="s3"><h2>3. 文件位置</h2>')
    add(code('''stages/                    每个阶段的 skill（Agent 读的全部说明）
  0-orchestrate.md         编排规则
  1-explore-env.md         阶段 1
  2-propose-rules.md       阶段 2
  4-write-world.md         阶段 4
  5-write-task.md          阶段 5
ENVIRONMENT.md             每个阶段 Agent 先读的环境说明页
synth/                     程序（只用 Python 标准库）
  env.py  mcp.py  dbdiff.py        实例、工具调用、数据库差异
  catalog.py  rules.py             阶段 1、2 的检查
  sample.py                        阶段 3
  world.py                         世界的构建与检查
  judge.py  accept.py              评分与验收
  solve.py                         可行性尝试与试做
families/                  任务族（手写）与事项类别
envs/fakelook/catalog/     阶段 1 的产出：功能目录
rules/                     阶段 2 的产出：规则库
runs/<批次>/               一次生成的全部产出
  run.json                 提交号、采样参数、规则哈希
  rules/                   本批次所用规则的副本
  worlds/<世界>/           world.json  patch.py  evidence.json  check.json
  tasks/<任务>/            spec.json  setup.py  instruction.md  rubric.json  solutions.json
                           notes.md  accept.json  feasible.json  trials.jsonl  trials/
runs/CURRENT               程序当前操作的批次名'''))
    add("</section>")

    # 4
    add('<section id="s4"><h2>4. 环境说明页与程序</h2>')
    add('<p>每个阶段的 Agent 第一步都读 <code>ENVIRONMENT.md</code>：如何启动实例、调用工具、读数据库，已知的环境行为，世界的写法，评分方式。</p>')
    add(source("ENVIRONMENT.md", "环境说明页"))
    add(table(["命令", "作用"], [
        ["<code>python3 -m synth.env up/down/list</code>", "启动、停止隔离实例；<code>--seed</code> 从一个构建好的世界启动"],
        ["<code>python3 -m synth.mcp tools/show/call</code>", "实例的工具；<code>call --diff</code> 打印这次调用改了哪些数据库行，并总是打印返回的大小"],
        ["<code>python3 -m synth.catalog check/merge</code>", "检查一个功能区的目录；合并成 <code>catalog.md</code>"],
        ["<code>python3 -m synth.rules check/list</code>", "对照功能目录检查规则库"],
        ["<code>python3 -m synth.sample start/new/status</code>", "开一个批次；采样；显示每个世界和任务的状态"],
        ["<code>python3 -m synth.world build/check</code>", "把世界的 patch 应用到基础库副本；按解题模型看到的样子跑证据探针"],
        ["<code>python3 -m synth.accept --task &lt;t&gt;</code>", "不用解题模型判定一道任务是否可接受"],
        ["<code>python3 -m synth.solve start/tool/finish/feedback</code>", "可行性尝试与试做：出 prompt、给解题 Agent 唯一的工具命令、评分并归因、生成反馈文件"],
    ]))
    add("</section>")

    # 5
    add('<section id="s5"><h2>5. 编排规则</h2>')
    add('<p><strong>目的</strong>：规定编排方能做什么、不能做什么。核心两条：不手改阶段产出；产出不够好就修阶段本身，再从零重跑。</p>')
    add(source("stages/0-orchestrate.md", "Skill 原文：编排"))
    add("</section>")

    # 6
    add('<section id="s6"><h2>6. 阶段 1：探索环境</h2>')
    add('<p><strong>目的</strong>：弄清环境里哪些参数能承载惯例。一个参数必须同时满足三点：工具能写进去、某个读工具能读回来、数据库里有对应的列可供评分。工具说明不可信，所以全部靠实验。还要量出读取的代价和限制，因为后面的阶段要据此决定先例放在哪里。</p>')
    add('<p><strong>谁来做</strong>：每个功能区一个 Agent（本轮是 calendar、mail、teams），并行，各自启动一个实例。</p>')
    add(io([["输入参数", "<code>area</code>（功能区）、<code>name</code>（实例名）、<code>max_calls</code>（调用上限，默认 80）"],
            ["读", "<code>ENVIRONMENT.md</code>；实例的工具列表和工具说明；基础数据库"],
            ["写", "<code>envs/fakelook/catalog/&lt;area&gt;.json</code>"],
            ["检查", "<code>python3 -m synth.catalog check</code>：每个工具都被归类；每个参数有状态；verified 的参数有读回工具和数据库列；每个读工具有读取成本和顺序；写明账号能访问什么。调用次数没用完时不允许留下未探测的参数"],
            ["回复", "功能数、各状态的参数数、读取成本、发现的意外行为"]]))
    add(launch("Read stages/1-explore-env.md and follow it with area=calendar name=explore-calendar."))
    add(source("stages/1-explore-env.md", "Skill 原文：探索环境"))
    add(excerpt("envs/fakelook/catalog/teams.json"))
    add(source("envs/fakelook/catalog.md", "本轮产出：合并后的功能目录（后续阶段读的就是它）"))
    add("</section>")

    # 7
    add('<section id="s7"><h2>7. 阶段 2：提出惯例</h2>')
    add('<p><strong>目的</strong>：从功能目录提出规则库。每条规则说明：对哪类事项成立、谁这么做、不看先例的做法是什么、每个取值的 SQL 判定条件、题面里不能出现的说法。规则有取值类、流程类、条件类三种。</p>')
    add('<p><strong>谁来做</strong>：一个 Agent，不需要实例。</p>')
    add(io([["输入参数", "<code>n</code>（要写几条）、可选 <code>focus</code>"],
            ["读", "<code>envs/fakelook/catalog.md</code>（含读取成本和访问范围）；<code>families/*.json</code>、<code>families/_items.json</code>；已有规则"],
            ["写", "<code>rules/&lt;id&gt;.json</code>"],
            ["检查", "<code>python3 -m synth.rules check</code>：参数在目录里是 verified；适用对象是已定义的事项类别；有任务族会用到；每个作用域至少两个取值；流程类有第二步，条件类有条件"],
            ["回复", "写了哪些规则、各自的种类和取值、放弃了哪些想法及原因"]]))
    add(launch("Read stages/2-propose-rules.md and follow it with n=12."))
    add(source("stages/2-propose-rules.md", "Skill 原文：提出惯例"))
    if ex_rule:
        add(excerpt(ex_rule, 6000))
    add(f'<p>本轮规则库：{len(rule_files)} 条（' + "，".join(f"{k} {v} 条" for k, v in sorted(kinds.items())) + "）。全部原文：</p>")
    for p in rule_files:
        add(source(str(p.relative_to(REPO)), f"规则：{p.stem}"))
    add("</section>")

    # 8
    add('<section id="s8"><h2>8. 阶段 3：采样（程序）</h2>')
    add('<p><strong>目的</strong>：决定生成哪些世界和哪些任务。这一步没有 Agent，是确定性的程序，给定随机种子结果可复现。</p>')
    add('<p><strong>它怎么采样</strong>：</p><ol>'
        '<li><strong>选团队</strong>：取目前世界数最少的团队。</li>'
        '<li><strong>定每类事项的惯例数</strong>：对三类事项（团队例会、团队例行邮件、会议通知邮件）各定一个数，取 1、2、3 中目前任务用得最少的那个。这一步决定了 k。</li>'
        '<li><strong>填规则</strong>：对每类事项，按"被世界用过的次数从少到多"取规则，直到达到上一步的数。跳过：与已选规则决定同一个参数的；声明了 <code>teams</code> 而本团队不在其中的；会让别的事项类别超额的。</li>'
        '<li><strong>定作用域和取值</strong>：每条规则随机取一个作用域；只在允许该作用域的取值里选。孪生世界 a、b 作用域相同，取值错开一位。</li>'
        '<li><strong>排任务</strong>：一道任务 = 一个任务族 + 这个世界里与它相关的全部惯例。相关的判定是：任务族用的工具属于规则的某个功能，且事项类别在规则的适用对象里。k 就是相关惯例的条数。需要的惯例完全相同的两个任务族只算一个。世界是最贵的一步，所以一个世界上排多道任务：先每个任务族一道，再让同一任务族出不同情境（<code>variant</code> 1、2、…），直到够数。</li>'
        '<li><strong>提示</strong>：题面是否带一句"照常"，交替分配。</li>'
        '<li><strong>记录</strong>：<code>run.json</code> 写入提交号、参数、每条规则的哈希，并把规则复制到批次目录。</li></ol>')
    add(io([["输入", "<code>rules/*.json</code>、<code>families/*.json</code>、<code>families/_items.json</code>；参数 <code>--worlds --tasks --seed [--teams] [--no-pair]</code>"],
            ["写", "<code>runs/&lt;批次&gt;/worlds/&lt;w&gt;/world.json</code>、<code>runs/&lt;批次&gt;/tasks/&lt;t&gt;/spec.json</code>、<code>run.json</code>、规则副本"],
            ["命令", "<code>python3 -m synth.sample start --run v3</code>，然后 <code>python3 -m synth.sample new --worlds 2 --tasks 4 --seed 0</code>"]]))
    add(source("synth/sample.py", "程序原文：采样"))
    add('<p>任务族和事项类别是手写的，规定"什么算完成"：</p>')
    add(source("families/_items.json", "事项类别"))
    for p in sorted((REPO / "families").glob("[a-z]*.json")):
        add(source(str(p.relative_to(REPO)), f"任务族：{p.stem}"))
    if ex_world:
        add(excerpt(ex_world, 3500))
    sp = first(f"runs/{RUN}/tasks/*a-t1/spec.json")
    if sp:
        add(excerpt(sp, 3500))
    add("</section>")

    # 9
    add('<section id="s9"><h2>9. 阶段 4：写世界</h2>')
    add('<p><strong>目的</strong>：把一组惯例变成数据库里的历史。同一个 Agent 写一对孪生世界：先写 a 并通过检查，再把 b 写成只改取值的副本。skill 反复问的只有一个问题：<em>去查的模型看得到吗？</em>先例必须放在各种查法都能返回的位置。</p>')
    add('<p><strong>谁来做</strong>：每对孪生世界一个 Agent，可并行；会启动实例。</p>')
    add(io([["输入参数", "<code>world</code>（孪生对的 id，如 <code>w01</code>）"],
            ["读", "<code>ENVIRONMENT.md</code>；两份 <code>world.json</code>；本批次的规则副本；<code>catalog.md</code>（读取成本、顺序、访问范围）；基础数据库"],
            ["写", "每个世界的 <code>patch.py</code>（在基础库副本上写先例）和 <code>evidence.json</code>（绑定 + 每条惯例的几种查法）；做不到时写 <code>reject.json</code>"],
            ["检查", "<code>python3 -m synth.world check</code>：构建世界、启动实例、逐条跑探针。结果超过 10 万字符时按模型看到的那样截断再判。每条惯例至少两种查法；用日期范围列表的工具必须有一次查最近一周、一次查最近两个月；每种查法至少看到 3 条先例且全部一致；团队作用域要有对照探针，条件类要有反面探针"],
            ["回复", "每条惯例由哪些记录承载、模型怎么找到、流程类惯例的线索、绑定、a 与 b 的差别"]]))
    add(launch("Read stages/4-write-world.md and follow it with world=w01."))
    add(source("stages/4-write-world.md", "Skill 原文：写世界"))
    if ex_patch:
        add(excerpt(ex_patch, 5000))
    if ex_ev:
        add(excerpt(ex_ev, 5000))
    add(source("synth/world.py", "程序原文：世界的构建与检查"))
    add("</section>")

    # 10
    add('<section id="s10"><h2>10. 阶段 5：写任务</h2>')
    add('<p><strong>目的</strong>：在一对孪生世界上写同一道任务。题面和请求邮件在两个世界里一字不差；评分规则、发现路径、参考解按各自世界的取值写。skill 要求从解题模型的角度过一遍：业务目标和每条惯例都要有线索、查得到、看得见、只有一种解读。</p>')
    add('<p><strong>谁来做</strong>：每对孪生任务一个 Agent，可并行；会启动实例并多次跑验收。</p>')
    add(io([["输入参数", "<code>task</code>（如 <code>w01-t2</code>，对应 <code>w01a-t2</code> 和 <code>w01b-t2</code>）；可选 <code>feedback</code>（可行性尝试失败后的反馈文件）"],
            ["读", "<code>ENVIRONMENT.md</code>；两份 <code>spec.json</code>；两个世界的 <code>world.json</code>、<code>patch.py</code>、<code>evidence.json</code>；<code>catalog.md</code>"],
            ["写（每道任务）", "<code>setup.py</code>（请求邮件等本题所需数据）、<code>instruction.md</code>（一到三句话）、<code>rubric.json</code>（对前后两份数据库快照的 SQL 检查）、<code>solutions.json</code>（发现路径、参考解、错误解）、<code>notes.md</code>；没有公平的题可出时写 <code>reject.json</code>"],
            ["检查", "<code>python3 -m synth.accept</code>，见第 11 节"],
            ["回复", "两道任务各自是否通过、题面、评分叶子、线索、疑点"]]))
    add(launch("Read stages/5-write-task.md and follow it with task=w01-t2."))
    add(source("stages/5-write-task.md", "Skill 原文：写任务"))
    if ex_task:
        for f in ("instruction.md", "setup.py", "rubric.json", "solutions.json", "notes.md"):
            add(excerpt(f"{ex_task}/{f}", 5000))
    add("</section>")

    # 11
    add('<section id="s11"><h2>11. 验收（程序）</h2>')
    add('<p><strong>目的</strong>：不用解题模型，判定一道写好的任务是否自洽。每个解都在全新实例上通过工具真实执行，再由通用评分程序对前后两份数据库快照打分。</p>')
    add(table(["检查", "防的是什么"], [
        ["文件齐全；rubric 的惯例叶子与规格完全一致", "漏判或多判"],
        ["题面不匹配任何规则的 <code>leak</code> 正则", "把惯例直接说出来"],
        ["所在世界通过了世界检查，且之后文件没变", "先例不存在或不一致"],
        ["发现路径：每个参数出自题面或上一步的返回；结果按 10 万字符截断后，每条惯例至少看到 3 条先例且没有反例", "只有知道答案的人才走得通的路径"],
        ["不操作得 0 分", "白送分"],
        ["参考解得 1.0", "任务做不成，或 rubric 写错"],
        ["<code>naive</code> 解（完成业务目标、不看先例）通过 core、丢掉全部惯例叶子", "不看先例也能对"],
        ["每条惯例有一个只丢该叶子的错误解", "叶子互相牵连"],
        ["孪生任务的参考解放到本世界：完成业务目标，丢掉取值不同的惯例叶子", "答案不是由历史决定的"],
    ]))
    add('<p><strong>得分</strong>：core 任一项不过得 0 分；否则是 core、各惯例叶子、no_collateral 的平均。<code>success</code> 表示全部通过。评分忽略应用自己的日志表、邮件已读标记和文件夹计数。</p>')
    add(source("synth/accept.py", "程序原文：验收"))
    add(source("synth/judge.py", "程序原文：评分"))
    add("</section>")

    # 12
    add('<section id="s12"><h2>12. 阶段 6：可行性尝试与试做</h2>')
    add('<p><strong>目的</strong>：回答"一个新来的 Agent 到底做不做得出来"。验收只证明任务自洽，写任务的 Agent 知道答案。所以再派一个没见过仓库任何内容的 Agent，只给它下面这段 prompt。它被告知公司有自己的做法、要先看以前怎么做，但不被告知是哪些做法、在哪里。这样的 Agent 都做不全，说明任务是坏的，不是难的。</p>')
    add('<p><strong>谁来做</strong>：每道已验收的任务一个全新 Agent，用手头最强的模型。失败则再试一次；仍失败则生成反馈文件，退回阶段 5 修一次。</p>')
    add(io([["输入", "<code>python3 -m synth.solve start --task &lt;t&gt; --name feas-&lt;t&gt; --diligent</code> 打印的 prompt，原样作为 Agent 的全部输入"],
            ["Agent 能用的", "只有一条命令：<code>python3 -m synth.solve tool &lt;实例&gt; list|show|call</code>。单次工具返回截断在 100,000 字符，与 Kimi CLI 原版一致"],
            ["之后", "<code>python3 -m synth.solve finish --task &lt;t&gt; --name feas-&lt;t&gt; --label &lt;模型&gt; --feasibility</code>：评分，保存调用记录，写 <code>feasible.json</code>"],
            ["失败归因", "对每片丢掉的惯例叶子，把世界的探针套到这个 Agent 自己拿到的返回上，数出它实际看到几条先例：一条没看到 / 看到一两条 / 看到三条以上却没照做；另记一个标志：存放先例的工具有返回被截断"],
            ["反馈", "<code>python3 -m synth.solve feedback --task &lt;t&gt;</code> 生成 <code>feedback.md</code>，交给阶段 5 的修复轮"]]))
    add(text_block("Prompt 原文：解题 Agent（可行性尝试时含中间那段 How you work；普通试做时不含）",
                   solve_mod.PROMPT.format(tool="python3 -m synth.solve tool <instance>", repo="<repository>", extra=solve_mod.DILIGENT, instruction="<instruction.md 的内容>"),
                   "出自 synth/solve.py"))
    add(source("synth/solve.py", "程序原文：可行性尝试、试做、归因、反馈"))
    add("</section>")

    # 13
    add(f'<section id="s13"><h2>13. 本轮结果（批次 {RUN}）</h2>')
    add("<p>任务状态：" + "，".join(f"{k} {v} 道" for k, v in counts.items()) + "。</p>")
    add("<h3>世界</h3>" + table(["世界", "团队", "世界检查", "惯例 = 取值"], wrows))
    add("<h3>任务</h3>" + table(["任务", "任务族", "k", "提示", "需要的惯例", "状态", "可行性尝试得分", "题面"], trows, "wide"))
    if notes_path.exists():
        add(source(str(notes_path.relative_to(REPO)), "本轮运行报告（各阶段发生了什么、改了哪些 skill、重跑了哪些阶段）", open_=True))
    add("</section>")

    # 14
    add('<section id="s14"><h2>14. 从头跑一遍（命令顺序）</h2>')
    add(code('''# 0. 环境：rootless podman，加载交付包里的两个镜像；FAKELOOK_PACKAGE 指向交付包目录
# 1. 探索：每个功能区一个全新 Agent（并行）
#    Read stages/1-explore-env.md and follow it with area=calendar name=explore-calendar.
#    Read stages/1-explore-env.md and follow it with area=mail name=explore-mail.
#    Read stages/1-explore-env.md and follow it with area=teams name=explore-teams.
python3 -m synth.catalog merge
# 2. 规则：一个全新 Agent
#    Read stages/2-propose-rules.md and follow it with n=12.
python3 -m synth.rules check
# 3. 采样
python3 -m synth.sample start --run v3
python3 -m synth.sample new --worlds 2 --tasks 4 --seed 0
# 4. 世界：每对孪生世界一个全新 Agent（并行）
#    Read stages/4-write-world.md and follow it with world=w01.
python3 -m synth.world check --world w01a      # 编排方自己重跑；w01b 同理
# 5. 任务：每对孪生任务一个全新 Agent（并行）
#    Read stages/5-write-task.md and follow it with task=w01-t1.
python3 -m synth.accept --task w01a-t1         # 编排方自己重跑；w01b-t1 同理
# 6. 可行性：每道已验收任务一个全新 Agent
python3 -m synth.solve start --task w01a-t1 --name feas-w01a-t1 --diligent     # 打印的内容就是那个 Agent 的全部 prompt
python3 -m synth.solve finish --task w01a-t1 --name feas-w01a-t1 --label sonnet --feasibility
#    不可行：python3 -m synth.solve feedback --task w01a-t1
#            Read stages/5-write-task.md and follow it with task=w01-t1 feedback=<文件>.
# 7. 状态
python3 -m synth.sample status'''))
    add("</section>")

    # 15
    add('<section id="s15"><h2>15. 关键规则</h2><ul class="rules">'
        '<li><strong>不手改阶段产出。</strong>别人拿到这条管线是原样重跑的；需要人手修的结果就是管线产不出的结果。</li>'
        '<li><strong>产出不够好，就是阶段不够好。</strong>改 skill 或检查程序，删掉产出，用全新的 Agent 从零重跑该阶段及其下游。</li>'
        '<li><strong>每一步都问：去查的模型看得到吗。</strong>解题模型只有工具；它怎么查没人知道；一次返回超过 10 万字符会被截断。先例要放在各种查法都返回的地方，检查也按截断后的内容来判。</li>'
        '<li><strong>任务必须可行。</strong>自洽的任务不一定做得出来。被告知要查先例的全新 Agent 做不全的任务，退回修一次或丢弃。</li>'
        '<li><strong>做不到就拒收并说明原因。</strong>写世界或写任务的 Agent 遇到做不成的规格，写 <code>reject.json</code> 并指出该修哪个阶段，不绕、不凑。</li>'
        '<li><strong>不改程序、不包一层脚本绕过检查。</strong>程序看起来有错就停下汇报。</li>'
        '<li><strong>最终检查由编排方亲自跑。</strong>不采信 Agent 自己报告的"通过"。</li>'
        '<li><strong>题面不说惯例，也不要求惯例规定的那件事。</strong>惯例是要模型自己找出来的东西。</li>'
        '<li><strong>孪生世界只在取值上不同。</strong>规则取值提到的对象（频道、文件夹、日历）在两个世界里都存在，由历史决定用哪个。</li></ul></section>')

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
