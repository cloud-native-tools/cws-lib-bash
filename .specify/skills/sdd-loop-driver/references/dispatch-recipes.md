# Dispatch Recipes — 五大执行机制命令形态（sdd-loop-driver）

> 本文件是宿主 agent 驱动阶段子代理的**操作手册**：本地拓扑用 **fork 承载**（同族 `qodercli` 子进程经 `.specify/scripts/stage-runner.sh`；异构 agent 用 subprocess 承载），远端拓扑用外部 agent CLI；全部命令形态自包含可用，不依赖任何框架文档（对撰写底稿的引用仅为溯源注解）。所有路径、用户名、别名均为入口参数占位——机制零硬编码。
>
> **委派化声明（2026-10-16 裁定）**：与配方真源 `.specify/shared/workflow/external-dispatch-recipes.md` 同型的机制段已坍缩为引用；本文件保留 **loop-driver 特有差异面**（心跳机制、脱离形态权威落点、阶段链与收尾编排）与对真源的引用——单一事实落点，重复即漂移。

## Preflight — 前置检查（引用 run-agent 公用承载；U0 与 U1 之间）

> 五族前置检查表与失败处置链已上收至 `.specify/skills/internal/run-agent/references/dispatch-preflight.md`（2026-10-16 上收，本表唯一权威落点在彼处）——检查先于 U1 派发；结论（逐项 ok / fail / uncertain）以**每项 ≤3 行摘要**写入该线状态脊的前置检查段。⑤ fail（`.specify/` 缺失/退化）handoff sdd-project-setup（缺失=install、退化=refresh）的软协同语义随表迁移；①②③ fail 停线上送、④ uncertain 列待补清单的处置链同见该文件。

## Recipe 0 — 断点探测（Breakpoint Probe）

派发前探测目标项目当前所处 SDD 阶段，未声明阶段时**必须探测、禁止猜测**。命令形态（三信号：分支名 / 近期提交 / specs 目录）见 `.specify/shared/workflow/external-dispatch-recipes.md` § Recipe 1——本配方坍缩为引用。

两条本技能纪律保留：三信号与终态权威文档路径一起判定续跑阶段，判定结果写入该线状态脊；必须覆盖收尾场景——review 已完成、只剩合并时直接进入收尾配方（Recipe 4）。

## 本地原生拓扑（默认：入口未给 host+path）

本地拓扑不使用 SSH/`su`。目标项目按 SKILL.md § U0 与 `.specify/shared/workflow/target-resolution.md` 解析：强依赖 `.specify/`，从显式路径/会话 cwd **向上搜索**最近的合法 `.specify/` 根；找不到就拒绝执行并 handoff `sdd-project-setup` / 提示 `specify init`。

**并发承载（FR-035 / C-094）**：并发的承载 MUST 是**独立子进程**，且仅有两类合法形态；宿主内建 Agent 扇出（in-process subagent）路径 **BANNED**（既不是缺省、也不是降级选项）：

- **FORK 承载（同族缺省）**：每个并发单元/阶段是一个**独立的 `qodercli` 子进程**，经 `.specify/scripts/stage-runner.sh` 启动——prompt 经 stdin 传入、输出以 `--output-format stream-json` 流式落盘、完成以阶段哨兵判定。进程池上限取宿主 `nproc` 的**运行期读数**（MUST NOT 写成常量）；请求并发度取阶段/运行声明；实际进程数 = min(请求值, nproc 读数, 槽位上限)。命令形态见本文件 Recipe 2（本地与远端同构）。
- **SUBPROCESS 承载（异构 agent）**：当并发单元由与 `qodercli` 不同族的 agent CLI 执行时，由**该 agent 自身 CLI 的独立子进程**承载，并与 FORK 承载满足同一判据：独立进程、逐单元派发/返回区间（最大重叠数即 effective）、完成以哨兵或退出记录判定；MUST NOT 因族差异回落到宿主内建扇出。
- **in-process 路径不是承载**：同一进程内的 subagent 共享一个进程与一个 CPU 核，扇出只会把单核跑满；该路径 MUST NOT 被计为满足「并行派发」条件，也 MUST NOT 在派发记录中被写成并发机制。无进程承载能力时，登记串行并给出具名理由码（`host-no-parallel`，证据为该次运行的能力探针读数），MUST NOT 声称并行。

**analyze 波（FR-034）**：`analyze` 阶段默认 **N 个并发 SDD Analysis Worker**（`agents/sdd-analysis-worker.agent.md`），N 取自阶段团队配置 / 状态脊 `agent_concurrency_requested`。三件事与并发同时成立，缺任一项判红：

- **(a) 读域互斥（文件级）**：每个 Worker 的读域在派发前逐条声明为**文件级**路径集；同一路径出现在两个并发 Worker 的读域里（读域相交），即**派发前判红**，不得靠运行时避让。
- **(b) 确定性归并**：N 份 findings 由一条确定性规则归并为单一报告——先按声明的读域次序分节，节内按 finding id 的字典序；跨 Worker 的重复 id 按「先声明先得」破平，并保留一条指向被抑制副本的指针；MUST NOT 依赖返回时刻。
- **(c) 记录面**：记录 `requested` / `effective` / `effective_reason` 三元组（`effective` 取逐 Worker 派发/返回区间的最大重叠数，缺失区间记 `not_evaluated`），并记录每个 Worker 的 `executor_id` 与其 verdict 的 `verifier_id`。

**派发与等待**：

- **派发**：fork 承载把 `stage-prompts.md` 的三段骨架经 `stage-runner.sh` 以 stdio prompt 传入（上下文较大时先落一份 brief 文件并让子代理读取）；subprocess 承载按异构 CLI 的等价形态发起。
- **等待**：fork 子进程与远端 runner 同规——按 `watch-model.md` 的信号源/窗口/正证据/哨兵监听（退出记录、PID、心跳、日志尾行），不适用「同步返回即阶段结束」的旧读法。
- **状态与校验**：U2 派发前写状态脊；返回后按 U4 独立校验（校验者仍不是执行子代理）。失败/超时按 U5 的重试与上送规则处置。
- **多线**：宿主支持并行进程承载时按线并行；否则串行，一线一状态脊。
- **边界**：本条只约束**阶段派发与并发承载**；`/speckit.analyze` §5.5 的只读验证波是 worker 派发，按同一承载规则（fork / subprocess）执行，MUST NOT 用宿主会话创建 API（`create_chat_session` 等）。

## 阶段子代理预算与分段（Stage Subagent Budget & Bounded Dispatch）

- **测试入口（FR-036）**：任何测试执行 MUST 经 `.specify/scripts/bash/run-tests.sh`（缺省 xdist 形态；测试路径与其余参数原样转交，单测调试同样走 runner）；派发 brief MUST NOT 包含直接调用解释器级测试命令（裸测试 CLI 或 `-m` 模块入口）。
- **默认预算**：阶段执行子代理的 `run-turn-budget` 统一为 **500**（owner：阶段执行角色族 `agents/sdd-<stage>-<role>.agent.md`；2026-10-22 由 40 上调至 120，2026-11-05 在 1M-context 运行档下由 120 上调至 400，2026-11-06 统一为 500）。预算变更属 source change，必须同步 agent 模板、`.specify/agents/templates/` 镜像与各工具 render。
- **有界分段**：大阶段（implement >40 任务，或契约 >80 条）MUST 拆成 **~10 任务/包（每包 ≤16）**，并发上限取运行期槽位上限（读 `.specify/shared/declarations/facts/concurrency-slot-and-reserve.yaml` 的 `slot_cap_default` 并与天花板取 min；本文件不写数字）；多个写包时声明 `write_isolation=worktree`，写 agent 各占 child line + 独立 worktree，集成交给既有 integration queue 串行合入；每包在状态脊写 `part_scope` 与 checkpoint，子代理回传 `PARTn-DONE` 或 `ANOMALY`；每包独立校验通过后才计入 U4。禁止把整个大阶段压在一次派发里。
- **输出纪律**：子派发 brief MUST 要求执行者用工具**分段写文件**（每次 Write/Edit 一部分），禁止在一个回复里输出整段实现或整份测试；每段回传改动清单、测试计数、提交哈希。这样同时规避 output-token 上限。
- **状态字段**：状态脊记录 `turn_budget`、`sub_dispatch`、`part_scope`、`checkpoint`；预算耗尽/输出上限属 U5 预算触顶，按卡死处置上报，不得伪完成。
- **决策块（决策 backed 派发，owner 按指针）**：阶段派发实施一个已记录决策时，载荷 MUST 携带 `decision_block`（任务权威内容，不是第八个角色字段）；块的五个字段、确认与实施回执义务归 `.specify/shared/definitions/decision-definitions.md` § 传递与实施——按指针抵达，本文件不复述。

## Recipe 1 — 阶段提示词文件（Stage Prompt File）

每阶段把完整指令经 heredoc 写为远端文件（不内联进命令行）。落盘命令形态见 `.specify/shared/workflow/external-dispatch-recipes.md` § Recipe 2——本配方坍缩为引用。

两条本技能纪律保留：提示词三段骨架（背景与权威文档 / 执行要求 / 完成尾标与回传契约）见 `stage-prompts.md`——骨架内容是本技能的编排本体；反嵌套红线义务真源在 run-agent 派发治理（`.specify/skills/internal/run-agent/SKILL.md`），派发前自检涵盖本配方。

## Recipe 2 — Runner 脚本与派生（Runner & Derivation）——**正证据四件套差异面**

> **使用面（FR-035 / C-094）**：`stage-runner.sh` 不只是远端机制——**本地缺省阶段派发同样以它作为 FORK 承载**（同族 `qodercli` 子进程；prompt 经 stdin、`--output-format stream-json`、完成以阶段哨兵判定；进程池上限取运行期 `nproc` 读数，不固化）。宿主内建 in-process subagent 路径 BANNED，不作为并发承载；异构 agent 走 SUBPROCESS 承载（该 agent 自身 CLI 的独立子进程）。

基础 runner 形态见 `.specify/shared/workflow/external-dispatch-recipes.md` § Recipe 3。**2026-10-20 起，逐阶段 `sed` 派生旧形态被 `.specify/scripts/stage-runner.sh` 取代**（单点可测试、消除每阶段副本漂移）：runner 是参数化单阶段进程，不自行 detach，由 Recipe 3 的 `nohup` 形态启动。旧 `sed` 形态仅作历史注记，MUST NOT 再用于新派发。本技能差异面——**pid / status / log / heartbeat 正证据四件套**（无人值守长跑的完成判定与存活判定都依赖它们；模型见 `watch-model.md` §2）以及 stream 证据对：

```bash
bash <skill-dir>/scripts/stage-runner.sh \
  --cli "<cli>" --cli-args "<cli args>" \
  --project-dir "<project-dir>" --prompt-file "<prompt-file>" \
  --sentinel "<STAGE>-DONE" --line "<line>" --stage "<stage>" \
  --state-dir "<state-dir>" --mode auto --detached yes
```

要点：

- **stream 模式（默认）**：runner 以 `--output-format stream-json` 调用 CLI，逐行写 `raw-<line>-<stage>.jsonl` 与接收时间戳 sidecar `raw-<line>-<stage>.ts.jsonl`，经 `derive-live-log.py` 增量派生 `log-<line>-<stage>.log`；CLI stderr 单独落 `runner-log-<line>-<stage>.log`，不混入 raw。原始流与派生日志都保留为 U4/U5 证据。
- **退出记录是完成的主事件**：`status-<line>-<stage>` 原子写入 `exit=<rc> at=<epoch> sentinel=<0|1> ... progress=stream|buffered|degraded detached=yes|no`；驱动者优先读退出记录，而不是猜测进程状态。
- **PID 文件是存活的唯一权威**：`pid + start token` 供 `kill -0`、僵尸检测与 PID 复用校验。禁止用 `pgrep -c` 计数推断存活或完成（零匹配陷阱见 `watch-model.md` §7）。
- **归属信封只走旁路**（064）：日志正文零改动；`log-<line>-<stage>.log.meta.jsonl` 在启动与终止各追加一条 JSON（终止条含 `sentinel_seen`/`exit`）；`prompt-<line>-<stage>.md.meta.json` 是派发前写入的静态信封。哨兵仍是日志最后一个非空行。
- **心跳只证明 runner 外壳活着**：心跳循环以 `kill -0 "$runner_pid"` 为条件，外壳死亡即停跳。子代理是否卡死仍由阶段 deadline 判定。
- **日志最后非空行**是哨兵判据；buffered 模式下日志在退出前静默属预期，由退出记录提供提前事件。
- **降级**：CLI 不支持 stream-json 时 `progress=degraded reason=cli-lacks-stream`；派生失败先 `--finish` 恢复、再 buffered fallback；皆无则 `sentinel=0`（INCOMPLETE，绝不伪完成）。
- **未脱离**：`--detached no` 时 status 另写 `unprotected=true` 与风险原因，不计为受保护运行。

### Hook 事件补充（Qoder CLI Stop hook，推荐）

在正证据四件套之外增加一个**提前完成信号**（不改变权威判定）。runner 创建每阶段 FIFO 与 settings，qodercli 用 `--settings` 注入 Stop hook；hook 先原子写 `hook-event-<stage>.json`，再尽力写 FIFO：

```bash
mkfifo "$dir/hook-done-$line-$stage.fifo"
cat > "$dir/hook-settings-$line-$stage.json" <<'JSON'
{"hooks":{"Stop":[{"hooks":[{"type":"command",
  "command":"/abs/path/hook-stop.sh","timeout":5}]}]}}
JSON
HOOK_EVENT_DIR="$dir" HOOK_STAGE="$stage" HOOK_FIFO="$dir/hook-done-$line-$stage.fifo" \
  "<cli>" -w "<project-dir>" --permission-mode auto \
  --settings "$dir/hook-settings-$line-$stage.json" \
  -p "$(cat "$dir/prompt-$line-$stage.md")" > "$log" 2>&1
```

- hook 事件只产生 `hook=observed`；退出记录/哨兵仍是权威。正常完成时 hook 缩短等待，API 崩溃时 Stop 不触发、由 status/exit 记录判 FAILED。
- 模板：`.specify/scripts/hook-stop.sh`；本地/远端模型与故障矩阵见 `watch-model.md` §11–§12。

## Recipe 3 — 脱离模式派发 + 统一监听（Detached Dispatch & Unified Watch，远端缺省形态）——**nohup 权威落点**

**让子代理在后台自己跑，驱动者用长轮询窗口监听**——派发连接断开不中断子代理，等待期间不消耗模型回合。本形态是 loop-driver 实测独有差异面（analyze H-04 裁定：权威落点在本文件，不迁配方真源）；监听规则本体见 `watch-model.md`，本节只给命令形态：

```bash
# 0) 每主机一次：上传 watcher（与 runner 同一执行身份）
ssh <alias> "cat > /home/<run-user>/watch-target.sh" < <skill-dir>/scripts/watch-target.sh
ssh <alias> "chmod +x /home/<run-user>/watch-target.sh"

# 1) 远端侧脱离派发：nohup 使 runner 脱离 ssh 会话存活；
#    runner 的 stdout/stderr 在 su -c 内层落 runner-log（归属 run-user）；
#    CLI 输出由 runner 内层再重定向到 log
ssh <alias> "nohup su - <run-user> -c 'bash /home/<run-user>/run-<line>-<stage>.sh > /home/<run-user>/runner-log-<line>-<stage>.log 2>&1' < /dev/null > /dev/null 2>&1 &"

# 2) 每个监听窗口：一次 ssh（与 runner 同一执行身份），命中终止判定或窗口到期即返回
#    （工具超时设为 window+deadline-grace+30s）
ssh <alias> "su - <run-user> -c 'bash /home/<run-user>/watch-target.sh \
  --label <line> --pid-file /home/<run-user>/pid-<line>-<stage> \
  --status-file /home/<run-user>/status-<line>-<stage> \
  --log /home/<run-user>/log-<line>-<stage>.log \
  --sentinel <STAGE>-DONE --heartbeat /home/<run-user>/heartbeat-<line>-<stage>.log \
  --deadline-epoch <stage_deadline_epoch> --window 200 --interval 3 \
  --deadline-grace 120 --iter <run_id>-w<NN>'"
```

要点：

- **脱离（detached）优先于前台**：`nohup … &` 让远端进程独立于 ssh 连接存活；派发命令立即返回，驱动者随后发起独立的监听窗口。简化变体（本地 ssh 后台 `ssh … "su - …" > 本地日志 2>&1 &`）仅适用于短阶段且连接稳定时——连接断开会杀掉子代理，故**缺省用脱离形态**。派发记录 MUST 写 `detached=yes|no`；遗漏 `nohup` 或 `< /dev/null` 时记 `detached=no`，status 另写 `unprotected=true` 与风险原因，不计为受保护运行。
- **外层三重重定向必须**：`nohup` 任务本体之外再带 `< /dev/null` 并把 ssh 通道的 stdout/stderr 重定向（`> /dev/null 2>&1`）——缺省时后台任务继承 ssh 通道的 stdio，本地 ssh 挂起直到超时（实测 2026-10-16：每次派发白烧一次 2 分钟本地超时，进程虽照常启动但驱动者节拍被打断）。runner 自身的 stdout/stderr 在 `su -c` 内层落 `runner-log`，保证归属 run-user 可读。
- **监听机制阶梯（`watch-model.md` §4）**：长轮询窗口缺省 → 宿主原生通知仅作补充（且不得结束驱动者会话）→ 间隔轮询回退；**禁止**独立 `sleep N` 回合空等。
- **窗口到期 ≠ 阶段超时**：watcher 返回 `RUNNING`（退出码 10）时立即发起下一窗口，不做 agent 侧等待；只有 `TIMEOUT`（阶段 deadline）进入 U5。这条把「监视器零匹配/窗口到期误判超时」与真正的阶段超时分开（2026-10 实测缺陷：`pgrep -c` 零匹配先输出 0 再被 `|| echo 0` 追加第二个 0，导致 clarify 已完成仍被误判超时）。
- **监听签名唯一（宿主重复调用保护）**：每个监听窗口 MUST 在命令文本中携带字面量 `--iter <run_id>-w<NN>`，`NN` 逐窗口递增；连续两次监听命令不得字节相同。令牌不能用 `$(date +%s)`/`$$`/`$RANDOM` 之类运行时展开——宿主在命令执行前比较字面签名，展开不改变签名。规则 owner：`watch-model.md` §3.2。
- **TIMEOUT 不是终止命令**：watcher 在 deadline 后继续采样 `--deadline-grace` 秒（缺省 120s），晚完成会重判 `DONE`/`FAILED`。收到 `TIMEOUT` 后驱动者 MUST 先做 `--once` 最终快照；`pid=alive` + `heartbeat=fresh` 时不得仅凭 TIMEOUT 停线/杀进程；停线须用户显式决定并保留 worktree/status/log。
- **正证据优先**：每轮一次读取退出记录 → PID 存活 → 日志尾行 → 心跳 mtime；进程消失、日志静默、`pgrep` 零匹配都**不是**完成。心跳只证明 runner 外壳活着，与 PID 一起看。
- **多线批查**：一个窗口一次 ssh 检查多条线（`--manifest` 模式），任一线终止即返回全部线快照，**判定仍逐线独立做**；输出只保留判定行与必要证据，哨兵未现且进程存活时无需更多输出。
- **观察面纪律（底稿注解：External Dispatch Visibility Contract，`subagent-definitions.md`）**：禁止**缓冲至退出**式派发——`qodercli -p "<prompt>" > agent.log 2>&1 &` 这种「输出缓冲到进程退出才落盘」的形态让运行期零可见性，是明令禁止的反模式。`stage-runner.sh` 缺省用 `--output-format stream-json`：raw 落盘、live log 增量增长，退出记录与窗口监听仍以哨兵/退出记录为准；CLI 不支持时降级 buffered 并记 `progress=degraded`（efficiency-model §4）。
- 终止判定 `DONE` / `INCOMPLETE` → 独立校验（见 stage-prompts.md）；其余终止判定 → U5；通过则派发下一阶段（回到 Recipe 1/2/3）。

### 回退轮询（一次性状态快照）

无法起阻塞窗口时才用；每条快照命令 MUST 以字面量迭代令牌开头并在输出中回显，连续两次不得字节相同（规则 owner `watch-model.md` §3.2）：

```bash
POLL_ITER='<run_id>-p<NN>'
ssh -o BatchMode=yes <alias> \
  "echo POLL iter=$POLL_ITER at=\$(date -u +%FT%TZ); date; \
   echo ---status---; cat /home/<run-user>/status-<line>-<stage>; \
   echo ---git---; su - <run-user> -c 'git -C <project-dir> log -1 --oneline'"
```

禁止形态：`sleep N; ssh …` 原样连发（2026-10-25 宿主判重的直接来源）；需要跨多个窗口等待时改用 `watch-target.sh --window` 并逐窗口递增 `--iter`。

### Hook + SSH 远程窗口（推荐补充）

- **本地 watcher**：在原命令上加 `--hook-done "$dir/hook-event-$stage.json" --hook-fifo "$dir/hook-done-$line-$stage.fifo"`；hook 到达即缩短当前窗口，判定仍回到本条的正证据链。
- **远端 watcher**：每个窗口一次 ssh，在 run-user 侧长读 FIFO/done（工具超时 = window + 30s）：

```bash
ssh -o BatchMode=yes <alias> \
  "su - <run-user> -c 'bash --noprofile --norc -c \
    \"bash /home/<run-user>/watch-hook.sh <stage> <window> <deadline> \
      /home/<run-user>/hook-done-<stage>.fifo \
      /home/<run-user>/hook-event-<stage>.json <run_id>-w<NN>\"'"
# 事件或 HOOK_TIMEOUT 返回后，再跑一次远端 watch-target.sh --once 取权威判定
```

- SSH 断开不杀远端进程；下一窗口先查 `done.json`（check-before-wait）再读 FIFO，断开不丢事件。远端命令统一 `bash --noprofile --norc` 并重定向 stderr；只解析最后一行/数字，空输出 = UNKNOWN，绝不当作 0/完成。
- 多线：线数少每线一个 SSH 长读；线数多把所有 hook 追加到单一 `hook-events.log`，本地用一条 `ssh … "tail -F -n 0 …"` 流式读取并按 `line/stage` 路由；manifest 模式不消费 hook 参数。
- 观测侧故障矩阵（pgrep 零匹配、作用域、登录噪声、共享目录误删、hook 未触发、进程消失≠完成）见 `watch-model.md` §12。

## Recipe 4 — 阶段链与收尾（Stage Chain & Closure）——编排本体

- 阶段链固定顺序：`requirements → clarify → plan → tasks → checklist → analyze → implement → review`（2026-10-17 修订：纳入 checklist/analyze 质量门——无人值守循环执行完整版流程，日常手动开发常省略的非必须命令一律必经）；每阶段完成哨兵 = 大写阶段名 + `-DONE`（如 `PLAN-DONE`、`CHECKLIST-DONE`、`ANALYZE-DONE`）。尾标是完成的必要条件，充分条件由独立校验补齐。
- **U3→U4 接线**：U3 的终止判定决定去向——`DONE` / `INCOMPLETE` 进 U4 独立校验（`INCOMPLETE` 按伪完成处理）；`ANOMALY` / `FAILED` / `DEAD` / `TIMEOUT` / `NO_SIGNAL` 直接进 U5。U4 通过后才派发下一阶段。
- **快车道裁决点（tasks U4 之后、checklist 派发之前）**：入口携带字面量 `fast-lane=opt-in` 时，驱动在该点调用 `.specify/scripts/admission-check.py`（七判据与接口 owner：`references/efficiency-model.md` §1.2），把 E1 准入记录写入状态脊后再决定下一派发：
  - `decision=fast-lane` → 跳过 `checklist`，在状态脊与收尾标记 `checklist=skipped(fast-lane)`，随后派发 `analyze`（快车道保留 analyze 与 review，见 efficiency-model §1.6）；下游 implement/review 提示词携带 `references/stage-prompts.md` 的快车道条件块。
  - `decision=full-chain`（含任一判据 fail 或无法证明）→ 照常派发 `checklist`，完整链不变。
  - **回退序列**：录取后判据失效或后续阶段发现新事实时，写状态脊 `reversion{trigger,evidence,at}` → 回退完整链 → 在适用位置补派 `checklist` → 若 `analyze` 已通过，补派后重过 `analyze` 一次 → 继续完整链；回退不得静默（efficiency-model §1.5）。
  - 缺少 E1 准入记录时 MUST NOT 声称快车道；063 自身走完整链（efficiency-model §1.7）。
- **两槽位测试预算时序（owner: efficiency-model §2）**：implement 派发前先把 `baseline` E2 行写入 `$STATE_SPINE`（`run-tests.sh --names-out` 全量、名称级失败名单），implement 内不再运行第二次全量。中间阶段与 review 只跑 `targeted-set-v1` 定向集并把 E3 `stage-status` 行写入 `EVIDENCE_DIR`。`review` 通过之后、合并之前由驱动执行 `closure`：全量 `--names-out` + `comm -13` 名称级比较，追加到**同一状态脊**并审计：
  `python3 <skill-dir>/scripts/audit-test-budget.py --spine "$STATE_SPINE" --spec-dir <spec-dir> --stage-check closure`；
  收口摘要必须含 `baseline:1 closure:1`、`stages=N complete=N`。槽外全量只能以 `out-of-slot-exception` 记录原因与证据；收口修复重跑记 `in-slot-rerun`（不另开槽）；收口修复重入携带 `baseline_slot=skip(closure-repair)`。远端 `spine_write_mode=transport` 时，执行侧只写 `<spec-dir>/test-evidence/implement.jsonl` 传输行，驱动在 closure 前按 TB-03 合并进状态脊并记 `merge_source`/`merged_at`。
- **Plan 只小修约束（owner: efficiency-model §3）**：`plan` U4 通过时在状态脊登记 `plan_constraint=active`、`activated_at`、`plan_commit` 与 `approved_baseline_commit`（初始 = `plan_commit`），下游四阶段提示词携带只小修块。每个下游阶段 U4 先跑 `audit-plan-changes.py --repo --base <stage-base> --head HEAD --plan-owned … --declarations <file>`，按最终 diff 把触碰分类为 `minor`/`substantive`/`undeclared`；`undeclared` 或 `substantive` 先判门失败，再按 (a) 完整 plan 重审 + 一次 U4 复验、或 (b) 四要素上送分流。`requirements.md` 在门内变更时，在下一个依赖基线的 U4 前写 E4 `rebaseline_events[]` 并更新最新 `approved_baseline_commit`；未提交/不可定位不得 re-anchor，受影响改动按 (b)。**重入**：从状态脊恢复 `active`/`activated_at` 后再派发，不得依赖会话记忆。
- **质量门编排（checklist / analyze 两门位于 tasks 与 implement 之间）**：
  - **checklist 门**：产物 = `REQUIREMENTS_DIR/checklists/` 新增清单文件；清单项的满足判定不在本门裁决——由 implement 阶段的 checklist 豁免门接管（子代理按 G5 默认纪律自行裁决，waiver 记录进 waivers.md）。
  - **analyze 门**：产物 = findings 报告正文（只读命令，不产新提交）；门判据 = 报告中 CRITICAL/HIGH 发现为零或已处置。
  - **回环规则（两门同构，一轮有界）**：门发现的问题回上游阶段修复（checklist 项失败 → 重派 plan 或 tasks；analyze CRITICAL/HIGH → 重派 requirements/plan/tasks 对应修复）后重过该门，同一门最多回环一轮；第二轮 checklist 仍未过 → 豁免放行并记录进状态脊；第二轮 analyze 仍有 CRITICAL/HIGH → **无人值守线自主修复续环**：按该轮裁决建议继续上游修复并重跑 analyze，直至 C/H 归零；该回环只受 U5 卡死处置约束（阶段 deadline / 重试上限 / 预算触顶），不再以「中断等待用户确认」为边界（2026-11-10 用户裁定，规则 owner 见 `confirmation-gates.md` § Decision gate 的 Analyze-gate exception；交互式运行仍可停线上送）。
- **合并收尾（git 状态判定，不设哨兵）**：本步即收口的执行侧——提交 / 合并 / 推送的**步骤与报告字段**由 `.specify/shared/workflow/artifact-commit-step.md` § Close-out 拥有（按指针抵达，本节不复述）。指针只给出序列，**不授予新权限**：声明的策略未授权推送时，本次收尾仍止于本地合并。review 后合并回 main——判定条件为特性分支的提交已包含于集成分支、且工作树无该分支的未合并/冲突残留；两项齐备即该线合并完成。push 与远程分支操作缺省不执行（确认门控破坏性动作；仅入口显式授权时先推后合）。
- **脏树合并变体（实测配方）**：工作树存在与集成分支冲突的既有脏文件、`git checkout main` 被终止时，不动工作树——`git push . HEAD:main` 快进本地 main 引用，再 `git push origin HEAD:main` 推远端；工作树留在特性分支无害，重入只认状态脊。**仓含 submodule 时**必须加 `--no-recurse-submodules`（默认 `push.recurseSubmodules` 会尝试推送子模块，在 detached/no-remote 子模块上以「远端意外挂断」失败，main 引用不变）：`git push --no-recurse-submodules . HEAD:main`。
- **分支清理（branch hygiene，合并后的收尾步）**：合并并推送后，删除本特性的特性分支——本地用 `git branch -d`（安全删除，未合并自动拒删），远端先 `git merge-base --is-ancestor origin/<branch> main` 验证祖先关系再 `git push origin --delete`；判定 NOT-MERGED 的分支保留并登记进收尾汇总，不强删。该线历史上的遗留分支同规则一并巡检（实测定级示例见 2026-10-15 xuanji-doc：6 条规格/验证分支 + 1 条已并入的 kb-v41-phase-t 时代分支，全部验证祖先后删除，终态仅存 main）。
- **P0 前置门**：同线上一特性 review 的 P0 发现未修复或未显式豁免前，禁止派发该线下一特性规格的 requirements（P0 语义 = fix before next spec；豁免记录进状态脊）。
- **工作树归档清扫（archive-or-ignore，合并的前置门）**：合并前驱动者必须把该线工作树残留逐文件（或逐聚类）归类处置，确保「代码全部归档合并到主干并推送上游」可判定：
  1. 本线特性产物 → 应已随阶段提交，漏网的补入对应阶段提交或单独补提交；
  2. 运行记录（feedback / session / knowledge / glossary / 登记表等 SDD 运行副产物）→ 归档提交（`chore(archive): …`）；
  3. 机器状态打点（索引器/构建器对内容库的批量标记，抽样 diff 确认为状态字段而非内容改动）→ 归档提交（`chore(index): …`，注明运行来源与时间）；
  4. 构建缓存/派生产物 → 追加 `.gitignore` 并提交忽略规则；
  5. 他线隔离项（并发隔离声明列出的路径）→ 保留不动，逐项登记进收尾汇总。
  判定：分类提交后 `git status --porcelain` 为空（或仅剩第 5 类），工作树归零才进入合并；实测定级示例见 2026-10-15 xuanji-doc 归档（5416 索引打点 + 11 运行记录 + 9 框架刷新 + 1 gitignore，四提交归零）。
- **逐线强制与时序（实测教训 2026-10-15 xuanji-robot 漏扫）**：多线并行时归档清扫**逐线各执行一遍**——驱动者不得因「一条线已扫」而推断全线干净；时序固定为「末阶段提交完成 → 归档清扫（含清扫产生的归档提交）→ 合并 → 推送 → 该线状态脊记录归零判定」；收尾汇总**每线必须携带工作树归档判定字段**（归零 / 残留 N 项+分类），缺该字段的线视为未收束——用清单字段强制可见，不依赖驱动者记忆。
- 全部线收束后向用户出**收尾汇总**：逐线终态阶段、合并结果、**工作树归档判定（归零 / 残留 N 项+分类）**、遗留异常与证据指针。

## Recipe 5 — 本地拓扑与远端 runner 变体

> **SDD local default**：本地拓扑的缺省承载是 **FORK 承载**（同族 `qodercli` 子进程经 `.specify/scripts/stage-runner.sh`，见本文件 `## 本地原生拓扑`）；异构 agent 用 **SUBPROCESS 承载**（该 agent 自身 CLI 的独立子进程）。宿主内建 in-process subagent 路径 **BANNED**。下面的脱离/统一监听形态在本地与远端同构（本地缺省即 fork 子进程 + 窗口监听；远端为 ssh 下的同形 runner）。

- **本地 fork 缺省**：项目在本机时省略 ssh/su；需求上下文先写简报文件（`<repo>/.specify/.tmp/sdd-loop/tmp/<line_id>/brief-<topic>.md`，HR11 唯一落点；shared Recipe 5 的 `~/tmp` 示例不适用于本技能），阶段提示词经 `stage-runner.sh` 的 stdio/文件形态传入；监听按 `watch-model.md`（fork 子进程与远端 runner 同规）。命令形态见 `.specify/shared/workflow/external-dispatch-recipes.md` § Recipe 5 与本节 runner 形态。
- **远端 runner（缺省形态，与远端同构）**：`setsid` 可用时优先，本机 macOS 无 `setsid` 时用 `nohup + disown`；stdin 接 `/dev/null`，stdout/stderr 重定向到 runner-log：

  ```bash
  if command -v setsid >/dev/null 2>&1; then
    setsid nohup bash <skill-dir>/scripts/stage-runner.sh \
      --cli "<cli>" --cli-args "<cli args>" --project-dir "<project-dir>" \
      --prompt-file "<prompt-file>" --sentinel "<STAGE>-DONE" --line "<line>" \
      --stage "<stage>" --state-dir "<state-dir>" --mode auto --detached yes \
      </dev/null >"<state-dir>/runner-log-<line>-<stage>.log" 2>&1 &
  else
    nohup bash <skill-dir>/scripts/stage-runner.sh \
      --cli "<cli>" --cli-args "<cli args>" --project-dir "<project-dir>" \
      --prompt-file "<prompt-file>" --sentinel "<STAGE>-DONE" --line "<line>" \
      --stage "<stage>" --state-dir "<state-dir>" --mode auto --detached yes \
      </dev/null >"<state-dir>/runner-log-<line>-<stage>.log" 2>&1 &
    disown
  fi
  ```

  远端等价形态：`ssh <alias> "nohup su - <run-user> -c 'bash <skill-dir>/scripts/stage-runner.sh …' < /dev/null > /dev/null 2>&1 &"`。两种拓扑的派发记录都写 `detached=yes`；无法脱离时写 `no` 并按未受保护运行记录风险。重入先 `watch-target.sh --once` 快照，已完成的阶段只核验、不重派。
- **Qoder 桌面宿主变体（在 Qoder Desktop app 内驱动 headless）**：桌面版会向所有子进程注入四个 SDK 运行时变量，直接启动 `qodercli -p` 会在参数解析阶段报
  `sdk_invalid_args: Agent SDK entrypoint env is set but required flags are missing`（无哨兵、无日志产物）。本拓扑 MUST 用桌面适配器包裹 runner，使清除后的环境沿 `stage-runner → qodercli` 传递（变量清单、探针与 1.1.76 实测见 `references/cli/qodercli.md` § "Qoder Desktop Host Adapter"）：

  ```bash
  env -u QODER_AGENT_SDK_ENTRYPOINT -u QODER_AGENT_SDK_VERSION \
      -u QODER_SDK_AUTH_PAYLOAD_FILE -u QODER_SDK_CUSTOM_BASE_URL_BYOK \
    nohup bash <skill-dir>/scripts/stage-runner.sh \
      --cli "<cli>" --cli-args "<cli args>" --project-dir "<project-dir>" \
      --prompt-file "<prompt-file>" --sentinel "<STAGE>-DONE" --line "<line>" \
      --stage "<stage>" --state-dir "<state-dir>" --mode auto --detached yes \
      </dev/null >"<state-dir>/runner-log-<line>-<stage>.log" 2>&1 &
  ```

  桌面/CLI 的 `--permission-mode auto` 仍然必需（`accept_edits` 会拒绝 git 等白名单外 Bash）。桌面加载项目技能走 `<repo>/.qoder/skills → .specify/skills`；框架技能按项目副本分发，不建全局链接（R0）。
- **构建固化变体**：同一主机按角色分线（不同系统用户在各自目录固化不同层），仅经入口参数（执行身份、路径）区分，机制零新增分支——形态见同文件 § Recipe 6。

## Recipe 6 — 线路登记、归属信封与消息入口（064）

**环境级 Line Registry**：同一 OS 用户一份，缺省 `${XDG_STATE_HOME:-$HOME/.local/state}/spec-kit/lines`，`SPECIFY_LINE_REGISTRY_DIR` 可覆盖；每线一个 `<line_id>.json`，同线更新以 `<line_id>.lock` 排他锁串行化，写入为临时文件 + `fsync` + `os.replace` 原子替换。引擎无框架依赖：`.specify/scripts/line-registry.py`（Python 3 stdlib-only）。

**U0.5 注册（首次派发前）**：

```bash
python3 <skill-dir>/scripts/line-registry.py --action register \
  --line-id <line> --run-id <run> --project-dir <project-dir> --repo-root <repo-root> \
  --state active [--write-line --manifest <manifest> --worktree-path <wt> \
  --branch line/<line> --base-sha <sha>] --format json
```

注册失败（目录不可写、JSON 损坏）→ 显式上送并停止该线启动；不得回退到项目内共享路径。

**U6 注销（收尾后）**：`--action deregister --line-id <line> --reason <reason>`；closed 条目保留历史字段，`list --active` 不再返回。

**Watcher 归属参数**：每个监听窗口追加 `--line-id <line> --run-id <run> --registry <registry> --meta <log-…meta.jsonl>`；watcher 只消费 Registry 中登记且 start token 校验通过的 `runner_pid`/`cli_pid`（PID 文件中的未登记 PID 一律 `DEAD pid=unregistered`；登记了 `branch` 时校验 worktree 分支），输出行追加 `line= run= stage= event= attribution=own|foreign|stale-run|unattributed|legacy`。只有 `own` 事件参与判定；`foreign`/`stale-run`/`unattributed` 只出现在摘要，不改变 verdict、进度或 Registry 状态。未提供归属参数时保持 058 兼容（`attribution=legacy`，无过滤）。

**持 lease 的监听窗口（I-19）**：持有 driver lease 时，`--window` MUST ≤ `ttl_seconds/3`（缺省 ≤200s），或给 watcher 传窗口内续租钩子。watcher 缺省窗口即 200s；显式声明的 lease 用 `--lease-ttl` 钉住上限（超限且无续租钩子 → 立即 usage 失败）：

```bash
... watch-target.sh ... --line-id <line> --run-id <run> --registry <registry> --meta <meta> \
  --lease-ttl 600 --window 200 --iter <run_id>-w<NN> \
  --lease-renew-cmd "python3 <skill-dir>/scripts/line-registry.py --action lease-renew --line-id <line> --session <session>" \
  --lease-renew-interval 60
```

`lease-renew` 在间隔 > ttl/3 时仍续租（不让活会话自伤），但会写入 `lease-cadence-violation` 历史事件并把 Registry 的 `last_event` 置为该违规。

**消息入口（无标识消息）**：归属判定下沉为确定性动作，驱动只呈现结果：

```bash
python3 <skill-dir>/scripts/line-registry.py --action resolve-message --message "<user message>" [--clarified]
```

- 活动线 = `active|waiting`；0 条 → `no-active`；恰好 1 条且无标识 → `route`；
- ≥2 条且无可识别标识 → `clarify`：**恰好一个问题**并列候选（line_id / project / branch / stage / state）；
- 用户回答仍不唯一（`--clarified`）→ `ambiguous-stop`：列候选并停止，不再问第二个问题；
- 可识别标识 = 显式 `line_id` token，或唯一匹配的 project/repo 路径或分支名。
- **禁止**用 `ps`/`pgrep`/进程名/cwd/环境态推断归属；一次澄清不阻断其他线路。

### U2 派发前查档（CLI Capability Profiles）

- 只读查阅 `references/cli/index.md` 与目标 `<cli>.md`；据此选择超时/脱离形态，**不复制档案内容**。
- 派发记录携带 `profile_id` / `profile_version` / `observed_cli_version`；匹配且无新事实不产生反馈。

## Recipe 7 — 工作区隔离与确定性集成（064）

### Worktree-per-write-line

```bash
git -C <repo> worktree add -b line/<line> <worktree_path> <base_sha>
# 等价形态（在仓库内执行）：git worktree add -b line/<line> <worktree_path> <base_sha>
```

- 每条写线一个独立 worktree + 专用分支 `line/<line>`；`worktree_path` / `branch` / `base_sha` 登记进 Registry。
- 缺省 `worktree_path=<repo>/.specify/.tmp/sdd-loop/worktrees/<line_id>`（`.specify/.gitignore` 的 `.tmp/` 规则覆盖；与仓库同盘，天然满足同文件系统要求）；目标已存在或跨文件系统 → 显式失败，不得复用/删除其他 line 的 worktree。
- 一个 worktree 同时只有一个写 line；阶段子代理只在该 worktree 内提交，**不得切换分支、创建/删除 worktree、改写其他 line 的 worktree**。
- 运行时记录（feedback / session / knowledge / exec-quant）写在各自 worktree 内；**阶段提交不提交运行时记录**（路径集合以 `data-model.md` § E8 为唯一枚举；`evidence/`、`history/`、`trigger/` 明确排除）。

### Ownership Manifest 与串行化

```bash
python3 <skill-dir>/scripts/line-registry.py --action ownership-check \
  --line-id <line> --manifest <registry>/manifests/<line>.json --format json
```

- Manifest 是 `owned_paths` / `read_only_paths` / `forbidden_paths` / `integration_depends_on` 的 owner；Registry 的 `owned_paths` 是投影。
- 路径先归一化（相对路径按 `repo_root` 展开、`realpath`、去尾分隔符）再比较；写-写重叠（相等或互相包含）在注册/派发前拒绝或串行化。
- 重叠按当前认领时间 FIFO（Manifest/条目 `claimed_ns`，无则 `created_at` 的 epoch ns；同一时间戳 `line_id` 字典序 tie-break）串行：后到线 `state=waiting`，持 `waiting_reason=ownership-overlap`、`holder_line_id`、`queued_at`。`ownership-check` 重新认领会刷新 `claimed_ns`，因此重认领的线排在既有等待者之后，不能凭旧 `created_at` 抢占。
- `ownership-check` **不再隐式晋升**：冲突消失后 waiting 线保持 waiting 并返回 `promotion_required=true`，只有显式 `promote-waiting` 才能晋级。
- 持线者死亡**不自动释放**：`deregister --reason stale-cleanup` 只把线标记为 `state=stale`（`stale_at`），不关闭、不释放 ownership、不释放 reservation；随后必须经 `release-ownership --reason --evidence-ref` 显式处置（stale → closed）。`promote-waiting` 仅当持线者满足以下之一时才放行：① 当前 Manifest 已由 `release-ownership` 释放（`released_at` + 带 `evidence_ref` 的历史）；② `integration_result.status=merged`（真实存在且可从 trunk HEAD 到达的提交）且已完成 U6 `closed`。仅 `deregister --reason abandoned`（无 release 证据）的 closed 线仍然阻止晋升。
- **任何进入 active 的路径同闸**：`register --state active` 携带重叠 manifest 会被拒绝（exit 3）；`update --state active` 在从 waiting/stalled 等非 active 状态迁移时执行同一冲突扫描，已释放（Manifest `released_at`）的写线必须先 `ownership-check` 重新认领。`ownership-check` 会写入 `claimed_at`/`claimed_ns` 并清除旧的 `released_at`，因此旧的释放历史不能解锁新的占用，重新认领按当前时间排队；`closed/stale/orphaned` 条目不得重新认领。
- **状态一致性**：`closed` 是终态，任何 `update` 不得复活；`update` 进入 active 允许来自 waiting/stalled/blocked（`blocked` 的恢复路径就是 `update --state active` 并记 `unblock_reason`；081 A6 item 7）。`release-ownership` 对 `active`/`waiting` 线会把它置为 `stalled`（停止写入，等待显式 U5/U6），对 `stale`/`orphaned` 则关闭。`allocate-resources` 只接受 active 线。ownership 影响动作在环境级 `.ownership.lock` 内串行，避免并发注册双赢。
- **路径纪律**：`owned_paths` 在 register/update 写入前归一化（相对路径按 repo_root、realpath、去尾分隔符），活动线新增 owned_paths 走冲突闸门（与 active 线冲突时无条件拒绝）；`update` 不能清空 owned_paths（释放走 `release-ownership`），也不能用投影遮蔽 manifest（路径集变更走 `ownership-check`）。`worktree_path`/`branch`/`base_sha` 设置后不可改写，worktree 必须在 repo_root/project_dir 之外且不是 repo root；`integration-record` 校验 worktree 分支与登记一致。closed/stale/orphaned 线不接受 lease/reserve。
- `integration_result` 只能经 `integration-record` 写入（`update` 不提供该字段）；`merged` 需要真实存在、可从 HEAD 到达且包含该线 worktree HEAD 的提交，写线还必须保留可验证的 worktree（非 git `repo_root` 拒绝 merged）。
- 任何 line 不得写入另一活动 line 的 `read_only_paths` / `forbidden_paths`。

### Integration Protocol（单一协调者）

1. `integration-plan`：输入 `state=completed` 且 `merge_ready=true` 的条目 + 各线 `integration_depends_on`；拓扑分层，同层按 `(ready_for_merge_at, line_id)`，重放逐字相同；环 → 显式拒绝。
2. 逐线序列由可执行执行器完成（`.specify/scripts/integrate-lines.py`；stdout 输出 JSON 摘要，含每线状态与 `archive_calls`/`mirror_calls` 计数）：

   ```bash
   python3 <skill-dir>/scripts/integrate-lines.py \
     --repo <repo> --trunk <trunk> --registry <registry> --archive <archive-dir> \
     [--gate-cmd "<完整质量门命令>"] [--mirror-cmd "python3 .specify/scripts/python/sync-mirrors.py --write ..."] \
     [--lines <line>[,<line>...]]
   ```

   执行器按顺序执行：`git -C <worktree> rebase <trunk>` → 质量门 → `git -C <repo> merge --ff-only <rebased-sha>` → `integration-record --result merged --commit` → `archive-runtime`（移除 worktree 之前，冲突保留双方） → `git worktree remove <worktree>`（仅 merged，**无 `--force`**）。仓库必须已检出 trunk；执行器**不切换分支**，不满足时显式失败。
   质量门**缺省即 closure 判定**：执行器从该线 `branch` 的前三位特性号 + 该线 worktree 内 `.specify/features.md` 对应行的 `Spec Path` 解析出 spec 目录，在该线**闭合**处运行 `.specify/scripts/python/closure-acceptance-check.py`（判定时点是特性线闭合，不是每个切片合并；切片合并由 review 门判定）；`block` 先在 `completed` 态记录 `integration-record --result failed --reason closure-blocked`，随后把该线标 `blocked`——线不是也不得再是 `completed`。`--gate-cmd` 仍可覆盖命令，被覆盖的门失败记其原有 `quality-gate` 原因。输入错误（分支无三位特性号 / 注册表无该行 / `Spec Path` 空 `-` / 解析目录不存在）记 `closure-input-error`、线状态不变并拒绝合并。封闭原因集、退出码与 `final_path` 形态的真源：`.specify/shared/workflow/acceptance-hardening.md` § Closure Verdict（按路径 + 章节锚引用，本文件不复述）。
3. 任一步失败：`integration-record --result failed --reason …`，**保留 worktree 与证据**，继续下一条；该 line 的 U6 不自动执行。
4. **每批一次**：全部条目处置后执行器调用一次 `--mirror-cmd`（`sync-mirrors.py` 与命令副本再生成）；镜像/命令副本不在逐线序列中，**不得每 line 执行**。
5. 不 force push、不绕过确认门；push 仍是显式授权动作。MUST NOT force push。

### 构建/测试隔离

- 每线独立端口块（缺省 39000 + 20/线）、缓存目录与临时目录；或只读共享缓存。不得写共享路径、不得启动全局服务。
- 并发上限可配置（缺省 4，`SPECIFY_LINE_CONCURRENCY_CAP` 覆盖），派发前检查；超限线 `state=waiting`（`waiting_reason=concurrency-cap`）。
- 每条线报告端口、缓存/临时路径与上限使用情况。

### 崩溃与重入

- 恢复证据 = worktree + 状态脊 + Registry；stale lock **先验证持有者**再处置，不盲目删除。
- 重入先做一次 `--once` 快照，再决定派发/校验/恢复窗口。

### 脱离式 runner、reservation 与 lease（064）

**本地脱离**（`setsid` 可用时优先；本机 macOS 无 `setsid` 时用 `nohup + disown`）：

```bash
# 1) 派发前：原子 reservation 防重复启动；内容含 run_id、启动 PID、start token
python3 <skill-dir>/scripts/line-registry.py --action reserve --line-id <line> --stage <stage> \
  --run-id <run> --pid <launcher-pid> --start-token <launcher-token> --format json
# 已有 reservation：同 run_id 且 PID 身份有效 → attach；否则拒绝，绝不启动第二个同阶段进程
# reservation 的 pid = launch 方（launcher/runner 外壳）的启动身份；runner 启动后只更新 Registry 的 runner_pid，不重写 reservation

# 2) 脱离启动：交付的 runner 脚本 + 独立进程组/会话 + stdio 与主会话脱离
#    run-stage.sh 负责写四件套（PID + start token、原子 status、log、heartbeat）、
#    以 nohup 启动 CLI 子进程、wait 并按哨兵写终态；registry 更新失败时写 ANOMALY 并终止。
if command -v setsid >/dev/null 2>&1; then
  setsid nohup bash <skill-dir>/scripts/run-stage.sh \
    --line-id <line> --run-id <run> --stage <stage> --registry <registry> \
    --worktree <worktree> --prompt <prompt> \
    --pid-file <pidf> --status-file <status> --log <log> --heartbeat <heartbeat> \
    --sentinel <STAGE>-DONE --engine <skill-dir>/scripts/line-registry.py \
    --command "<cli> ..." \
    > <runner-log> 2>&1 < /dev/null &
else
  nohup bash <skill-dir>/scripts/run-stage.sh \
    --line-id <line> --run-id <run> --stage <stage> --registry <registry> \
    --worktree <worktree> --prompt <prompt> \
    --pid-file <pidf> --status-file <status> --log <log> --heartbeat <heartbeat> \
    --sentinel <STAGE>-DONE --engine <skill-dir>/scripts/line-registry.py \
    --command "<cli> ..." \
    > <runner-log> 2>&1 < /dev/null &
  disown
fi

# 3) runner 行为（由 run-stage.sh 实现，勿在调用方重复）：
#    nohup bash -c "<cli> ..." >> <log> 2>&1 &  →  pid 文件记录 cli_pid + start token
#    Registry update --runner-pid/--runner-start-token/--cli-pid/--cli-start-token
#    wait cli_pid；按 log 最后非空行与 --sentinel 写原子 status（exit/sentinel）
```

- 主会话进程/会话终止信号 MUST NOT 传播到子代理；stdio 一律重定向到日志或 `/dev/null`。
- runner 启动时写四件套（PID + start token、原子 status、log、heartbeat）并在 Registry 登记 `runner_pid` / `cli_pid` 与各自 start token。
- 远端拓扑同构：`ssh <alias> "nohup su - <run-user> -c 'bash <runner> …' < /dev/null > /dev/null 2>&1 &"`；Registry 仍在驱动侧，字段与本地相同，仅增加 `remote.alias` / `remote.run_user` / `remote.remote_root`。
- **driver lease**：会话接管一条 line 前 `lease-acquire`（`O_CREAT|O_EXCL`）；活持有者 → exit 3；过期 lease 先验证证据再 `lease-break --reason --evidence-ref`；PID 活 + token 匹配 + 心跳过期 = `suspected-alive`，只允许 `--override` 破除。持有者以 ≤ `ttl_seconds/3`（缺省 ≤200s）续租，并在 U2/U3/U4/U5 各续租一次；watch window 遵守 Recipe 6 的窗口上限或续租钩子。
- **重接线**：`lease-acquire` → `verify-identity`（runner/cli start token、cwd、branch）→ `watch-target.sh --once` → 三分支；不依赖会话记忆或宽泛进程扫描。

## Recipe 8 — Split 收尾派发（Split Closure via /speckit.seal）

**何时**：U6 收尾前判定为 split 线（`merge.status=merged` 的合并清单或分片目录存在）。**派发什么**：恰好一次有界执行，提示词 = 「读取并遵循 `.specify/skills/internal/seal-artifact/SKILL.md`，对 `<spec-dir>` 运行 `/speckit.seal` 的完整动作序列（merge-plan → merge-apply（如未合并）→ archive-plan → archive-apply → seal），stdout 逐字回报引擎输出」。承载与阶段派发同规（fork / subprocess；in-process BANNED），哨兵 `SEAL-DONE`。

**U4 判据**（全齐才收尾）：① `seal.md` 存在于父 spec 目录；② `archive-manifest.json` 与引用台账齐备（split 线归档已执行或具名 `already-archived`）；③ 终态裁决逐字回报且未被改写——`Sealed` 或逐条具名阻断均合法；④ 引擎退出码与其输出一致。**失败处理**：拒绝/错误 → 按引擎输出逐条上送（U5 四要素），MUST NOT 手工改状态面、MUST NOT 以 review 结论代替 seal 裁决；重复执行须在 evidence 中注明幂等读数。

**边界**：seal 是 U6 收尾动作，不是阶段——阶段链、阶段哨兵与阶段 U4 均不变；非 split 线零派发。

## Boundary

- 远端不可达 / 凭证失效 / 子代理 CLI 不在执行身份路径：前置检查（run-agent dispatch-preflight.md）拦截并给修复动作，不裸报错弃线。
- 目标项目无 `.specify/`：报告停线，不自动初始化。
- 断点无法判定：停线上送用户裁定，不猜起步阶段。
- 撰写底稿注解：本文件操作要点撰写时取材于 shared 层 `external-dispatch-recipes.md` 与 `unattended-loop-pattern.md` 底稿；运行时零依赖。同型机制段已按 2026-10-16 委派化裁定坍缩为引用（Preflight→run-agent、R0/R1/R5→配方真源），保留面=心跳/脱离形态权威落点/阶段链收尾。
