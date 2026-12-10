# PLM Quality（Odoo 20 Community）

覆盖来料（IQC）、过程（IPQC）、成品（FQC）全链路质量检验，支持返工、退货供应商与让步接收处置。

![质量检验列表](docs/images/04-quality-list.png)

## 功能

- **检验单**：检验类型 incoming / in_process / final，可关联采购订单、制造订单；
- **检验模板**：检验项模板复用，按模板带出明细行（检验项、标准、实测值、单项判定）；
- **判定规则**：明细行留空即「未判定」，全部有判定且无不合格才可判合格；
- **不合格处置**：返工、退货供应商（仅来料）、让步接收（必须填写处置说明）；
- **状态流**：draft → in_progress → passed / failed →（返工完成）concession / cancel，前后端守卫一致；
- **权限**：User / Manager 两级，记录按公司隔离。

![检验单](docs/images/05-quality-form.png)

## 安装

```bash
cp -r plm_quality /opt/odoo-addons/
sudo systemctl stop odoo
sudo -u odoo /usr/bin/odoo -c /etc/odoo/odoo.conf -d <db> -i plm_quality --stop-after-init
sudo systemctl start odoo
```

依赖：`base`、`mail`、`purchase`、`mrp`、`stock`。

## 修复记录（20.0.1.1.0）

| 问题 | 影响 | 修复 |
| --- | --- | --- |
| 明细行 `result` 默认 `pass` | 漏检直接判合格 | 去掉默认值（同时去掉 `required`，避免程序化创建 `NotNullViolation`），改由动作校验 |
| 动作方法无状态守卫 | RPC 可绕过前端：草稿直接合格、已合格直接作废 | `action_start/pass/fail/rework/return_supplier/concession/draft/cancel` 全部加状态与必填校验 |
| 让步接收无原因要求 | 特采无审批依据 | `action_concession` 强制 `disposition_note`；退供应商仅 `incoming` |
| 不合格原因无输入入口 | 「判不合格必须填原因」死锁 | 视图新增 `Non-conformance` 分组承载 `fail_reason`，按钮 `invisible` 与后端守卫对齐 |

完整技术说明见 [docs/技术指南.md](docs/技术指南.md)，操作说明见 [docs/用户指南.md](docs/用户指南.md)。

## 已知边界

- 中文界面由 `i18n/zh_CN.po` 提供，`Non-conformance` 分组标题与全部报错文案均已汉化。

## 多语言

- 内置 `i18n/zh_CN.po` 与 `i18n/plm_quality.pot`：界面标签、按钮、报错与 chatter 消息均已汉化。
- 升级后刷新译文：`sudo -u odoo /usr/bin/odoo -c /etc/odoo/odoo.conf -d <db> -u plm_quality --i18n-overwrite --stop-after-init`。
- 仓库内文档截图取自英文界面，中文环境下同样的按钮与提示显示为中文。

## 许可

LGPL-3.0，见 [LICENSE](LICENSE)。
