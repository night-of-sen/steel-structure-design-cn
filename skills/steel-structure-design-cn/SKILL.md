---
name: steel-structure-design-cn
description: 面向国内结构设计人员的涉外与本土钢结构全流程设计技能。覆盖全球风荷载/雪荷载/地震参数采集与重现期换算、基于建设需求的参数化 3D 钢结构建模与 IFC4 导出(IFC/FreeCAD/Tekla/StructureClaw/OpenSees)、当地规范双语标注及确定性转化为中国国标(GB 50009/GB 50017/GB 50011/GB 55001/GB 51022)、以及国内设计院与加工厂合规审核。当用户提到钢结构设计方案、全球风雪荷载、涉外项目转国标、美标AISC/欧标Eurocode/日标JIS/澳标转GB 50017、钢结构3D建模(IFC/Tekla/FreeCAD/PKPM/YJK/3D3S)或型钢/钢材牌号等效替换时触发。
---
# steel-structure-design-cn

面向国内钢结构设计院、EPC 总包与深化加工团队的全流程设计工作流技能。通过内置城市荷载库、确定性换算脚本、参数化 3D 双规范模型与 IFC4 导出能力，将海外/本土项目需求转化为可审核的国标等效方案与三维提资文件。

## When to Use

- 承接海外 EPC 或涉外钢结构项目，需要查询目标城市风荷载、雪荷载、地震参数并换算为国标口径。
- 根据工艺/建筑建设需求（跨度、柱距、檐高、吊车吨位、坡度、夹层等）快速生成可交互 3D 钢结构模型或导出标准 IFC4 / OBJ / BOM 文件。
- 需要将美标（ASCE 7 / AISC 360）、欧标（EN 1991 / EN 1993）、日标（JIS / AIJ）或澳新标（AS/NZS 1170 / AS 4100）的设计条件、钢材牌号、型钢截面与荷载组合标注并转化为中国国标（GB 50009 / GB 50017 / GB 51022 / GB 55001）。
- 需要按国内强条（工程建设通用规范）与 PKPM / YJK / 3D3S / Tekla 提资习惯，对初步设计方案进行合规自审与错漏碰缺检查。

## Workflow Steps

### Step 1: 收集建设需求与项目定位

在开始计算或建模前，先向设计人员确认或从输入文件中提取以下核心参数（缺失项需明确标注默认假设）：

- 项目地点（国家、城市或经纬度、海拔、场地粗糙度类别）与目标适用当地规范。
- 结构体系与几何尺寸（门式刚架、钢框架、框架-支撑、排架、桁架/网架；跨度、柱距、总长、檐口高度、屋面坡度、是否设夹层）。
- 工艺与使用荷载（屋面恒/活载、围护体系、吊车起重量与工作级别 A1-A8、设备悬挂荷载、耐火极限与防腐年限）。
- 目标交付形态（交互式 3D 模型与 IFC4 导出、方案比选报告、FreeCAD/Tekla/OpenSees 脚本、PKPM/YJK/3D3S 提资单、还是国标对照清单）。

### Step 2: 采集全球风、雪、地震荷载并统一口径

优先调用内置全球/中国主要城市荷载库快速检索并换算，未收录城市再参照 `references/global_loads_and_codes.md` 对接权威 API：

```bash
# 按城市名查询内置中国(GB 50009)与北美/欧洲/亚太/中东主要城市风雪压并自动换算国标
python3 scripts/code_converter.py city --query "休斯顿"
python3 scripts/code_converter.py city --query "哈尔滨"
python3 scripts/code_converter.py city --list
```

- 中国大陆项目：依据 GB 50009 附录全国城镇基本风压、基本雪压与 GB 50011 抗震设防烈度。
- 北美/欧洲项目：对照 ASCE 7 Hazard Tool / USGS / Eurocodes Zoning API / Dlubal Geo-Zone Tool 核验。
- 自定义风速换算：必须运行 `scripts/code_converter.py wind` 统一换算为国标 10 分钟平均风速与基本风压 $w_0$，禁止心算。

### Step 3: 参数化 3D 建模、双规范属性标注与 IFC4 导出

根据用户需求提供交互式 3D 预览及标准 BIM 文件输出，并严格遵守门式刚架基本构造要求：

- 屋面檩条腹板必须垂直于屋面刚架斜梁并贴合上翼缘布置。
- 两侧山墙必须布置完整墙面檩条（含屋面三角区墙梁），山墙抗风柱底部必须配置混凝土短柱基础与柱脚底板。
- 纵向刚性系杆默认仅在屋脊与两侧檐口通长设置；有桥式吊车时柱间下柱支撑采用型钢支撑而非圆钢拉条。
- 导出标准 **IFC4 (`.ifc`)** 文件时，按 `assets/ifc_pset_template.json` 为每根构件写入 `Pset_LocalCodeAnnotation`（当地规范标签）与 `Pset_GBMapping`（国标等效标签），确保可直接导入 Tekla / Revit / Bonsai / PKPM-BIM。

### Step 4: 执行“外标 -> 国标(GB)”确定性转化

凡涉及数值换算、牌号等效或截面替换，必须调用 `scripts/code_converter.py` 完成确定性计算并校验输出：

```bash
# 1. 风速时距换算与国标基本风压 w0 计算
python3 scripts/code_converter.py wind --speed 55 --averaging 3s --return-period 700 --target-return 50

# 2. 钢材牌号等效映射（含板厚强度折减与冲击韧性提示）
python3 scripts/code_converter.py steel --standard ASTM --grade A992 --min-temp -10

# 3. 型钢截面按 Ix / Wx 不低于原截面原则匹配国标 GB/T 11263 H型钢
python3 scripts/code_converter.py section --standard AISC --profile W16X40

# 4. 生成构件双规范 IFC Pset JSON
python3 scripts/code_converter.py ifc-spec --member-id B-01 --local-std AISC --local-profile W16X40 --local-grade A992
```

核查以下四项硬性转化原则：

- 荷载组合：将 ASCE 7 (LRFD) 或 EN 1990 组合系数对照转换为 GB 55001-2021 强制分项系数（$\gamma_G \ge 1.3$，$\gamma_Q \ge 1.5$）。
- 钢材板厚分组：GB 50017-2017 中钢材设计强度 $f$ 随板厚增大而折减（如 Q355 在 $\le 16\text{mm}$ 为 $305\text{ MPa}$，$16\text{-}40\text{mm}$ 为 $295\text{ MPa}$）。
- 截面板件宽厚比：等强代换截面后复核翼缘宽厚比与腹板高厚比（S1-S5 截面等级）。
- 紧固件与海运限界：高强螺栓按 10.9S / 8.8S 复核预拉力；出口构件超 12.03m（40ft 集装箱内长）需在反弯点处规划工地高强螺栓拼接节点。

### Step 5: 国内设计合规审核与交付物输出

输出最终方案前，对照 `references/gb_audit_checklist.md` 完成 GB 55001 / GB 55006 / GB 50017 / GB 50011 / GB 51022 关键项自检，并在文末附上工程合规声明：AI 输出仅作为方案设计与初步提资辅助，正式施工图、计算书及报审文件须由注册结构工程师复核签章。

## Gotchas

- 风速时距混淆是最常见致命错误：ASCE 7 为 3 秒阵风极限风速，绝不能直接代入 GB 50009 的 $w_0 = v_0^2 / 1600$，必须同时做时距折减和重现期折减。
- 门式刚架适用边界：按 GB 51022-2015 设计时，吊车起重量超过 20t（A1-A5）或存在重型屋面/多高层夹层须切换至 GB 50017 与 GB 50011。
- 零下低温环境冲击功：寒冷地区钢材质量等级必须按最低工作温度升级为 Q355C/D/E，不可默认给 Q355B。
- 禁止编造规范条文号或截面参数：未在脚本数据库或权威检索结果中验证的截面与城市风雪压须显式提示查表复核。
