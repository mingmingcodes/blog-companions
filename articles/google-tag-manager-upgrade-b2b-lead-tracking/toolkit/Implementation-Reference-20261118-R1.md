# Installation and test reference / 安装分流与隔离测试参考

This is a reading aid, not a deployment file. Copy the appropriate production snippet from the product's official setup for the actual account, and inspect existing tags and destinations before replacing anything. / 本文不是安装脚本。用于实际部署时，按照账号内相应产品设置和官方文档取得安装片段，先核对原有标签、目标和用途，再决定是否替换。

## Distinguish the installations / 三种安装线索

| Evidence at the site | What to check / 该核对什么 |
| --- | --- |
| Supported main GTM embed | Match the issued container ID and correct snippet, and review Google destinations and trigger settings in the container. / 保留受支持的主容器，目标配置在 GTM 内核对。 |
| Supported legacy standalone Google tag via `/gtag/js` | Is there a migrated Initialisation trigger with an enabled config option? Inventory allowed IDs and inline parameters. / 检查是否仍靠旧配置命令、允许列表及参数；不要盲删。 |
| GTM loader depended on an inline `gtag('config', 'AW-PLACEHOLDER')` to configure a non-GTM ID | Check the official affected-setup guidance. This is an example of the dependency pattern, not a runnable snippet. / 根据受影响安装指引处理；占位符仅用于说明。 |
| New Google-issued snippet | Identify its account and actual behaviour. Do not classify it by `/gtm.js` or an ID prefix alone. / 从来源、账号、实际依赖判断，不只看路径。 |

Compare the [current default installation](https://developers.google.com/tag-platform/gtagjs), the [unsupported setup guide](https://support.google.com/tagmanager/answer/17231523?hl=en) and the [legacy initialisation conditions](https://support.google.com/analytics/answer/18411054?hl=en). They answer different questions. / 三份官方文档适用场景不同，应交叉阅读。

## One business event / 最小业务事件示意

Imagine the application has already recorded a new accepted RFQ, verified the acknowledgement, and established this success must be signalled only once. The application may signal `rfq_submit_success` to the browser data layer. The example uses the standard default `dataLayer` name, no external endpoints, and no identifier in the signal:

```javascript
// Inside the already-validated, single-emission success path.
window.dataLayer = window.dataLayer || [];
window.dataLayer.push({ event: 'rfq_submit_success' });
```

这段代码只提供一个事件名。不能把它直接挂在点击、`200`、跳转或每次感谢页加载上。真实实现要在后端确认成功，按同一次提交复用幂等键，在发送层防止重复执行，并根据测量策略阻止不应发出的目标标签。若站点用了自定义数据层名称，沿用已部署的名称。没有用代码示例替你实现这些前置条件。

The integration decides whether and how to use a permitted opaque transaction ID for an eligible Ads action. Do not use emails, phone numbers or arbitrary user data as IDs or transmit them through this event. / 真实项目若适用，另行决定 Ads 指定转化操作的 ID 规则；这里的 `DEMO-03` 是离线对账标识，不会被自动发送。

## Use the checklist in staging / 在验收环境使用

1. Keep the known-good site revision, container version, CMP configuration, current direct roles and external links. Fill the inventory and specify which conversion action is in scope. / 保存独立基线并指定验收口径。
2. Use an authorised test destination or QA arrangement that will not pollute production bidding or reports. Inspect GTM Preview and Tag Assistant for event order, trigger and consent, and preserve scoped Network evidence across navigation. Verify test data at the receiving side where possible. / 测试数据保持隔离；分开保存触发、发送和接收侧证据。
3. Replay T01–T06, preserving a verdict and evidence for both denied and granted phases. Real staging adds API rejection, success-page refresh or back/forward navigation, and withdrawal/advanced mode if applicable. / 覆盖真实失败与重试；按现网策略增加分支。本地脚本不模拟浏览器、真实 CMP 或归因。
4. Rehearse container rollback and authorised access recovery independently. Test the two expected role outcomes. / 配置与访问分别恢复，并以实际角色复验。
5. Confirm who will review unmatched cases, processing time and measurement coverage after release. The kit gives no fixed pass tolerance for an attributed Ads aggregate. / 汇总对账采用项目口径，保留无法解释的差异。
