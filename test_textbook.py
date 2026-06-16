"""
批量渲染示例句
- 演示 GrammarVisualizer 的标准化括号格式输入
- 输出到 examples/textbook/
"""
import os
from visualizer import GrammarVisualizer

visualizer = GrammarVisualizer()
os.makedirs('examples/textbook', exist_ok=True)

# 教科书短文中的代表性句子 (标准化括号格式)
sentences = [
    "()It()()is()(dinner)time().",
    "()You()()are(at a friend's house).",
    "(if)you()()like(the food), (kindly)you()can()say(\"The food is great!\")",
    "(if)you()()feel(full), (kindly)say(\"No, thank you.\")",
    "(if)you()()can't()get(something), (kindly)ask(someone, \"Could you please pass me the salt?\")",
    "(if)you()()drop()(your)spoon(on the floor), (do not)worry().",
]

print("--- Rendering Textbook Examples ---")
for i, sent in enumerate(sentences):
    output_path = f"examples/textbook/sent_{i+1:02d}.png"
    success = visualizer.render_from_normalized(sent, output_path)
    if success:
        print(f"[OK] {sent[:50]}... -> {output_path}")
    else:
        print(f"[FAIL] {sent}")

print(f"\nDone: {len(sentences)} sentences")
