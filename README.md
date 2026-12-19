# 涉外与本土钢结构全流程设计套件 (`steel-structure-design-cn` v2.1)

面向国内结构设计人员的涉外与本土钢结构全流程设计套件，集成 **AI Agent Skill**、**中国及全球 27 城风雪震荷载换算 CLI**、**纯前端参数化 3D 门式刚架建模与 IFC4 导出平台**，以及 **豆包 / 扣子（Coze）URL 直驱接入方案**。

## v2.1 核心能力

1. **网页内自然语言一键生成 + URL 参数直驱 (`index.html` & `viewer/portal_frame_3d_viewer.html`)**
   - 网页内直接输入一句需求（如 `哈尔滨 36米跨 柱距7.5m 8跨 檐高10m 20吨吊车`），毫秒级解析并重建 3D 钢结构模型、含钢量统计与国标校核提示。
   - 支持 **URL 参数直驱**（`?city=harbin&span=36&bay=7.5&bays=8&eave=10&slope=10&crane=20` 或 `?q=哈尔滨36米跨...`）与一键「分享链接」，让**豆包、扣子（Coze）、Kimi、DeepSeek、ChatGPT** 等外部 AI 无需后端即可直接驱动 3D 网页展现。
   - 内置 **25 个中国及全球重点城市**风/雪/震荷载库，严格遵循四大工程构造规则：屋面檩条垂直于屋面斜梁腹板、山墙端面全高度（含三角形山墙区）墙梁、所有抗风柱底部独立混凝土基础短柱与柱脚底板、纵向刚性系杆仅布置于屋脊与两侧檐口。
2. **纯浏览器标准 IFC4 (`.ifc`) 导出**
   - 点击 **导出IFC4** 即可在浏览器端直接生成标准 ISO-10303-21 STEP `.ifc` 文件（含实心挤出截面与 `Pset_LocalCodeAnnotation` / `Pset_GBMapping` 双规范属性集），可直接导入 Tekla Structures、Revit、Bonsai / BlenderBIM 或 FreeCAD；同时支持导出 **OBJ** 与 **BOM (JSON)**。
3. **27 城荷载数据库与确定性换算 CLI (`skills/steel-structure-design-cn/scripts/code_converter.py`)**
   - 支持中英文城市查询及美标/欧标/日标/澳标向中国国标（GB 50009 / GB 50017 / GB 50011 / GB 55001 / GB 51022）的确定性风压、雪压、钢材牌号与地震加速度换算。
4. **豆包 / 扣子智能体一键配置指南 (`DOUBAO_COZE_GUIDE.md`)**
   - 内置可直接复制粘贴的系统提示词、URL 协议表与 `iframe` 嵌入代码，5 分钟即可在豆包发布你的 3D 钢结构设计智能体。

## 快速开始

### 1. 开启在线网站（GitHub Pages）
在仓库 **Settings → Pages → Branch** 选择 `main` 与 `/ (root)` 保存，即可访问：
`https://night-of-sen.github.io/steel-structure-design-cn/`

### 2. 运行荷载与规范换算脚本
```bash
python3 skills/steel-structure-design-cn/scripts/code_converter.py city --list
python3 skills/steel-structure-design-cn/scripts/code_converter.py city --query 休斯顿
python3 skills/steel-structure-design-cn/scripts/code_converter.py wind --speed 58 --avg 3s --return-period 700
```

> **工程合规声明**：本工具及 AI 辅助计算结果仅用于前期方案构思、荷载估算与三维可视化示意；正式施工图设计、结构计算书及加工详图须由具备资质的一级注册结构工程师结合项目地质勘察报告及最新现行规范独立复核并签章。
