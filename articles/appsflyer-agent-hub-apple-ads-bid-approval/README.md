# Apple Ads Bid Audit Lab R3｜Apple Ads 出价审计演练

Companion to *AppsFlyer Agent Hub: How to Audit Apple Ads Bid Changes* on the [mingmingcodes blog](https://mingmingcodes.com/blog).

[Download the R3 ZIP](Apple_Ads_Bid_Audit_Lab_R3.zip?raw=1) · [Read the bilingual instructions](README_Offline_Lab_R3.md) · [View the action-record template](action-record-template_R3.csv)

The kit uses fictional bids and responses to rehearse nine scenarios. It works offline and does not access AppsFlyer or Apple Ads. To run it, extract the ZIP and use Python 3.8 or later; there are no third-party dependencies.

这套材料配合明码官网文章练习九种出价审计场景。示例均为合成数据，离线运行，不连接或修改广告账户。

```sh
python3 -B classify_bid_trace.py
python3 -B open_bid_review_lab_R3.py --lang en
python3 -B open_bid_review_lab_R3.py --lang zh
```
