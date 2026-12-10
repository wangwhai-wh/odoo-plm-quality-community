# -*- coding: utf-8 -*-
{
    "name": "PLM Quality - Inspection (IQC/IPQC/FQC)",
    "summary": "全链路质量管理：来料/过程/成品检验，不合格返工、退货供应商与让步接收",
    "description": """
PLM Quality 质量管理模块
========================
1. 来料检验(IQC)：对接采购订单/供应商，到货后检验来料物料；
2. 过程检验(IPQC)：对接制造订单(MO)，生产过程关键工序检验；
3. 成品检验(FQC)：成品入库/出库前最终质量判定；
4. 检验项模板复用，明细行记录实测值与单项判定；
5. 不合格处置：返工通知、退货供应商、让步接收（记录审批人与原因）。

链路：采购到货 -> IQC -> 生产过程 -> IPQC -> 成品 -> FQC -> 入库/交付
""",
    "version": "20.0.1.1.1",
    "category": "Manufacturing/Quality",
    "author": "Custom",
    "website": "",
    "license": "LGPL-3",
    "depends": [
        "base",
        "mail",
        "stock",
        "mrp",
        "purchase",
    ],
    "data": [
        "security/quality_groups.xml",
        "security/ir.access.csv",
        "data/sequence.xml",
        "views/inspection_views.xml",
        "views/template_views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": True,
}
