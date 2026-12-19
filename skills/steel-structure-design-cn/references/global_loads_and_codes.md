# 全球风雪地震荷载数据源与规范组合对照

## 1. 分区域荷载数据源路由

| 目标区域 | 主流荷载规范 | 推荐数据源 / API | 风速口径 | 关键换算注意事项 |
| :--- | :--- | :--- | :--- | :--- |
| 中国大陆 | GB 50009-2012 / GB 55001-2021 | GB 50009 附录全国城镇表、GB 50011 抗震附录 | 10 分钟平均、50 年重现期（10m 高度 B 类场地） | 基本风压下限 0.30 kN/m2；对风敏感/高耸结构取 100 年重现期 |
| 美国 / 美标区 | ASCE 7-16 / ASCE 7-22 | ASCE 7 Hazard Tool、USGS Seismic Web Services | 3 秒阵风、极限风速（Risk Cat II 为 700 年 MRI） | 必须先除阵风系数约 1.43，再按重现期折减至 50 年 |
| 欧盟 / 欧标区 | EN 1991-1-3 (雪) / EN 1991-1-4 (风) | Eurocodes Zoning API、Dlubal Geo-Zone Tool | 10 分钟平均、50 年重现期（10m 高度 II 类场地） | 必须核查所在国 National Annex (NA) 国家附录修正系数 |
| 澳新地区 | AS/NZS 1170.2 (风) / 1170.3 (雪) | AS/NZS 1170 分区图、Dlubal Geo-Zone Tool | 3 秒阵风、500 年或 1000 年（极限状态） | 区分气旋区 (Region C/D) 与非气旋区 (Region A/B) |
| 日本 | AIJ / 建筑基准法 | 日本国土交通省基准风速 $V_0$ 与积雪深度分区 | 10 分钟平均、50 年重现期 | 需特别关注日本极高抗震剪力系数与层间位移要求 |
| 其他无 API 区域 | 当地规范或借用美/欧标 | ERA5 / NASA POWER 气象再分析数据 + Gumbel 极值分布 | 依原始数据时间步长修正 | 仅作方案估算，施工图阶段须以当地勘察与气象报告为准 |

## 2. 荷载组合分项系数核心对照

| 规范体系 | 承载能力极限状态 (ULS) 主导组合示例 | 永久荷载分项系数 $\gamma_G$ | 可变荷载分项系数 $\gamma_Q$ | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| 中国 GB 55001-2021 (强条) | $1.3 G + 1.5 Q_1 + 1.5 \sum \psi_{ci} Q_i$ | $\ge 1.3$（不利）；$\le 1.0$（有利） | $\ge 1.5$ | 2022 年起全面强制执行，已废止旧版 1.2G+1.4Q |
| 美国 ASCE 7 LRFD | $1.2 D + 1.6 L + 0.5 S$ 或 $1.2 D + 1.0 W + L + 0.5 S$ | $1.2$（不利）；$0.9$（抗倾覆） | 活/雪 $1.6$；极限风 $1.0$ | 因风速本身为 700 年极限风速，组合中风荷载系数为 1.0 |
| 欧盟 EN 1990 (STR) | $1.35 G + 1.5 Q_1 + 1.5 \sum \psi_{0i} Q_i$ | $1.35$（不利）；$1.0$（有利） | $1.5$ | 与中国 GB 55001 分项系数最为接近 |

## 3. 推荐开源建模与分析工具栈

- **端到端结构 Agent**：`structureclaw/structureclaw`（支持自然语言建模、OpenSees、PKPM、YJK 集成及 GB 规范验算）。
- **openBIM / IFC MCP**：`Show2Instruct/ifc-bonsai-mcp`、`Daviidro/ifcopenshell-mcp`。
- **Tekla 深化 MCP**：`YuriyKirillov/TeklaMCPServer`、`osc-bouw/TeklaMCP`。
- **参数化 CAD MCP**：`neka-nat/freecad-mcp`、`contextform/freecad-mcp`。
- **规范计算库**：`mwhit74/pyaisc`（美标 AISC 360）、`Blueprints`（欧标 Eurocode）。
