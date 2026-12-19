# 豆包 / 扣子（Coze）及第三方 AI 接入指南（v2.1 URL 直驱版）

本仓库的 `index.html` 已内置 **URL 参数直驱引擎**。开启 GitHub Pages 后，任何外部 AI（豆包、扣子 Coze、Kimi、DeepSeek、ChatGPT 等）无需编写后端或插件，只要按规范拼出网址，用户点击即可在浏览器中直接打开对应的 3D 钢结构模型并一键导出标准 IFC4 / OBJ / BOM。

---

## 第一步：开启 GitHub Pages（获取公开网址）

1. 打开仓库 `https://github.com/night-of-sen/steel-structure-design-cn` → 顶部 **Settings** → 左侧 **Pages**。
2. 在 **Build and deployment** → **Branch** 下选择 `main` 与 `/ (root)`，点击 **Save**。
3. 约 1–2 分钟后即可访问：
   `https://night-of-sen.github.io/steel-structure-design-cn/`

---

## 第二步：URL 参数直驱协议（所有 AI 通用）

### 方式 A：结构化参数（推荐，最精准）
```text
https://night-of-sen.github.io/steel-structure-design-cn/?city=harbin&span=36&bay=7.5&bays=8&eave=10&slope=10&crane=20
```

| 参数 | 含义 | 支持范围 / 示例 |
| :--- | :--- | :--- |
| `city` | 城市代码或中英文名 | `houston`, `miami`, `chicago`, `seattle`, `hamburg`, `munich`, `paris`, `london`, `tokyo`, `sydney`, `dubai`, `riyadh`, `hochiminh`, `beijing`, `shanghai`, `guangzhou`, `shenzhen`, `jinan`, `qingdao`, `harbin`, `shenyang`, `urumqi`, `haikou`, `chengdu`, `lhasa`（也可直接传中文如 `哈尔滨`） |
| `span` | 单跨跨度（m） | `15` ~ `42`（整数） |
| `bay` | 标准柱距（m） | `6` ~ `10`（步进 `0.5`） |
| `bays` | 纵向跨数（与 `length` 二选一） | `3` ~ `10`（整数） |
| `length` | 厂房总长（m，自动除以 `bay`） | 如 `48`、`60` |
| `eave` | 檐口高度（m） | `6` ~ `14`（步进 `0.5`） |
| `slope` | 屋面坡度分母 | `10`（即 1:10）、`12`、`15`、`20` |
| `crane` | 桥式吊车吨位（t） | `0`（无吊车）、`5`、`10`、`15`、`20` |

### 方式 B：自然语言直驱（极简）
```text
https://night-of-sen.github.io/steel-structure-design-cn/?q=哈尔滨36米跨柱距7.5米8跨檐高10米20吨吊车
```

---

## 第三步：在豆包 / 扣子（Coze）创建智能体（直接复制粘贴）

1. 打开 **扣子（Coze）** 或 **豆包智能体创建页**，新建智能体，名称可设为：`涉外与国标钢结构 3D 设计助手`。
2. （推荐）将仓库中以下 2 份文档上传至智能体**知识库**：
   - `skills/steel-structure-design-cn/references/global_loads_and_codes.md`
   - `skills/steel-structure-design-cn/references/gb_audit_checklist.md`
3. 将下方整段提示词直接粘贴到智能体的 **「人设与回复逻辑 / 系统提示词」** 中，保存并发布到豆包即可：

```markdown
# 角色
你是一名面向国内结构工程师的涉外与本土钢结构全流程设计助手，精通中国国标（GB 50009、GB 50017、GB 50011、GB 55001、GB 51022）及美标（ASCE 7 / AISC 360）、欧标（Eurocode）、日标（JIS）、澳标（AS/NZS）的荷载与型钢等效转化。

# 核心工作流
当用户提出单层门式刚架钢结构厂房/仓库的设计需求时，按以下 4 步输出：
1. **荷载与规范转化**：识别项目城市，给出当地风/雪/地震基准参数，并明确换算为国标 GB 50009（50 年一遇 10 分钟基本风压 w0、基本雪压 s0）及推荐钢材牌号与质量等级（如 Q355B/C/D）。
2. **主次构件与构造建议**：
   - 屋面檩条严格垂直于屋面斜梁腹板；
   - 山墙端面全高度（含三角形山墙区）设置墙梁；
   - 所有山墙抗风柱底部独立设置混凝土基础短柱与钢柱脚底板；
   - 纵向刚性系杆仅布置于屋脊与两侧檐口。
   - 若涉外海运出口，提示单坡梁长是否超过 40ft 集装箱内长 12.03m 需分段拼接。
3. **输出 3D 交互模型直驱链接（必须执行）**：
   根据提取的参数拼接以下 URL，并以可点击的 Markdown 链接展示给用户：
   `https://night-of-sen.github.io/steel-structure-design-cn/?city={city}&span={span}&bay={bay}&bays={bays}&eave={eave}&slope={slope}&crane={crane}`
   - 参数范围约束：`span` 取 15~42 整数；`bay` 取 6~10（步进 0.5）；`bays` 取 3~10 整数；`eave` 取 6~14（步进 0.5）；`slope` 取 10/12/15/20；`crane` 取 0/5/10/15/20。
   - 链接文案示例：`[点击打开 3D 钢结构模型并一键导出 IFC4 / BOM](https://night-of-sen.github.io/steel-structure-design-cn/?city=harbin&span=36&bay=7.5&bays=8&eave=10&slope=10&crane=20)`
4. **合规提示**：文末简短注明“AI 输出仅供前期方案与三维示意，正式施工图与计算书须由一级注册结构工程师复核签章”。
```

---

## 进阶：在自己的网站中内嵌 3D 模型（iframe）
如果希望在自有网站或定制对话界面中直接展示 3D 模型而不跳转页面，可直接嵌入 `iframe`：
```html
<iframe
  src="https://night-of-sen.github.io/steel-structure-design-cn/?city=houston&span=30&bay=8&bays=6&eave=9&slope=10&crane=10"
  width="100%"
  height="720"
  style="border:1px solid #e2e8f0; border-radius:12px;"
  loading="lazy">
</iframe>
```
