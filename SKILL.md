---
name: "english-grammar-visualizer"
description: "生成英文句子的 Reed-Kellogg 语法结构可视化树图。当用户输入英文句子并要求分析语法结构、生成结构化图解时调用此技能。"
---

# 英文语法结构化可视化 Skill

## 核心功能
本 Skill 将输入的英文句子生成 Reed-Kellogg Diagram 风格的语法结构可视化图：
- **每个主干成分（主语、谓语、宾语/表语等）独立水平线段**
- **修饰成分**通过 60° 平行斜线挂载到对应的主干成分上
- **三档灰度配色**（主干黑、修饰深灰、虚词浅灰）

---

## ⚠️ 关键工作流：由你（宿主 LLM）承担语法分析

**本 Skill 不调用任何外部 LLM API。所有"句子主干提取"和"括号标准化"的工作均由你（当前对话的 AI 模型）完成。**

### 执行流程

1. **接收用户输入**：用户给出一句或多句英文
2. **【由你完成】缩写还原**：将缩写还原为全写形式
3. **【由你完成】句子标准化**：输出带括号的标准化文本（**每个主干成分独立标注，前后用括号标记修饰**）
4. **【调用渲染器】生成图片**：将标准化文本传给渲染函数

---

## 【由你完成】缩写还原规则

| 缩写 | 全写 |
|------|------|
| it's, It`s | It is |
| you're, You're | You are |
| I'm, I'm | I am |
| don't, don't | do not |
| can't, can't | cannot |
| won't, won't | will not |
| isn't, isn't | is not |
| didn't, didn't | did not |
| doesn't, doesn't | does not |
| haven't, haven't | have not |
| Mr. | Mr. (保留，专有名词) |

---

## 【由你完成】句子标准化规则（核心）

### 关键格式

```
(前置修饰) 主干词1 () () 主干词2 (后置修饰)
```

**重要：每个主干成分都是独立的，左右两边用括号标记其修饰成分。**

- **主干成分（不带括号）**：主语、谓语、宾语、表语等核心论元
- **修饰成分（带括号）**：放在主干成分之前/之后
- **空括号 `()`**：表示该位置没有修饰成分（用于占位对齐）
- **多个分句**：用逗号分隔，每个分句独立处理

### 标准化示例

**示例 1：主系表结构**
```
原句: It's dinner time.
标准化: (It) is (dinner time).
（It 是主语, is 是系动词, dinner time 是表语; 主语 It 前无修饰，表语 dinner time 作为 is 的后置修饰）
```

**示例 2：介词短语作状语**
```
原句: You're at a friend's house.
标准化: (You) are (at a friend's house).
```

**示例 3：If 条件状语从句 + 主句**
```
原句: If you feel full, kindly say "No, thank you."
标准化: (if) you feel (full), (kindly) say "No, thank you."
（两个分句用逗号分隔: 分句1 的主语 you 前面有 (if)，谓语 feel 后面有 (full)；分句2 的谓语 say 前面有 (kindly)）
```

**示例 4：If 条件从句 + 直接引语作宾语**
```
原句: If you like the food, you can say, "The food is great!"
标准化: (if) you like the food, you can say, "The food is great!"
（分句1 中 you 前面有 (if)，like 后面有 the food 作为宾语；分句2 中 say 后面有引语作为宾语）
```

**示例 5：主谓宾 + 介词短语状语**
```
原句: The quick brown fox jumps over the lazy dog.
标准化: (The quick brown) fox () () jumps (over the lazy dog).
（fox 前面有 (The quick brown) 作为前置修饰，jumps 后面有 (over the lazy dog) 作为后置修饰，中间用 () 占位）
```

**示例 6：If 从句 + 介词短语 + 祈使句**
```
原句: If you drop your spoon on the floor, don't worry.
标准化: (if) you drop your spoon (on the floor), (do not) worry.
（don't 还原为 do not 并作为 worry 的前置修饰）
```

---

## 【调用渲染器】生成图片

在完成句子标准化后，将标准化文本作为参数传入可视化函数。

### Python 渲染器接口

```python
from visualizer import GrammarVisualizer
import os

visualizer = GrammarVisualizer()
os.makedirs('outputs', exist_ok=True)

# 标准化后的句子列表
normalized_sentences = [
    "(It) is (dinner time).",
    "(You) are (at a friend's house).",
    "(if) you feel (full), (kindly) say \"No, thank you.\"",
]

for i, sent in enumerate(normalized_sentences):
    output_path = f"outputs/sent_{i+1:02d}.png"
    visualizer.render_from_normalized(sent, output_path)
```

### 渲染器核心方法
- `visualizer.render_from_normalized(text, output_path)`
- 接受**已标准化的括号文本**
- 自动识别 `()` 空括号占位
- 每个主干成分绘制**独立**水平线段
- 修饰成分通过 60° 斜线挂载到对应主干成分

---

## 排版规范

1. **主干线段**：每个主语/谓语/宾语等主干成分绘制为**独立**的水平线段
2. **前置修饰**：从对应主干线段左端引出 60° 向右上斜线，竖直堆叠在斜线右侧
3. **后置修饰**：从对应主干线段右端引出 60° 向右下斜线，竖直堆叠在斜线右侧（首词下移 2 行）
4. **引号内容**：作为整体看待，不拆分内部结构

## 色彩规范（三档灰度）

| 类型 | 颜色 | 字重 |
|------|------|------|
| 主干成分 | `#1a1a1a` | Bold |
| 修饰实词 | `#555555` | Bold |
| 修饰虚词 | `#bbbbbb` | Normal |
| 线条 | `#1a1a1a` | - |

---

## 测试验收标准

1. 缩写全写转换准确率 ≥ 99%
2. 标准化括号标注准确率 ≥ 95%
3. 每个主干成分绘制为独立线段
4. 兼容所有主流 Skill 部署平台（Trae Work / Workbuddy / Claude.ai 等）
