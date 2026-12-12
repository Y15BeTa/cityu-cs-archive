# 录屏素材登记表

> 每个素材录完就把「状态」改成 ✅，并填实际时长。文件名严格按「文件名」列，方便脚本对照。
> 录制方式：`⌘⇧5` → 录制所选部分 → 拖选窗口 → 停止后改名移入本目录。**不要录音频**。

## 录制通则

1. 终端先执行 `PS1='$ '`、`clear`，`cd` 到对应目录再开录；
2. 命令**先打完再开录**，开录后只按一次回车；
3. 输出出现后停 2 秒再停止，剪辑时两头各留 1 秒；
4. 字号 `⌘+` 两下，窗口最大化，关通知与多余标签；
5. 结果多时先滚动，把关键行放在屏幕**上半部**（底部 46px 会被进度条盖住）；
6. `⌘⇧5` 后必须点中**终端窗口**（窗口整体高亮）再录制，录到聊天或浏览器窗口即为废片；
7. 开录前执行 `export PYTHONWARNINGS=ignore`，否则相对路径调用 venv 会打印含 `/Users/...` 的 RuntimeWarning；
8. 窗口标题栏会显示 worktree 名与 `-zsh/尺寸`，**不属敏感信息**（无用户名、无主机名、无绝对路径）。**2026-11-25 09:50 决定：保留标题栏，不裁**，因此各条尽量保持同样窗口大小，保证切点一致。

## 待录清单（终端 6 条）

| # | 段落 | 文件名 | 目录 | 命令 | 预期输出 | 状态 |
|---|---|---|---|---|---|---|
| 1 | S3a | `S03a_A_snapshot.mov` | `PaperTrace-A-library-17` | `pytest -k 'not_in_snapshot or freshness_revision' test/offline/test_library.py` | `2 passed, 31 deselected` | ✅ 09:48 入库（窗口录制版，替换全屏版）· 4.0s · 2224×1702 · 60fps · 无告警 |
| 2 | S3b | `S03b_B_ingest_receipt.mov` | `PaperTrace-B-txt-ingest-60` | `pytest -k 'ingest or receipt' test/offline/test_retrieval.py` | `8 passed, 70 deselected` | ✅ 09:52 入库 · 3.4s · 2224×1702 · 60fps · 无告警 |
| 3 | S5 | `S05_C_ledger.mov` | `PaperTrace-D-c-adapter` | `pytest -k 'empty_or_absent_ledger or one_accepted_decision' test/offline/test_answer_c_integration.py` | `3 passed, 12 deselected` | ✅ 09:53 入库 · 4.1s · 2224×1702 · 60fps · 无告警 |
| 4 | S6 | `S06_D_zero_call.mov` | `PaperTrace-D-malformed-accounting-fix` | `pytest -k no_approved_evidence test/offline/test_answer_generation.py` | `3 passed, 115 deselected` | ✅ 09:54 入库 · 3.7s · 2224×1702 · 60fps · 无告警（注意：文件是 test_answer_generation.py，不是 test_answer.py） |
| 5 | S7b | `S07b_D50_accounting.mov` | `PaperTrace-D-malformed-accounting-fix` | `pytest test/offline/test_d_malformed_generation_accounting.py` | `6 passed` | ✅ 09:55 入库 · 3.3s · 2224×1702 · 60fps · 无告警 |
| 6 | S7a | `S07a_D43_accounting.mov` | `PaperTrace-D-43-before` | 同上 **＋ `--tb=no`** | `3 failed, 3 passed`（故意失败） | ✅ 09:56 入库 · 3.0s · 2224×1702 · 60fps · 无告警 |
| 7 | S9 | `S09_schema_gate.mov` | `PaperTrace` | `python scripts/gates.py --gate schema \| python3 -m json.tool` | `PASS`，`requirement_count: 27` | ✅ 09:57 入库 · 2.8s · 2224×1702 · 60fps · 无告警（末尾 0.4s 偏短，剪辑时冻结最后一帧） |

## 待录清单（浏览器 / 应用 3 条）

| # | 段落 | 文件名 | 画面 | 状态 |
|---|---|---|---|---|
| 8 | S10a | `S10a_PR49_approved.mov` | PR #49 页面，滚到 `GPTLab approved` | ✅ 10:07 入库 · 9.7s · 3164×1918（**剪辑取 0–6.3s**，砍掉页脚段） |
| 9 | S10b | `S10b_PR50_implementation.mov` | PR #50 页面，标题 + 改动规模 + 批准记录 | ✅ 10:09 入库 · 4.6s · 3164×1918（**剪辑取 0–3.5s**，后面同样滑到页脚） |
| 11 | S8 | `S08_E_panel.mov` | Streamlit 面板：研究历史与来源导出 | ✅ 10:18 入库 · 8.9s · 3164×1918（**6.2s 起出现下载气泡，剪辑取 0.3–6.0s**） |
| 10 | S11 | `S11_PR25_blocked.mov` | PR #25 的 checks（test-approval 红） | ✅ 10:11 入库 · 3.8s · 3164×1918 · 左侧检查列表全程可见（可用全段） |

`_raw/` 放 `⌘⇧5` 的原始文件，改好名再移上来；确认无误后 `_raw/` 可清空。
## 新站素材（2026-11-25 10:32）

| 文件 | 内容 | 状态 |
|---|---|---|
| `S08b_E_component.mov` | 易同学新站（`PaperTrace | Research history`），英文界面，5.0s | ⚠️ 备用：JSON 未展开，建议重录一版带点击的 |
