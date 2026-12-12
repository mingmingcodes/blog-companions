# Apple Ads 出价审计离线验收包 / Offline bid audit lab · R3

这些文件使用完全虚构的价格、账号与响应。程序读取 JSON 和 CSV，不发出请求，不存凭证，不模拟 AppsFlyer 或 Apple 的内部实现。示例状态是团队可采用的验收语言。

Everything here uses fictional accounts, prices and responses. The classifier reads only local JSON and CSV, makes no network requests, uses no credentials and does not emulate the vendors.

1. 解压独立 ZIP，进入含有 `classify_bid_trace.py` 的文件夹。 / Extract the standalone ZIP, then open the folder containing the script.
2. 用 Python 3.8 或更新版运行下列命令；无需第三方库。 / Run with Python 3.8 or later; no third-party packages are required.

```sh
python3 -B classify_bid_trace.py
```


## 点击演练｜Interactive local case N06

检查器仍复跑九个案例。新增的本地界面有中英两版，专门用于演示 N06。它在默认浏览器打开一个临时本地文件，不需要启动站点、安装包或登录厂商账户。这个临时界面不属于博客正文。

The classifier still checks nine cases. The new local interface rehearses N06 in either language. It opens a temporary page in your browser without a server, additional packages or a vendor sign-in.

```sh
python3 -B open_bid_review_lab_R3.py --lang zh
python3 -B open_bid_review_lab_R3.py --lang en
```

界面从建议的 2.45 美元开始。将输入改成 2.35，点击「模拟应用」，再点击「模拟读回」。同一关键词读到 2.35，但因为缺少可关联的成功确认，原请求依旧待核实。可加 `--read-only` 验证应用按钮被禁用。可用 `--out` 指定一个尚不存在的文件路径，只生成本地视图，不打开浏览器。

Start at the USD 2.45 proposal. Change the input to USD 2.35, select **Apply in lab**, then **Read back in lab**. The observation matches, but the request remains unresolved. Add `--read-only` to check the disabled control. Use `--out` with a new path to generate a local view without opening the browser.

图 2a 在应用前捕获，图 3a 在读回后捕获。屏幕上的模拟权限、涨幅上限、时间和响应均不是产品实测，也不会触发写入或支出。

| 本地文件 / File | 用途 / Purpose |
| --- | --- |
| `action-record-template_R3.csv` | 可复制的四段式动作记录；填入自己的已核对字段。 / Copy the four-part audit record. |
| `synthetic-traces_R3.json` | 9 条教学轨迹。08:00 读数为模拟小时窗，正式报表为单独的前一日模拟记录。 / Nine fictional traces with the hourly estimate and prior-day report stored separately. |
| `expected-outcomes_R3.csv` | 单独写出的预期与用例说明。 / Separate test expectations and reasons. |
| `offline-run_R3.txt` | 实际运行的输出。 / Output from running this package. |

重点看 **N06**：读回 2.35 美元，仍不能归因给超时请求。再看 **N07**：读到旧值不能单独证明远端失败。**N02** 的“已保留”只是输入条件，脚本没有实现原子保留。**N01** 采用可关联成功确认和读回同一目标作为合成验收标准。

Look at **N06** first: a matching read-back does not identify the writer. **N07** still reads the old value; it does not prove remote failure. **N02** models an already-reserved intent as input, not an atomic store. **N01** supplies a correlated synthetic success and matching read-back.

样例的 15% 是团队自定的涨幅门槛。脚本没有实现权限服务、出价策略、远程并发控制或任何写入。真实交付要根据合法授权、目标平台所提供的机制和实际证据单独验收。
