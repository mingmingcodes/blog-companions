# B2B lead measurement test kit / B2B 线索追踪验收包

**Release 20261118-R1 · Synthetic teaching traces / 教学模拟资料。** All identifiers are fictional. Nothing in this folder connects to Google, a production site, a CRM or any live conversion destination. The Python checker compares authored traces with a separate acceptance plan. It can detect simulated faults; it does not emulate Google attribution, browser delivery or campaign settings.

## Run the local example / 本地复跑

1. Unzip the kit into any folder. Open the `lead-measurement-test-kit-20261118-R1` folder in a terminal. / 解压后，在终端进入解出的同名文件夹。
2. Use Python 3.8+; no packages or credentials. / 使用 Python 3.8 及以上，无需安装额外包和配置账号。

```sh
python3 check_lead_trace.py
python3 -m unittest -v test_lead_trace
```

Default output / 预期输出：

```text
SIMULATION ONLY | before: 4/7 pass; failures: T01, T04, T06
SIMULATION ONLY | candidate: 7/7 pass; failures: none
```

Optional: add `--out my-local-results.csv` to the first command to write the results to a new file. Existing results are not changed unless you choose the same path. / 如需另存结果，为第一条命令加 `--out my-local-results.csv`。请使用新文件名，保留随包结果。

## What to open / 文件用途

| File | Purpose / 用途 |
| --- | --- |
| `installation-inventory.csv` | Loader, ID, target, initialisation source and owner; first rows are examples. / 代码、ID、目标、初始化与负责人的盘点表；前三行为例。 |
| `acceptance-matrix.csv` | Copy, then fill actual observations and evidence for six scenarios / seven phases. / 六个场景、七阶段，另存后填写观察与证据。 |
| `access-and-rollback.csv` | Separate the site, container version, direct roles, external links and diagnostic access. / 配置与权限恢复分开记录。 |
| `reconciliation-template.csv` | Align cohorts, count basis, actions and timestamps before comparing systems. / 对齐对账人群、计数口径、转化操作与时间。 |
| `Implementation-Reference-20261118-R1.md` | Read-only installation patterns, example event and staging steps. / 部署分流、最小事件与测试方法，仅作参考。 |
| `case-plan.json` | Independent expected counts and IDs. / 独立预期文件。 |
| `simulated-trace.jsonl` | Authored synthetic input for the before and candidate builds. / 人工构造的前后轨迹。 |
| `simulated-results.csv` | Actual output of the checker on the supplied fixtures. / 实际复跑输出，不是平台报表。 |
| `offline-test-run-20261118-R1.txt` | Generated run and automated check evidence. / 本地运行、测试日志。 |

## How to read one case / 怎样读一次结果

`T03` is one accepted enquiry (`DEMO-03`). The accepted record appears first and is followed by one `rfq_submit_success`, one GA4 `generate_lead` dispatch and one `RFQ_web` action signal. They represent separate stages of the same controlled action. An unexpected extra Ads route is checked separately, because the correct direct route can be present while a second route is still misconfigured.

`T03` 是一笔已受理的询价（`DEMO-03`）。先有一条 CRM 记录，再依次检查业务成功、GA4 `generate_lead` 和 Ads `RFQ_web`。这些是**同一动作的不同证据**。同一直接发送路径正确，也不能抵消另一路 Ads 操作意外出现；程序分别检查。

The baseline fixture intentionally inserts a dispatch without an accepted record (T01), repeated sends for a single accepted record (T04) and a missing expected dispatch (T06). T05a and T05b have different business IDs: denial and later grant are not treated as permission to retroactively replay an old enquiry. This models an explicitly chosen basic-mode policy only.

旧版模拟特意插入无询价却发出的信号（T01）、一笔询价重复发送（T04）、少一个应出现的发送（T06）。T05a 与 T05b 是两笔不同询价；之后同意不用于补发之前的询价。这仅是本例指定的基本模式策略，不是通用 Consent Mode 模型。
