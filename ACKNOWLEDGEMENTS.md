# Acknowledgements / 致谢

The development of `english-grammar-visualizer` has been greatly inspired and informed by several open-source projects. We would like to express our deepest gratitude to the developers and communities behind the following projects:

1. **[Reed-Kellogg-master]** - For their pioneering work in implementing Reed-Kellogg diagram concepts on iOS (Objective-C). Their data modeling (`Sentence`, `WordData`, `Layout`) provided foundational insights into handling complex grammatical structures.
2. **[reed-kellogg-diagram-api-master]** - For their excellent Python-based API implementation. Their AST traversal algorithms and rule-based graph construction (`rule_1` through `rule_10` in `reed_kellogg.py`) served as a critical reference for mapping spaCy dependency tags to Reed-Kellogg graphical rules.
3. **[reed-kellogg-diagram-client-main]** - For their modern TypeScript/React approach to canvas-based diagram rendering. Their modular rule rendering (`DiagramRenderer.ts`, `RuleOne.ts`, `RuleTwo.ts`) and precise bounding box calculations significantly influenced our visual layout engine's design.
4. **[yangeng-main]** - For their elegant SVG and Canvas-based layout rendering (`renderer.js`). Their implementation of modifier slants, prepositional phrase stands, and robust collision avoidance inspired our text width calculation and element spacing strategies.

We also thank the creators of **spaCy** for their powerful NLP dependency parsing models, and the **Matplotlib** team for their versatile plotting library, which form the technical backbone of this visualizer.

This project stands on the shoulders of these giants, and we are proud to contribute back to the open-source community.