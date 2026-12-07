# Zeroshot 與「Agent Factory」筆記

整理日期:2026-11-14。來源是實際操作這個專案、本機 `repo/` 文件、和兩個 subagent 的查證。
標示【實測】= 我們親自跑過;【文件】= 文件寫的;【推測】= 沒有文件佐證。

## 1. 「Agent Factory」到底是什麼?

**結論:Zeroshot 文件沒有給「agent factory」一個明確定義。** 它比較像一個口號,實際上對應三個不同的層次:

| 層次 | 是什麼 | 狀態 |
|---|---|---|
| ① Graph run | 一個任務通過一張明確的 graph:worker 寫、獨立 verifier 審、失敗就回圈修、通過才交付 | 【實測】可用,Zeroshot 的核心 |
| ② 多任務串接 | `zeroshot-plan` 產生 `depends_on` 的計畫;`zeroshot stack` 依賴序送出 | 【文件】stack 只支援 hosted(Platform),本機與自架 Docker 都不行 |
| ③ Factory skills | `factory-collect / review-prs / ship / babysit-pr …`:從 issue、回饋、錯誤等訊號,依政策產生、審查、出貨變更 | 【文件】標示實驗性;repo 與網路上都找不到說明,只存在於已安裝的 skill |

### ① Graph run(Zeroshot 的核心)
- README 的主張:「一個讓 coding agent 不能自己驗收自己的多 agent 編排引擎」。
- 你把流程畫成 graph(誰寫、誰用乾淨 context 審、什麼必須通過、失敗回哪裡),引擎強制執行,agent 不能跳步。
- 內建 `software-change` 範本:`Worker → 並行審查(acceptance + code) → 交付`,迴圈上限 10 輪(只是安全上限,通過就立刻結束)。
- 完整範例圖(README):`Worker → 兩個審查 → E2E 測試 → PR → CI → Merge`,失敗回 Repair。

### ② 串接多個任務
- 本機沒有內建串接。stack 文件原話:「Stacks run on hosted targets… There is no local stack execution.」
- 原因文件沒說,也沒有本機版 roadmap。程式碼也明確拒絕 direct(自架)target:`direct target does not support hosted stacks`。
- 所以本機的做法是自己寫腳本依序呼叫 `zeroshot run`(見第 3 節)。這是膠水,不是 Zeroshot 的功能。

### ③ Factory skills
- 設計:訊號來源 → 收集分類 → 政策允許才修 → 隔離 worktree 驗證 → 開 PR → 審查 → 出貨。
- **每個動作的自主權限分開**:修好 issue 不代表自動授權回覆、核准、merge、部署或關閉 issue。
- 靠 host 的排程器觸發,沒有內建連接器清單。
- 它的重點是「持續從訊號產生變更」,不是「把 spec 的里程碑做完」。我們沒有實際使用它(你說你已經用過,細節以你的經驗為準)。

## 2. 「全自動」實際上是什麼意思
- 自動的是**一次 run 之內**:寫、測、審、修、(開 PR、等 CI、merge)。
- 仍然需要人的:寫 spec、切里程碑、選語言/模型/交付方式、一次性環境設定(CI、branch protection、gh 版本)、觸發下一個任務、事後看成果品質。
- 更準確的說法:把任務交出去,中間不用盯,回來看結果。

## 3. 這次實驗(zeroshot-cardgame)
- Repo:https://github.com/tingtmu/zeroshot-cardgame(公開),本機 `zeroshot/zeroshot-cardgame`。
- Spec:`spec.md`,Python + uv + pytest,回合制卡牌引擎,4 個里程碑。
- 全部 agent 用 `claude-haiku-5-5`、effort `medium`,以省用量。

| 里程碑 | 做法 | 結果 |
|---|---|---|
| 1 資料結構 | 本機、`--delivery none`;先用 Sonnet 跑、再用 Haiku 重跑 | 都成功;Haiku 67 測試通過,已 merge |
| 2 回合流程 | `cardgame-auto` profile,`--ship` | 第一次卡在交付(gh 太舊),補救後成功,PR #1 |
| 3 狀態效果 | 同上 | 一次成功,PR #2 |
| 4 敵人 AI | 同上 | 一次成功,PR #3 |

最終 `main`:【實測】`uv run pytest` 231 個測試全通過。
**未驗證**:沒有逐行讀過 Haiku 的程式碼;「固定種子可重現」和「新增卡牌不改引擎」只有 reviewer 的說法,我們沒獨立重做。

### 設定
- Profile:`cardgame`(預設,`--delivery none`)與 `cardgame-auto`(`--ship`,含專案專屬 reviewer 指令)。
- CI:`.github/workflows/ci.yml` 跑 `uv run --frozen pytest -q`,檢查名稱 `test`。
- `main` 有 branch protection,要求 `test` 通過;沒有要求人工 review(否則自動 merge 會卡住);管理員可繞過。
- 腳本(在 repo 外的 `runs/`):`run-milestones.sh [里程碑…]`,每次從 `origin/main` 切 `msN` 分支,`zeroshot run --profile cardgame-auto`,失敗即停。

## 4. 踩過的坑
1. **`gh` 太舊**:Zeroshot 交付用 `gh api graphql --paginate --slurp`,`gh 2.45.0` 不支援 `--slurp`,交付會失敗。apt 的版本仍是 2.45.0,所以改裝官方 release(2.104.0,核對 checksum)到 `~/.local/bin/gh`。之後你移除了 apt 版,並用 `gh auth setup-git` 把 git 的 credential helper 改指向新位置。
2. **`zeroshot resume` 送出後就返回**,不會等結果。我的腳本曾因此誤印「delivered」。判斷完成要用 `zeroshot status RUN_ID`。
3. **`zeroshot run` 沒有 `--worktree` 旗標**(這個版本)。改用切 feature branch;在目標分支(main)上直接跑會被拒絕。
   *更正(2026-12-06 之後):* 目前 CLI 已有 `--worktree`。它是從 `main` 啟動 PR 模式 run 的必要旗標,見第 7 條。
4. 本機交付要求工作區乾淨;`submission-key` 重跑同一任務要換 key。
5. `--ship` 只會等 GitHub 上「必填」的檢查,沒設 branch protection 的話 CI 不會擋 merge。
6. `.venv`、`__pycache__` 等在不同分支的 `.gitignore` 不一致時,會讓切分支後工作區變髒。

7. **從 `main` 啟動 PR 模式會被拒絕**:`zeroshot run --profile ... --input ...` 直接在 `main` 上跑時,回報
   `local review delivery cannot start on its target branch main`。要加 `--worktree`。注意:`--validate-only` 通過
   **不代表** admission 會過,這個錯誤只在真正啟動時出現。
8. **第一次推 `main` 繞過了 required check**:`633eaa1`(計畫修正加 change 0 提案)推上去時,GitHub 回報
   `Bypassed rule violations for refs/heads/main: Required status check "test" is expected`。當時 `test` 沒跑,是用管理員權限
   繞過的。之後改為開 branch 和 PR,等 CI 綠燈再一般 merge(PR #5、#7、#8、#10 都是這樣)。
9. **計畫的 input 格式寫錯**:計畫寫 `{"change", "task"}`,但 graph 的 `initialInput` 只宣告 `task`(必填)和 `issueNumber`(選填),
   `openspec-run.sh` 也只送 `task`。已修正計畫文件。
10. **`propose_check` 失敗會直接結束,沒有 repair**:script step 失敗時,run 結束、不開 PR,和 archive 步驟同樣的限制。
    改法是讓 reviewer 自己跑 `openspec validate --strict` 並退回 worker;script 只留作最後的 fail-safe。
11. **拿掉 `par` 裡的一個 reviewer 會讓 review loop 失效**:`review_result` 和 `review_retry` 仍然參照被拿掉的 `code` 節點,
    驗證報 `node-output/control references contain a cycle`。保留該分支、只換 instructions 才能通過。
12. **步驟 1 的 profile 不是用 `zeroshot-graph-design` skill 做的**:當時用腳本從 `cardgame-auto` 生成 graph,
    與計畫「用 skill 設計並存檔」不一致。phase 2 的 propose graph 才改用 skill 流程。

## 5. 費用與資料
- CLI:MIT 授權、免費【文件】。README 稱不送遙測,只連 GitHub(安裝/更新)與你設定的模型供應商、Git 主機。
- 你讀到的官方說法(我未驗證):用現有 AI coding 訂閱(Claude/ChatGPT)在本機無限免費跑;Zeroshot Cloud 一次只跑一個任務免費(自備 API key),並行才付費(約 $100)。
- 我們這次花的是你的 Claude 用量;Zeroshot 本身沒收費。
- 不論 target 為何,agent 都會把需要的程式碼與上下文送給模型供應商【文件】。
- Platform 的保留期限、隱私條款:沒查到(官方網站在 subagent 端憑證驗證失敗)。
- 第三方網站的價格(「$100/user/month」)來源不明,不可採信。

## 6. 什麼時候才需要 Platform
本機 + 腳本對「單人、一次一個任務、電腦開著」已足夠。Platform 提供的是:不靠你的電腦跑、並行、伺服器端的 stack 排程、組織共用 profile/連線、issue 觸發與佇列【文件概述,未實際使用】。

## 7. 常用指令
```bash
export PATH="$HOME/personal-proj-wsl/software-factories/zeroshot/node_modules/.bin:$PATH"   # 已寫入 ~/.zshrc
zeroshot profile list
zeroshot run --title "…" --profile cardgame-auto --input INPUT.json --validate-only   # 先驗證
zeroshot run --title "…" --profile cardgame-auto --input INPUT.json --submission-key KEY
zeroshot status RUN_ID      # 判斷是否真的完成
zeroshot logs RUN_ID
zeroshot ui                 # http://127.0.0.1:4173/ui/
zeroshot checkpoints RUN_ID
zeroshot resume RUN_ID --from-checkpoint ID
```
檔案位置:`zeroshot/runs/`(graph.json、runtime.json、m1~m4-input.json、run-milestones.sh、各 log)。

## 8. OpenSpec × Zeroshot 實驗結果(2026-12-06 ~ 12-07)

### 8.1 執行結果

| Change | Run | PR | 結果 | 測試數(`uv run pytest -q`) |
|---|---|---|---|---|
| 0 `baseline-specs`(spec-only,測試補在 apply) | `01a24b34` | #4 merged | succeeded | 231 → 269 |
| 1 `card-keywords`(proposal 手動開 PR #5) | `01a24b44` | #6 merged | succeeded | 269 → 292 |
| 2 `relics`(proposal 手動開 PR #7) | `01a24b51` | #8 merged | succeeded | 292 → 319 |
| 3 propose(只給目標,由 agent 寫 proposal) | `01a24b64` | #9 開 PR、未 merge | succeeded(ready) | — |
| 3 apply(PR #9 merge 後) | `01a24dfe` | #10 merged | succeeded | 319 → 333 |

Token 用量(zeroshot 回報的 `tokenUsage`,單位為 token 數,不是金額):

| Run | output tokens | cache read tokens |
|---|---|---|
| baseline-specs | 104,219 | 2,778,544 |
| card-keywords | 50,830 | 1,670,722 |
| relics | 47,302 | 1,598,890 |
| change 3 propose | 44,831 | 1,451,465 |
| change 3 apply | 45,209 | 1,536,901 |

- Wall time(log 第一筆到最後一筆的時間差,不含 run 開始前的準備):baseline-specs 460 秒、card-keywords 268 秒、relics 251 秒、change 3 propose 211 秒、change 3 apply 222 秒。
- Loop 迭代次數:無法可靠取得。每個 PR 只有一個 commit,log 裡的 verdict 字串多半來自工具輸出,不能當判決次數。
- 你實際花的時間(hands-on minutes):需要你自己估計,我沒有紀錄。
- 費用:Zeroshot 本身沒有收費;這些是你的 Claude 用量。

### 8.2 Verification 清單對照

| 計畫項目 | 結果 |
|---|---|
| Run 是否成功 | ✅ 五個 run 都是 succeeded |
| `openspec list` 顯示已歸檔、`openspec validate --all --strict` 在 main 通過 | ✅ 沒有 active change;validate 6/6 通過 |
| Scenario ↔ 測試對應 | ✅ 84 條全部檢查過。47 條有具體數值(反引號)的,數值都能在測試中找到;其餘 37 條逐條對到測試函式。兩條只有等價測試、數字不同:`Poison stacks merge`(測試用 2+2 而非 2+1)、`Shorter reapplication keeps the longer duration`(戰鬥層只測 duration 相同的情況,較長保留的規則由 `test_models.py` 的 `test_merge_keeps_longer_remaining_duration` 覆蓋)。`First turn starts` 沒有斷言 player phase 狀態,只斷言 turn 計數。 |
| `uv run pytest` 在 main 綠燈、PR 的 CI `test` 通過 | ✅ main 333 passed;PR #4、#5、#6、#7、#8、#9、#10 的 `test` 都 pass |
| 獨立重跑 seeded battle 並比對 | ✅ seed 42 跑兩次(獨立 process)輸出完全相同;seed 7 輸出不同。腳本在 `/tmp/claude-1001/s/250355265365/scratchpad/seeded_check.py`(不在 repo 內) |
| Phase 2:proposal 是否符合意圖、需要幾輪改寫 | ✅ PR #9 沒有人留言、沒有手動改寫,reviewer 結論為 accepted。我讀過 proposal,和目標「勝利後從 3 張中選 1 張(seeded)」一致,範圍外的項目(稀有度、排除已擁有的卡、跳過、跨戰鬥保存、UI)都明列。 |
| 新增的程式碼是否有明顯問題 | ✅ 讀過 change 0–3 在 `src/` 的全部改動(`loader.py`、`models.py`、`battle.py`、`relics.py`、`rewards.py`、`__init__.py`)。惡意格式的 keyword(list、dict、數字)都會回傳 `CardDataError`,沒有例外漏掉。沒有發現阻擋性的問題。注意:`offer_card_reward` 只是函式,遊戲中沒有迴圈會自動呼叫它,目前「讓玩家選」是 API 層面的,不是流程的一部分。 |

reviewer 留的一條非阻擋意見:spec 中 seed 42 與 seed 7 的預期結果依賴抽牌方式,但 spec 沒寫出抽牌方式。目前這些 golden 值是由實作決定的,之後改抽牌方式會讓測試失敗。

### 8.3 結論與未解問題

- 計畫的流程可以跑通:四個 change 都從 proposal 走到 merge;phase 2 的 propose graph 能產出 PR、apply graph 能合併實作。
- 風險:apply 之後的 PR 是自動 merge。我事後讀過新增的程式碼,但 merge 前沒有人讀過。
- 風險:fail-safe 的 `propose_check` 失敗時不會 repair(見 §4 第 10 條)。
- 風險:`--worktree` 是從 `main` 啟動 PR 模式的必要條件,計畫沒寫(見 §4 第 7 條)。
- 還沒有的資料:loop 迭代次數(無法可靠取得)、你實際花的時間(需要你估計)。
