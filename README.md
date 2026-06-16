# English Grammar Visualizer

一个把英文句子自动生成 Reed-Kellogg 风格语法结构图的轻量 Python 工具。

每个主干成分（主语 / 谓语 / 宾语 / 表语）渲染为独立的水平线段，修饰成分通过 60° 平行斜挂线连接到对应主干。配色采用三档灰度（主干黑 / 修饰实词深灰 / 修饰虚词浅灰），层次清晰、风格极简。

> 适合英语教师备课、家长辅导作业、考生攻克长难句、以及把 AI 助手接入语法批改工作流。

---

## 效果预览

| 例句 | 标准化输入 | 生成图 |
|---|---|---|
| It is dinner time. | `()It()()is()(dinner)time().` | ![](examples/wordlevel_01.png) |
| You are at a friend's house. | `()You()()are(at a friend's house).` | ![](examples/wordlevel_02.png) |
| If you feel full, kindly say "No, thank you." | `(if)you()()feel(full), (kindly)say("No, thank you.")` | ![](examples/wordlevel_03.png) |
| If you drop your spoon on the floor, do not worry. | `(if)you()()drop()(your)spoon(on the floor), (do not)worry().` | ![](examples/wordlevel_04.png) |

更多四年级短文示例见 `examples/`。

---

## 特性

- **每个主干词独立水平线段**：主谓宾 / 表语各自成段，不再挤在同一条线上
- **60° 平行斜挂线**：前置修饰斜向左上，后置修饰斜向右下，角度与左右两侧严格对称
- **三档灰度配色**：主干黑 + 修饰实词深灰 + 修饰虚词浅灰，弱化虚词、突出主干
- **标准化括号输入**：`()` 表示主干词分隔、`(xxx)` 表示修饰成分，便于 LLM 自动化生成
- **无外部 LLM 依赖**：本项目只做渲染，语法分析由调用方 LLM 完成，方便嵌入 Agent 工作流
- **跨平台纯 Python**：matplotlib Agg 后端，PySide6 / NumPy 2.x 兼容

---

## 安装

```bash
git clone https://github.com/huwei906-web/EN-Blocks.git
cd EN-Blocks
pip install -r requirements.txt
```

要求：Python 3.8+，matplotlib >= 3.5，Pillow >= 9.0。

---

## 使用方式

### 1. 作为库调用

```python
from visualizer import GrammarVisualizer

v = GrammarVisualizer()
v.render_from_normalized(
    "()It()()is()(dinner)time().",
    "out.png"
)
```

### 2. 命令行生成示例

```bash
python visualizer.py
```

会在 `examples/` 下生成 `wordlevel_01.png` ~ `wordlevel_04.png`。

### 3. 接入 AI Agent（Trae / Workbuddy）

把 `SKILL.md`（见仓库根目录）放到你的 Trae Skills 目录，AI 会自动完成：
1. 缩写还原（`It's` → `It is`）
2. 语法分析与主干提取
3. 输出标准化括号文本
4. 调用 `GrammarVisualizer.render_from_normalized()` 渲染

---

## 输入格式规范

完整规范见 `SKILL.md`。简表：

| 标记 | 含义 | 示例 |
|---|---|---|
| 单词 | 主干词 | `It`, `is`, `time` |
| `(xxx)` | 修饰成分 | `(dinner)`, `(at a friend's house)` |
| `()` | 主干词之间的占位间隔 | `It()()is` |
| 标点 | 附加到右侧主干词 | `time().` |

派生规则：
- `(dinner) time` 一起作主语 / 表语时，`(dinner)` 是 `time` 的前置修饰
- `say("No, thank you.")` 中引号整体作为 `say` 的后置修饰单元
- 缩写需先还原：`you're` → `you are`，`don't` → `do not`

---

## 项目结构

```
EN-Blocks/
├── visualizer.py          # 核心渲染器
├── SKILL.md               # AI Agent 集成规范
├── examples/              # 示例输出图
├── test_textbook.py       # 教科书短文批量渲染脚本
├── requirements.txt
├── LICENSE                # MIT
├── ACKNOWLEDGEMENTS.md    # 参考项目致谢
└── .gitignore
```

---

## 路线图

- [ ] 颜色自定义 API（4 色 / 5 色方案）
- [ ] SVG 输出（无损矢量）
- [ ] 复杂从句嵌套布局
- [ ] 在线 Web 演示

---

## 致谢

本项目参考了以下开源项目：

- [Reed-Kellogg Diagram iOS App](https://github.com/...)（Reed & Kellogg 经典图解法）
- [reed-kellogg-diagram-api](https://github.com/.../reed-kellogg-diagram-api)
- [reed-kellogg-diagram-client](https://github.com/.../reed-kellogg-diagram-client)
- [yangeng](https://github.com/.../yangeng)

详见 `ACKNOWLEDGEMENTS.md`。

---

## 许可证

MIT License © 2026 huwei906-web
