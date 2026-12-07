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
    rows, counts = [], {}
    for s in specs:
        tdir = config.tasks_dir() / s["id"]

        def load(name):
            try:
                return json.loads((tdir / name).read_text())
            except (OSError, ValueError):
                return None
        review = load("review.json")
        trials = [json.loads(p.read_text()) for p in sorted(tdir.glob("trials/*.json"))]
        if load("reject.json"):
            state, cls = "写任务阶段拒收", "bad"
        elif not (load("accept.json") or {}).get("accepted"):
            state, cls = "未通过验收", "bad"
        elif review and review.get("verdict") == "keep":
            state, cls = "通过验收，评审保留", "ok"
        elif review:
            state, cls = "通过验收，评审拒收", "bad"
        else:
            state, cls = "通过验收，未评审", "warn"
        counts[state] = counts.get(state, 0) + 1
        inst = (tdir / "instruction.md").read_text().strip() if (tdir / "instruction.md").exists() else ""
        trial = "<br>".join(f"{E(t.get('label', ''))}: {t.get('score')}" + ("" if t.get("success") else " <span class='dim'>丢 " + E(", ".join(k for k, ok in (t.get("leaves") or {}).items() if not ok)) + "</span>") for t in trials) or "—"
        rows.append([f"<code>{s['id']}</code>", E(s["team"]), str(s["k"]), "有" if s["hint"] == "as_usual" else "无",
                     "<br>".join(f"{E(c['rule'])} = <b>{E(c['value'])}</b> <span class='dim'>({c['area']}, {c['kind']}, {c['scope']})</span>" for c in s["conventions"]),
                     f'<span class="pill {cls}">{state}</span>', trial, E(inst),
                     E((review or {}).get("reason", "") or (load("reject.json") or {}).get("reason", ""))])
    return rows, counts


def main():
    meta = json.loads((config.run_dir() / "run.json").read_text())
    RSET = meta["rules"]
    trows, counts = results()
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    rule_files = sorted((REPO / "rules" / RSET).glob("*.json"))
    rules = [json.loads(p.read_text()) for p in rule_files]
    by_area, by_kind = {}, {}
    for r in rules:
        by_area[r["area"]] = by_area.get(r["area"], 0) + 1
        by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
    areas = sorted(p.stem for p in config.CATALOG.glob("*.json"))
    done = [p.parent for p in sorted(config.tasks_dir().glob("*/review.json")) if json.loads(p.read_text()).get("verdict") == "keep"]
    done = done or [p.parent for p in sorted(config.tasks_dir().glob("*/accept.json")) if json.loads(p.read_text()).get("accepted")]
    multi = [d for d in done if json.loads((d / "spec.json").read_text())["k"] >= 2]
    ex = (multi or done or [None])[0]
    ex_task = str(ex.relative_to(REPO)) if ex else None
    ex_id = ex.name if ex else "t001"
    S = []
    add = S.append

    add(f"""<header class="top"><p class="eyebrow">Task synthesis · Fakelook 原型</p>
<h1>隐式惯例任务合成管线：逐阶段说明</h1>
<p class="lede">这条管线把一个办公环境（Fakelook：邮件、日历、联系人、待办、团队频道、文件，93 个 MCP 工具）变成一批训练任务。任务里用户只说业务目标，公司的做法只留在历史数据里，Agent 要自己用工具查出来并照做。本页按运行顺序列出每个阶段的输入、输出、由谁执行，以及它用到的全部 skill、prompt 和程序原文。</p>
<p class="prov">内容由 <code>docs/build_page.py</code> 从仓库文件生成，对应提交 <code>{commit}</code>；示例和结果来自批次 <code>{RUN}</code>、规则集 <code>{RSET}</code>。skill 和程序都是原文，没有删节。</p>
<div class="ctl"><button id="openall" type="button">全部展开</button><button id="closeall" type="button">全部收起</button><span>灰底的块点一下展开，再点一下收起。</span></div></header>""")

    toc = [("s1", "1. 总览"), ("s2", "2. 术语"), ("s3", "3. 文件位置"), ("s4", "4. 环境说明页与程序"), ("s5", "5. 怎么运行"),
           ("s6", "6. 阶段 1：探索环境"), ("s7", "7. 阶段 2：提出惯例"), ("s8", "8. 阶段 3：采样（程序）"), ("s9", "9. 阶段 4：写任务"),
           ("s10", "10. 阶段 5：验收（程序）"), ("s11", "11. 阶段 6：试做"), ("s12", "12. 阶段 7：评审"), ("s12b", "阶段 8：导出 Harbor 任务"),
           ("s13", "13. 本轮结果"), ("s14", "14. 设计文档与待你决定的事项"), ("s15", "15. 从头跑一遍"), ("s16", "16. 关键规则")]
    add('<nav class="toc" aria-label="目录">' + "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in toc) + "</nav>")

    # 1
    add('<section id="s1"><h2>1. 总览：这条管线做什么</h2>')
    add('<p>要生成的任务长这样：Deborah 对助理说"Donna 昨天的邮件让我约下周的 Engineering Sync，按平时的做法安排一下"。请求里没有说"团队例会从整点过 5 分开始""建完会要在团队频道里说一声"。这些做法只体现在以前的会议和消息里。做对业务目标但没照惯例做，只能拿部分分。</p>')
    add('<p><strong>一道任务 = k 条惯例 + 只体现这 k 条惯例的历史 + 需要全部 k 条的一件工作。</strong>k 在采样时直接指定，是难度旋钮。每道任务有自己的数据库状态，任务之间互不依赖。</p>')
    add('<p>管线里没有手写的内容清单：环境能做什么来自阶段 1 的实验，惯例来自阶段 2，情境来自阶段 4。生成哪些功能区、哪类惯例、什么难度，由采样命令的参数决定。</p>')
    add(table(["步骤", "做什么", "谁来做", "输入", "输出", "由什么检查"], [
        ["1 探索环境", "用实验弄清一个功能区：哪些参数能承载惯例、读取要付出什么、账号够得着什么、事项怎么存；并写出把历史事项写进数据库的配方", "Agent，每个功能区一个", "环境的 MCP 工具和数据库", "<code>catalog/&lt;area&gt;.json</code>、<code>recipes/&lt;area&gt;.py</code>", "<code>synth.catalog check</code>（含在真实实例上试每个配方）"],
        ["2 提出惯例", "针对一个功能区自由提出规则：某类事项总是怎么做，每条至少两个取值", "Agent，每个功能区一个", "该功能区的目录", "<code>rules/&lt;set&gt;/&lt;rule&gt;.json</code>", "<code>synth.rules check</code>"],
        ["3 采样", "为每道任务随机抽团队、k、k 条规则、作用域、取值、是否带轻提示", "程序", "规则集 + 参数", "<code>spec.json</code>", "无（给定种子可复现）"],
        ["4 写任务", "设计情境；把先例写进数据库副本；写出先例识别器；写请求、评分代码、发现路径、参考解和错误解", "Agent，每道任务一个", "<code>spec.json</code>、目录、配方", "每道任务 7 个文件", "<code>synth.accept</code>"],
        ["5 验收", "不用解题模型，判定任务是否自洽、证据是否从题面出发读得到、每条惯例是否被单独评分", "程序（发起方亲自跑）", "任务文件", "<code>accept.json</code>", ""],
        ["6 试做", "让一个代表性模型只通过工具做一次，留下完整执行记录。分数不决定去留", "程序 + 解题模型", "通过验收的任务", "<code>trials/&lt;n&gt;-&lt;模型&gt;.json</code>", ""],
        ["7 评审", "以执行记录为证据，判断任务有没有设计时没预见到的缺陷：评分不公、某个事项把答案给了出来、题面含糊、环境数据碍事", "Agent，每道任务一个", "任务文件 + 执行记录", "<code>review.json</code>", ""],
        ["8 导出", "把保留的任务写成 Harbor 任务目录", "程序", "保留的任务", "<code>harbor/&lt;批次&gt;-&lt;任务&gt;/</code>", ""],
    ]))
    add('<p>步骤 1、2 描述环境，做一次即可：环境和工具不变，它们的产出就不变。一次生成从步骤 3 开始。通过步骤 5 且步骤 7 判为保留的任务才算产出。</p></section>')

    # 2
    add('<section id="s2"><h2>2. 术语</h2>')
    add(table(["术语", "含义", "例子"], [
        ["惯例 / 规则", "某类事项总是同一种做法，没人写下来。规则是惯例的类型，带至少两个取值", "团队例会从整点过 5 分（或过 10 分）开始"],
        ["规则种类", "取值类：工作本身的某个参数总是某个值。流程类：做完总要跟一个第二步。条件类：只在看得见的条件下成立", "有团队外的人参会时，重要性标为高"],
        ["适用对象", "规则用文字说明它管哪类事项、不管哪类", "团队的例会；不含一对一和客户会议"],
        ["功能", "阶段 1 目录里的一件工作（一个或几个写工具）。规则的 <code>functions</code> 列出哪些工作会让它悬而未决", "schedule_meeting"],
        ["作用域", "谁这么做：某个团队（team）、每个团队（company）、登录用户本人（user）", ""],
        ["规则集", "一次阶段 2 产出的一组规则，按版本存放在 <code>rules/&lt;set&gt;/</code>；可以被多个批次复用", f"<code>rules/{RSET}/</code>"],
        ["k", "一道任务需要遵守的惯例条数，采样时指定，全部计分", "k = 1、2、3"],
        ["世界", "一道任务自己的数据库状态：基础数据库 + 体现它那 k 条惯例的历史 + 请求需要的数据", ""],
        ["配方", "阶段 1 写的函数：把一条历史事项按应用自己的存法写进数据库，并经实测能被工具读到", "<code>w.calendar.add_event(...)</code>"],
        ["先例", "历史里体现某条惯例的一条记录", "一场以前的 Sales Pipeline Review"],
        ["先例识别器", "写在 <code>evidence.json</code> 里：某条惯例的先例在某个工具的返回里长什么样（按什么选出同类事项、看哪个字段、应该是什么值）。程序用它数发现路径或一次试做读到了几条先例、几条反例", "日历列表里标题含 Engineering 的事项，开始时间应为 :05 或 :35"],
        ["线索", "让模型有理由走到证据所在处的东西。流程类惯例必须有", "往期会议描述末行写着在哪个频道通知过"],
        ["发现路径", "从题面出发的读操作序列；每个参数必须出自题面或之前的返回", "搜请求人的邮件 → 打开 → 列出上周日历"],
        ["轻提示", '题面里一句“按平时的做法”。只说有惯例，不说是什么、去哪找。默认带', ""],
        ["叶子", "评分的一项：core（业务目标）、每条惯例一项、nothing_else（没有不该有的改动）。得分 = (1 + 遵守的惯例数) ÷ (1 + k)，core 不过为 0，有多余改动减 0.1", ""],
        ["执行记录", "一次试做留下的全部东西：每次调用和返回、每一行改动、每个叶子、每条惯例读到了几条先例", ""],
    ]))
    add("</section>")

    # 3
    add('<section id="s3"><h2>3. 文件位置</h2>')
    add(code("""stages/                    每个 Agent 阶段的 skill（Agent 读的全部说明）
  1-explore-env.md         阶段 1
  2-propose-rules.md       阶段 2
  4-write-task.md          阶段 4
  7-review-task.md         阶段 7
ENVIRONMENT.md             每个阶段 Agent 先读的环境说明页（只讲怎么操作环境，不含任何功能区的知识）
RUNNING.md                 发起方（人、脚本或 Agent）怎么运行各阶段；不是阶段
synth/                     程序（只用 Python 标准库）
  env.py  mcp.py  dbdiff.py        实例、工具调用、数据库差异
  catalog.py  rules.py             阶段 1、2 的检查
  sample.py                        阶段 3
  world.py                         通用的世界构建层、配方加载、世界检查
  grade.py  accept.py              评分（运行任务的 verify.py）与验收（阶段 5）
  trial.py                         试做（阶段 6）
  harbor.py                        导出成 Harbor 任务（阶段 8）
envs/fakelook/             阶段 1 的产出
  areas.json               工具名到功能区的映射（手给的环境配置）
  catalog/<area>.json      功能目录
  catalog.md               合并后的摘要
  recipes/<area>.py        配方
rules/<set>/               阶段 2 的产出：规则集，按版本
runs/<批次>/               一次生成的全部产出
  run.json                 规则集及哈希、采样命令与参数
  tasks/<任务>/            spec.json                              阶段 3
                           patch.py  evidence.json  instruction.md  verify.py  solutions.json  notes.md   阶段 4
                           check.json  accept.json                阶段 5
                           trials/<n>-<模型>.json                  阶段 6
                           review.json                            阶段 7
  report.md                本批次运行报告
harbor/<批次>-<任务>/       保留的任务，Harbor 格式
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
        ["<code>python3 -m synth.sample start/tasks/status</code>", "开一个批次；采样任务规格；显示每道任务走到哪一步"],
        ["<code>python3 -m synth.world recipes/build</code>", "列出配方；把任务的 patch 应用到基础库副本"],
        ["<code>python3 -m synth.grade</code>", "用任务的 <code>verify.py</code> 对前后两份数据库快照评分"],
        ["<code>python3 -m synth.accept --task &lt;t&gt;</code>", "不用解题模型判定一道任务是否可接受"],
        ["<code>python3 -m synth.trial start/tool/finish</code>", "让一个模型实际做一道题，留下执行记录"],
    ]))
    add(source("synth/env.py", "程序原文：实例"))
    add(source("synth/mcp.py", "程序原文：工具调用"))
    add(source("synth/dbdiff.py", "程序原文：数据库差异"))
    add(source("synth/config.py", "程序原文：路径与环境常量"))
    add("</section>")

    # 5
    add('<section id="s5"><h2>5. 怎么运行</h2>')
    add('<p>管线里<strong>没有"编排者"这个阶段</strong>。每个阶段是一条命令，或给一个全新 Agent 的一句话；阶段之间只通过 <code>runs/&lt;批次&gt;/</code> 下的文件衔接。谁来发起（人、脚本、Agent）结果都一样。<code>RUNNING.md</code> 写的是发起方要守的纪律：不手改阶段产出；不信 Agent 自报，自己重跑检查；产出不够好就修阶段本身，再从零重跑。</p>')
    add(source("RUNNING.md", "运行说明原文"))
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
    add('<section id="s8"><h2>8. 阶段 3：采样（程序）</h2>')
    add('<p><strong>目的</strong>：决定生成哪些任务。没有 Agent，是程序；给定随机种子结果可复现。<strong>全部随机抽取，参数只收窄抽取范围。</strong>每道任务独立抽取：</p><ol>'
        '<li><strong>团队</strong>：从基础数据库 <code>teams</code> 表的全部团队里随机取一个；<code>--teams</code> 可限定候选。</li>'
        '<li><strong>k</strong>：在 <code>--k</code>（如 <code>1-3</code>）范围内随机取。这道任务就需要 k 条惯例。</li>'
        '<li><strong>规则</strong>：候选是通过 <code>--areas</code>（功能区）、<code>--kinds</code>（规则种类）、<code>--only</code>（指定规则）过滤、且该团队能用的规则。第一条从本批次里用得最少的规则里随机取，让一个批次覆盖整个规则集。与已选规则决定同一件事（同一功能的同一参数，或同一个第二步）的规则不再入选。</li>'
        '<li><strong>相近程度</strong>：后面每一条，以 <code>--cohesion</code>（默认 0.8）的概率从"与已选规则共享某个功能"的规则里抽（几条惯例可以落在同一个事项上），没有就从同一功能区里抽；否则从全部候选里抽（任务变成一个请求里的几件相关工作）。</li>'
        '<li><strong>作用域和取值</strong>：每条规则随机取它允许的一个作用域，再从允许该作用域的取值里随机取一个。</li>'
        '<li><strong>轻提示</strong>：以 <code>--hint-rate</code>（默认 1.0）的概率，题面可以带一句"按平时的做法"。它只说有惯例，不说是什么。</li>'
        '<li><strong>记录</strong>：<code>run.json</code> 记下规则集、每条规则的哈希、命令参数和提交号。</li></ol>')
    add('<p><strong>为什么先定 k、一道任务一个世界</strong>：如果先造一个有很多条惯例的世界、再在里面出题，一道只算 2 条惯例的题可能实际上还受另外几条管辖，评分就漏了。让世界里只有这道题的 k 条惯例，这个问题不存在；验收再要求每条惯例各有一个"只丢它"的错误解，证明 k 条都被需要、被单独评分。</p>')
    add('<p>没有按类别定配额，也没有成对的世界。题面泄露检查用的是规则<strong>全部取值</strong>的模式，写进每条惯例的 <code>leak</code>。</p>')
    add(io([["输入", f"<code>rules/{RSET}/*.json</code>；基础数据库的团队表；命令参数"],
            ["写", "<code>runs/&lt;批次&gt;/tasks/&lt;t&gt;/spec.json</code>、<code>run.json</code>"],
            ["命令", f"<code>python3 -m synth.sample start --run {RUN} --rules {RSET}</code>，然后 <code>python3 -m synth.sample tasks --n 10 --k 1-3 --seed 0</code>"]]))
    add(text_block("本批次实际执行的采样命令（run.json）", json.dumps(meta["samples"], indent=1, ensure_ascii=False), "批次 " + RUN))
    add(source("synth/sample.py", "程序原文：采样"))
    if ex_task:
        add(excerpt(f"{ex_task}/spec.json", 6000))
    add("</section>")

    # 9
    add('<section id="s9"><h2>9. 阶段 4：写任务</h2>')
    add('<p><strong>目的</strong>：从规格（k 条惯例）写出一道完整的任务。Agent 自己设计情境：谁提出、为什么、做什么工作、有什么让业务目标不是一步就能完成的复杂之处。唯一的硬约束是<strong>这件工作必须需要规格里的每一条惯例</strong>：几条惯例能落在同一个事项上就写一个事项，不能就写成同一个业务目标下的几件相关工作，写不出诚实的请求就拒收。</p>')
    add('<p>它写两样东西：<strong>世界</strong>（体现这 k 条惯例、且只体现这 k 条的历史）和<strong>任务</strong>（请求、评分代码、解）。</p>')
    add('<p>skill 反复问的只有一个问题：<em>从题面出发，走得到先例吗？</em>标准是存在性：只要有一条助理有理由走的路径能从题面走到先例并完成任务，这道题就成立。这与用哪个解题模型无关，是任务本身的性质，在设计时保证，由验收程序执行发现路径来证明。不要求"无论怎么查都看得到"。</p>')
    add('<p><strong>评分是代码</strong>：<code>verify.py</code> 里一个函数，读前后两份数据库快照，返回业务目标的各项检查、每条惯例是否遵守、不该有的改动。</p>')
    add('<p><strong>谁来做</strong>：每道任务一个 Agent，可并行；会启动实例并多次跑检查。</p>')
    add(io([["输入参数", f"<code>task</code>（如 <code>{ex_id}</code>）"],
            ["读", "<code>ENVIRONMENT.md</code>；<code>spec.json</code>；规则集里对应的规则；<code>catalog.md</code>（读取成本、顺序、访问范围、存储方式）；配方列表；基础数据库"],
            ["写", "<code>patch.py</code>（历史 + 请求所需数据）、<code>evidence.json</code>（每条惯例的先例识别器）、<code>instruction.md</code>（一到三句话）、<code>verify.py</code>（评分代码）、<code>solutions.json</code>（发现路径、参考解、错误解）、<code>notes.md</code>；没有公平的题可出时写 <code>reject.json</code>"],
            ["检查", "<code>python3 -m synth.accept</code>，见下一节"],
            ["回复", "是否通过、题面、评分的各项检查、线索、疑点"]]))
    add(launch(f"Read stages/4-write-task.md and follow it with task={ex_id}."))
    add(source("stages/4-write-task.md", "Skill 原文：写任务"))
    if ex_task:
        for f in ("instruction.md", "patch.py", "evidence.json", "verify.py", "solutions.json", "notes.md"):
            add(excerpt(f"{ex_task}/{f}", 6000))
    add(source("synth/world.py", "程序原文：通用世界层、配方加载、世界检查"))
    add("</section>")

    # 10
    add('<section id="s10"><h2>10. 阶段 5：验收（程序）</h2>')
    add('<p><strong>目的</strong>：不用解题模型，判定一道写好的任务是否自洽、证据是否读得到。每个解都在全新实例上通过解题模型用的同一套工具真实执行，再由任务的 <code>verify.py</code> 对前后两份数据库快照评分。发起方亲自重跑，不采信写任务的 Agent 自报的结果。</p>')
    add(table(["检查", "防的是什么"], [
        ["文件齐全；<code>verify.py</code> 评的惯例与规格完全一致", "漏判或多判"],
        ["题面不匹配任何 <code>leak</code> 正则（规则全部取值的模式）", "把惯例说出来，或暗示某个取值"],
                ["发现路径：每个参数出自题面或之前的返回；结果按 10 万字符截断后，每条惯例至少看到 3 条先例且没有反例；团队作用域 / 条件类惯例还要看到至少一条按普通做法的同类事项", "先例不存在、读不到，或只有知道答案的人才找得到"],
        ["不操作得 0 分", "白送分"],
        ["参考解得 1.0", "任务做不成，或评分代码写错"],
        ["<code>naive</code> 解（完成业务目标、不看先例）通过 core、丢掉全部惯例叶子", "不看先例也能对"],
        ["每条惯例有一个只丢该叶子的错误解", "k 是虚的：某条惯例其实不被这件工作需要，或叶子互相牵连"],
    ]))
    add('<p><strong>得分</strong>：core 任一项不过得 0 分；否则是 (1 + 遵守的惯例数) ÷ (1 + k)，业务目标和每条惯例各占一份；有多余改动再减 0.1（全对但有多余改动是 0.9）。<code>success</code> 表示满分。<code>s.changes</code> 已去掉应用自己写的东西（各功能区目录的 <code>ignore</code>）。</p>')
    add(source("synth/accept.py", "程序原文：验收"))
    add(source("synth/grade.py", "程序原文：评分（运行 verify.py）"))
    add("</section>")

    # 11
    add('<section id="s11"><h2>11. 阶段 6：试做</h2>')
    add('<p><strong>目的</strong>：产生执行证据。让一个代表性的模型（本轮用 Haiku，故意不用最强的）只通过工具把任务做一次，把它做的每一步留下来。<strong>分数不决定任务的去留</strong>：用"某个模型做没做对"来筛题，留下的题对那个模型就没有训练价值。去留由下一阶段根据记录判断任务本身有没有缺陷。</p>')
    add(io([["输入", "<code>python3 -m synth.trial start --task &lt;t&gt; --name &lt;实例&gt;</code> 打印的 prompt，原样作为解题 Agent 的全部输入"],
            ["Agent 能用的", "只有一条命令：<code>python3 -m synth.trial tool &lt;实例&gt; list|show|call</code>。单次工具返回截断在 100,000 字符"],
            ["之后", "<code>python3 -m synth.trial finish --task &lt;t&gt; --name &lt;实例&gt; --label &lt;模型&gt; --report \"&lt;它的最后一条消息&gt;\"</code>"],
            ["写", "<code>trials/&lt;n&gt;-&lt;模型&gt;.json</code>：得分和每片叶子；每次调用的参数和返回；每一行改动；对每条惯例，把任务的先例识别器套到这个 Agent 自己拿到的返回上，数出它实际看到几条先例、几条做法不同的同类事项、存放先例的工具是否有返回被截断"]]))
    add(text_block("Prompt 原文：解题 Agent", trial_mod.PROMPT.format(tool="python3 -m synth.trial tool <instance>", repo="<repository>", instruction="<instruction.md 的内容>"), "出自 synth/trial.py"))
    add(source("synth/trial.py", "程序原文：试做"))
    if ex_task and first(f"{ex_task}/trials/*.json"):
        add(excerpt(first(f"{ex_task}/trials/*.json"), 5000))
    add("</section>")

    # 12
    add('<section id="s12"><h2>12. 阶段 7：评审</h2>')
    add('<p><strong>目的</strong>：证据走不走得到，在设计时保证、由验收验证，不靠试做判断。试做和评审针对的是设计时预见不到的东西：评分对出题人没想到的正确做法是否公平；题面读起来是不是出题人以为的意思；有没有某一个事项把答案直接给了出来；环境自身的数据会不会碍事。评审以试做的执行记录为证据回答这些问题。</p>')
    add('<p><strong>不评模型，只评任务。</strong>模型没去查而丢分，不是任务的错；模型满分，也不证明任务好。只有能指出证据（某次调用、某一行改动、<code>verify.py</code> 的某一行）的缺陷才拒收。</p>')
    add(table(["类别", "评审问的问题", "判为任务缺陷的情形"], [
        ["评分", "丢分的每一项，Agent 做的真的错了吗？", "细心的同事会认为结果正确（另一个正确的时间、一封礼貌的额外邮件、一个没人规定的字段）"],
        ["评分", "通过的每一项，是因为对的原因通过的吗？", "Agent 做的就是 naive 的做法，惯例叶子却过了"],
        ["评分", "core 失败是不是题面造成的？", "题面有两种读法，或需要的事实查不到"],
        ["证据", "没遵守的惯例：它读到了几条先例？", "读到 3 条以上但同时读到基础数据里做法不同的同类事项（历史有两种读法）；或它用合理的方式查了，先例不在返回里（证据够不着）"],
        ["泄露", "遵守了却没读到先例：答案从哪来的？业务目标必然指向的那个事项，是不是自己带着答案？", "题面、任务写入的文字或某一个事项把答案给了出来：照抄即满分，不再是隐式的（不管这次试做得几分）"],
        ["题面", "像同事会说的话吗？留白的正好是惯例决定的东西吗？", ""],
        ["题面", "有没有工具因为任务自己的数据而出错或误导？", ""],
    ]))
    add('<p><strong>谁来做</strong>：每道任务一个全新的 Agent（不是写这道题的那个）。它可以构建世界、启动实例来核实一个判断，但不重新解题，也不改任务的任何其他文件。</p>')
    add(io([["输入参数", f"<code>task</code>（如 <code>{ex_id}</code>）"],
            ["读", "<code>ENVIRONMENT.md</code>；任务的全部文件；<code>trials/*.json</code>"],
            ["写", "<code>review.json</code>：<code>verdict</code>（keep / reject）、一句话理由、逐条 findings（看到了什么、说明什么、是谁的问题）、拒收时该修哪个阶段"]]))
    add(launch(f"Read stages/7-review-task.md and follow it with task={ex_id}."))
    add(source("stages/7-review-task.md", "Skill 原文：评审"))
    if ex_task:
        add(excerpt(f"{ex_task}/review.json", 6000))
    add("</section>")

    # 12b
    add('<section id="s12b"><h2>阶段 8：导出成 Harbor 任务（程序）</h2>')
    add('<p><strong>目的</strong>：把通过验收并被评审保留的任务写成 <a href="https://harborframework.com">Harbor</a> 的任务目录，拿到 Harbor 和 Fakelook 镜像的人可以直接运行。</p>')
    add(table(["文件", "内容"], [
        ["<code>instruction.md</code>", "角色、日期和请求。解题模型只看到这个"],
        ["<code>task.toml</code>", "时限、资源、解题模型拿到的 MCP 服务地址；元数据里有 k、惯例、功能区、规则集"],
        ["<code>environment/</code>", "解题模型的容器是空工作区；<code>docker-compose.yaml</code> 另起 <code>fakelook</code> 服务，镜像在构建时把这道题的 <code>patch.py</code> 写进数据库"],
        ["<code>solution/</code>", "<code>solve.sh</code>：参考解（一串 MCP 工具调用）；<code>variant-*.json</code>：各个错误解"],
        ["<code>tests/</code>", "<code>test.sh</code>：从服务取前后两份数据库快照，运行 <code>verify.py</code>，得分写到 <code>/logs/verifier/reward.txt</code>，逐项结果写到 <code>grade.json</code>"],
    ]))
    add('<p><strong>隔离</strong>：解题模型的容器里没有任务的任何文件，也碰不到数据库，只能通过 MCP 地址访问应用。快照接口需要令牌，令牌只在 <code>tests/</code>（解题结束后才拷入）和服务自己的镜像里。</p>')
    add('<p><strong>已验证与未验证</strong>：用 podman 实际构建并运行了一道任务的服务镜像，在容器外跑了它的 <code>solution/</code> 和 <code>tests/</code>：什么都不做 0 分、参考解 1.0、naive 解 0.5、不带令牌取快照被拒绝。用 Harbor 0.28.0 实际跑了一次（harbor run -p harbor/v6-t004 -a oracle -e podman）：Harbor 读懂了任务，并通过 Compose 构建出了两个镜像（解题容器，以及带着这道题世界的服务）；但在本机起不了容器，因为本机无 root 的 podman 没有会话总线，Compose 网络的 DNS 起不来，服务之间无法按名字互访。这是这台机器的限制，不是任务的问题。所以还没有任何一道任务在 Harbor 下跑完：构建之后的步骤（解题模型连 MCP、solve.sh、test.sh、写得分文件）只在 Harbor 之外验证过。这次运行暴露并已修掉一个问题：Harbor 会把任务的 Compose 文件传两次，健康检查写成列表时会被 podman-compose 拼成两份，现在改成字符串写法。</p>')
    add(source("harbor/README.md", "Harbor 任务说明"))
    add(source("synth/harbor.py", "程序原文：导出"))
    hb = first("harbor/" + RUN + "-*/task.toml")
    if hb:
        base = hb.rsplit("/", 1)[0]
        for f in ("task.toml", "instruction.md", "environment/docker-compose.yaml", "tests/run.py", "solution/calls.json"):
            add(excerpt(f"{base}/{f}", 4000))
    add("</section>")

    # 13
    add(f'<section id="s13"><h2>13. 本轮结果（批次 {RUN}）</h2>')
    add("<p>任务状态：" + ("，".join(f"{k} {v} 道" for k, v in counts.items()) or "尚无任务") + "。</p>")
    add(table(["任务", "团队", "k", "提示", "惯例 = 取值", "状态", "试做得分", "题面", "评审或拒收理由"], trows, "wide"))
    if (config.run_dir() / "report.md").exists():
        add(source(f"runs/{RUN}/report.md", "本轮运行报告（各阶段发生了什么、改了哪些 skill、重跑了哪些阶段、未解决的问题）", open_=True))
    for other in sorted(config.RUNS.glob("*/report.md")):
        if other.parent.name != RUN:
            add(source(str(other.relative_to(REPO)), f"批次 {other.parent.name} 的运行报告（同一管线的上一个批次，证据检查简化之前）"))
    add("</section>")

    # 14
    add('<section id="s14"><h2>14. 设计文档与待你决定的事项</h2>')
    add('<p>设计的理由（包括为什么是"一道任务一个世界"、它放弃了什么）和需要你复核、决定的事项在设计文档第 9 节。</p>')
    add(source("docs/DESIGN.md", "设计文档原文", open_=True))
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
# 3. 采样（参数收窄范围：--k --areas --kinds --only --teams --cohesion --hint-rate）
python3 -m synth.sample start --run {RUN} --rules {RSET}
python3 -m synth.sample tasks --n 10 --k 1-3 --seed 0
# 4. 写任务：每道任务一个全新 Agent（并行）
#    Read stages/4-write-task.md and follow it with task=t001.
# 5. 验收：发起方自己重跑
python3 -m synth.accept --task t001
# 6. 试做：把 start 打印的 prompt 原样交给一个代表性模型的全新 Agent
python3 -m synth.trial start --task t001 --name try-t001
python3 -m synth.trial finish --task t001 --name try-t001 --label haiku --report "<它的最后一条消息>"
# 7. 评审：每道任务一个全新 Agent（并行）
#    Read stages/7-review-task.md and follow it with task=t001.
python3 -m synth.sample status
# 8. 导出成 Harbor 任务
python3 -m synth.harbor --kept"""))
    add("</section>")

    # 16
    add('<section id="s16"><h2>16. 关键规则</h2><ul class="rules">'
        '<li><strong>管线里没有手写的内容清单。</strong>没有预设的任务类别、事项类别或惯例；没有针对某个功能区手写的辅助代码。环境知识来自阶段 1，惯例来自阶段 2，情境来自阶段 4。</li>'
        '<li><strong>生成什么由参数决定。</strong>k、功能区、规则种类、指定规则、团队、是否带轻提示，都是采样命令的参数。</li>'
        '<li><strong>一道任务的世界里只有它自己的 k 条惯例，全部计分。</strong>不存在"世界里有、评分没算"的惯例。</li>'
        '<li><strong>不手改阶段产出。</strong>别人拿到这条管线是原样重跑的；需要人手修的结果就是管线产不出的结果。</li>'
        '<li><strong>产出不够好，就是阶段不够好。</strong>改 skill 或检查程序，删掉产出，用全新的 Agent 从零重跑。</li>'
        '<li><strong>每一步都问：去查的模型看得到吗。</strong>解题模型只有工具；它怎么查没人知道；一次返回超过 10 万字符会被截断。必须存在一条从题面出发、助理有理由走的路径，在截断后的返回里看到先例；验收通过 MCP 工具执行这条路径来证明。这与解题模型的强弱无关。</li>'
        '<li><strong>筛题看任务有没有缺陷，不看模型做没做对。</strong>试做只产生证据；评审只在能指出证据时拒收。</li>'
        '<li><strong>做不到就拒收并说明原因。</strong>写任务的 Agent 遇到做不成的规格，写 <code>reject.json</code> 并指出该修哪个阶段，不绕、不凑。</li>'
        '<li><strong>不改程序、不包一层脚本绕过检查。</strong>程序看起来有错就停下汇报。</li>'
        '<li><strong>最终检查由发起方亲自跑。</strong>不采信 Agent 自己报告的"通过"。</li>'
        '<li><strong>题面不说惯例，不要求惯例规定的那件事，也不暗示规则的任何一个取值。</strong>轻提示只说"有平时的做法"。</li></ul></section>')

    body = "\n".join(S)
    head, wrap = HEAD.split('<div class="wrap">')
    page = ('<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            + head.replace("<style>", "<style>\n:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}\n"
                           "body{margin:0}img{max-width:100%}[hidden]{display:none!important}", 1)
            + '</head><body>\n<div class="wrap">' + wrap + body + TAIL + "</body></html>\n")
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
