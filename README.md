# steel-structure-design-cn

面向国内钢结构设计人员、EPC 总包与深化加工团队的 **Agent Skill + 确定性规范换算工具 + 3D 双规范交互建模演示** 一体化开源仓库。

## 核心功能

1. **全流程 Agent Skill (`skills/steel-structure-design-cn/`)**
   - 全球风荷载 / 雪荷载 / 地震参数采集路由（GB 50009、ASCE 7、EN 1991、AS/NZS 1170、JIS、ERA5 兜底）。
   - 跨国规范双语标注与**外标 -> 中国国标（GB 50009 / GB 50017 / GB 51022 / GB 55001 / GB 55006）**确定性转化。
   - 国内设计院强条自查清单与 40ft 集装箱海运分段、PKPM / YJK / 3D3S / Tekla 提资规范。
   - 标准双规范 IFC 属性集 Schema（`Pset_LocalCodeAnnotation` + `Pset_GBMapping`）。

2. **确定性工程换算 CLI (`skills/steel-structure-design-cn/scripts/code_converter.py`)**
   - `wind`：3 秒阵风 / 1 分钟 / 10 分钟平均风速与重现期（如 ASCE 7 700 年 MRI -> GB 50009 50 年）换算，输出海拔修正后基本风压 $w_0$。
   - `steel`：ASTM / EN / JIS / AS_NZS 钢材牌号等效映射至国标 Q235/Q355/Q460，自动按最低工作温度匹配 B/C/D/E 冲击功等级并提示板厚设计强度折减。
   - `section`：AISC W 型钢与欧标 IPE/HEA/HEB 按 $I_x / W_x$ 不低于原截面原则匹配国标 GB/T 11263 热轧 H 型钢。
   - `ifc-spec`：一键生成构件双规范 IFC 属性 JSON。

3. **交互式 3D 门式刚架双规范预览器 (`viewer/portal_frame_3d_viewer.html` & `index.html`)**
   - 30m 跨度 × 8m 柱距（6 跨 48m）× 9m 檐高、1:10 坡度单层门式刚架（含 10t 吊车梁、山墙抗风柱及混凝土基础、垂直于屋面梁的屋面檩条、侧墙与山墙檩条、屋脊与檐口通长刚性系杆及首尾跨支撑）。
   - 360° 旋转/缩放，点击任意构件查看 **美标 (AISC 360 / ASCE 7) ↔ 国标 (GB 50017 / GB/T 11263)** 属性对照与国内审核要点。
   - 支持纯浏览器一键导出双规范 BOM（`.json`）与 3D 网格模型（`.obj`），可直接部署至 GitHub Pages / Cloudflare Pages。

## 目录结构

```text
steel-structure-design-cn/
├── index.html                                    # 3D 交互模型入口 (可直接用于 Pages 部署)
├── viewer/
│   └── portal_frame_3d_viewer.html               # 30m 门式刚架 3D 双规范交互模型
├── skills/
│   └── steel-structure-design-cn/
│       ├── SKILL.md                              # Agent Skill 主指令
│       ├── scripts/code_converter.py             # 风速/牌号/截面/IFC 确定性换算 CLI
│       ├── references/global_loads_and_codes.md  # 全球荷载数据源与组合系数对照
│       ├── references/gb_audit_checklist.md      # 国内设计院强条与提资审核清单
│       └── assets/ifc_pset_template.json         # 双规范 IFC PropertySet 模板
├── publish_to_github.ps1                         # Windows 一键建库并推送脚本
├── LICENSE
└── README.md
```

## 快速开始

### 1. 运行规范换算脚本

```bash
python3 skills/steel-structure-design-cn/scripts/code_converter.py wind --speed 55 --averaging 3s --return-period 700 --target-return 50
python3 skills/steel-structure-design-cn/scripts/code_converter.py steel --standard ASTM --grade A992 --min-temp -10
python3 skills/steel-structure-design-cn/scripts/code_converter.py section --standard AISC --profile W16X40
```

### 2. 打开 3D 钢结构双规范模型

直接用浏览器打开 `index.html` 或 `viewer/portal_frame_3d_viewer.html` 即可交互查看。

### 3. 一键新建 GitHub 仓库并推送（Windows）

在解压后的项目根目录打开 PowerShell 运行：

```powershell
.\publish_to_github.ps1 -RepoName "steel-structure-design-cn" -Visibility "private"
```
（如需公开仓库，将 `-Visibility` 改为 `"public"`。）

## 工程免责声明

本项目输出的 3D 模型、荷载换算结果与规范对照清单仅用于方案可视化、初步选型与提资辅助，正式施工图、节点详图及国内外报审计算书须由具备资质的注册结构工程师复核签章。
