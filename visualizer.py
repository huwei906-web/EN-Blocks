"""
English Grammar Visualizer
基于标准化括号文本生成 Reed-Kellogg Diagram
新格式: (修饰)主干(修饰)(修饰)主干(修饰)
"""
# 强制使用 Agg 后端，避免 PySide6 与 NumPy 2.x 兼容性问题
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
import re
import os
import math

# 极简色彩配置规范
COLOR_MAIN = '#1a1a1a'         # 主干颜色 (黑)
COLOR_MODIFIER = '#555555'     # 修饰实词颜色 (深灰)
COLOR_FUNCTION = '#bbbbbb'     # 修饰虚词颜色 (浅灰)
COLOR_LINE = '#1a1a1a'         # 线条颜色

# 斜线角度
LINE_ANGLE_DEG = 60
SLOPE = math.tan(math.radians(LINE_ANGLE_DEG))

# 修饰词竖直堆叠行高
MOD_LINE_HEIGHT = 0.7

# 主干成分之间的水平间距 (主干词紧邻距离, 跨子句也使用同一间距)
MAIN_GAP = 1.0
# 跨子句额外间隔 (0 = 与主干词间距一致, 已被 MAIN_GAP 覆盖, 不再额外加)
CLAUSE_GAP = 0.0


class GrammarVisualizer:
    def __init__(self):
        pass

    def _is_function_word(self, token_text):
        """根据词形判断是否可能是虚词"""
        text_lower = token_text.lower().strip(".,!?;:\"'")
        function_words = {
            'a', 'an', 'the', 'this', 'that', 'these', 'those',
            'at', 'in', 'on', 'to', 'for', 'of', 'with', 'by', 'from', 'over', 'under', 'about',
            'and', 'but', 'or', 'so', 'yet', 'for',
            'if', 'when', 'while', 'because', 'although', 'though', 'since',
            'is', 'are', 'am', 'was', 'were', 'be', 'been', 'being',
            'do', 'does', 'did', 'have', 'has', 'had',
            'will', 'would', 'should', 'could', 'can', 'may', 'might', 'must',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them',
            'my', 'your', 'his', 'its', 'our', 'their',
            'no', 'not', "n't",
            'kindly', 'always', 'never', 'often', 'sometimes', 'usually',
            'me', 'us',
        }
        return text_lower in function_words

    def _classify_word(self, text, is_main_context):
        """根据词性返回颜色和字重"""
        if is_main_context:
            return COLOR_MAIN, 'bold'
        if self._is_function_word(text):
            return COLOR_FUNCTION, 'normal'
        return COLOR_MODIFIER, 'bold'

    def _smart_split_clauses(self, text):
        """按逗号智能分句，保留引号内的逗号不被分割"""
        result = []
        current = []
        in_quote = False
        quote_char = None

        for ch in text:
            if ch in ('"', "'"):
                if not in_quote:
                    in_quote = True
                    quote_char = ch
                elif ch == quote_char:
                    in_quote = False
                    quote_char = None
                current.append(ch)
            elif ch == ',' and not in_quote:
                clause_text = ''.join(current).strip()
                if clause_text:
                    result.append(clause_text)
                current = []
            else:
                current.append(ch)

        last = ''.join(current).strip()
        if last:
            result.append(last)

        return result

    def _tokenize(self, text):
        """简单分词：保留标点和引号"""
        if not text.strip():
            return []
        tokens = re.findall(r"[\w']+|[.,!?;:\"]", text)
        return [t for t in tokens if t.strip()]

    def _parse_clause(self, clause_text):
        """
        解析新格式分句: (修饰1)(修饰2)主干1()主干2(修饰)
        使用逐字符扫描，状态机解析
        """
        # 逐字符扫描
        tokens = []
        i = 0
        n = len(clause_text)
        while i < n:
            ch = clause_text[i]
            if ch == '(':
                # 读取括号内容
                j = i + 1
                while j < n and clause_text[j] != ')':
                    j += 1
                content = clause_text[i+1:j]  # 可能是空字符串
                tokens.append(('paren', content))
                i = j + 1
            elif ch == ')':
                # 单独的 ) - 跳过
                i += 1
            elif ch.isalnum() or ch == '_' or ch == "'" or ch == '"':
                # 单词
                j = i
                while j < n and (clause_text[j].isalnum() or clause_text[j] in "_'\""):
                    j += 1
                word = clause_text[i:j]
                tokens.append(('word', word))
                i = j
            elif ch in '.,!?;:':
                tokens.append(('punct', ch))
                i += 1
            else:
                # 空白或其他
                i += 1

        # 解析为 segments - 每个主干词一个 segment
        # 关键设计:
        # 1. 遇到非空 (xxx) 总是累积到当前"等待区" waiting
        # 2. 遇到主干词时, 根据 after_end_marker 决定 waiting 是上一个的 post_mods 还是新 segment 的 pre_mods
        # 3. 遇到空 () 表示 "当前主干词后置修饰结束", 提交 waiting 到 last_segment 的 post_mods, 并设置 after_end_marker=True
        # 4. after_end_marker=True 时, 后续非空 (xxx) 累积到 waiting 仍属于"下一个主干词的前置修饰"
        # 5. 遇到主干词时, 若 after_end_marker=False 且 last_segment 存在, 则 waiting 是 last_segment 的 post_mods
        segments = []
        waiting = []
        last_segment = None
        after_end_marker = False

        for kind, content in tokens:
            if kind == 'paren':
                if content == '':
                    # 空括号 () - 提交 waiting 到 last_segment 的 post_mods, 并标记边界
                    if last_segment is not None:
                        last_segment['post_mods'] = waiting
                        waiting = []
                    after_end_marker = True
                    continue
                # 非空括号
                mod_tokens = self._tokenize(content)
                if not mod_tokens:
                    continue
                # 不论 after_end_marker 与否, 都累积到 waiting
                waiting.extend(mod_tokens)
            elif kind == 'word':
                # 若 last_segment 存在且 after_end_marker=False, 则 waiting 是 post_mods
                if last_segment is not None and not after_end_marker:
                    last_segment['post_mods'] = waiting
                # 否则 waiting 是新 segment 的 pre_mods
                new_seg = {
                    'tokens': [content],
                    'pre_mods': waiting,
                    'post_mods': [],
                }
                segments.append(new_seg)
                last_segment = new_seg
                waiting = []
                after_end_marker = False
            elif kind == 'punct':
                if last_segment is not None:
                    last_segment['tokens'][-1] = last_segment['tokens'][-1] + content

        # 提交最后累积的 waiting
        if last_segment is not None and waiting:
            last_segment['post_mods'] = waiting

        return {'main_segments': segments}

    def _parse_normalized_text(self, text):
        """解析整个标准化文本，按逗号分句"""
        clauses = []
        for part in self._smart_split_clauses(text):
            clause = self._parse_clause(part)
            clauses.append(clause)
        return {'clauses': clauses}

    def _estimate_text_width(self, text, fontsize=26):
        """估算文字宽度（去除标点）"""
        text_clean = re.sub(r'[^\w\'\"]', '', text)
        return max(len(text_clean) * fontsize * 0.012, 1.5)

    def _draw_diagram(self, normalized_text, output_path):
        """核心渲染方法"""
        parsed = self._parse_normalized_text(normalized_text)
        clauses = parsed['clauses']

        fig = Figure(figsize=(24, 12), dpi=120, facecolor='white')
        canvas = FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)
        ax.axis('off')

        current_x = 2.0
        base_y = 3

        max_x = 0
        max_y = base_y + 1
        min_y = base_y - 1

        for ci, clause in enumerate(clauses):
            segments = clause['main_segments']

            for seg in segments:
                seg['width'] = sum(self._estimate_text_width(t) for t in seg['tokens']) if seg['tokens'] else 0
                seg['pre_w'] = sum(self._estimate_text_width(t) for t in seg['pre_mods']) if seg['pre_mods'] else 0
                seg['post_w'] = sum(self._estimate_text_width(t) for t in seg['post_mods']) if seg['post_mods'] else 0

            cursor_x = current_x

            for seg_idx, seg in enumerate(segments):
                tokens = seg['tokens']
                pre_mods = seg['pre_mods']
                post_mods = seg['post_mods']

                # 预计算斜挂线水平投影 (前置 & 后置都会用到)
                pre_line_dx = (len(pre_mods) * MOD_LINE_HEIGHT) / SLOPE if pre_mods else 0
                post_line_dx = ((len(post_mods) + 2) * MOD_LINE_HEIGHT) / SLOPE if post_mods else 0

                # 前置修饰区不额外占用水平空间, 主干词紧邻上一主干词
                pre_space = 0
                main_x_start = cursor_x + pre_space
                main_width = seg['width']
                main_x_end = main_x_start + main_width

                # 1) 主干水平线段
                if tokens and main_width > 0:
                    ax.plot([main_x_start, main_x_end], [base_y, base_y],
                            color=COLOR_LINE, linewidth=2, zorder=1)

                    tx = main_x_start
                    for tok in tokens:
                        # 分离标点
                        match = re.match(r'^([\w\'\"]+)([.,!?;:]*)$', tok)
                        if match:
                            word_part = match.group(1)
                            punct_part = match.group(2)
                            color, weight = self._classify_word(word_part, is_main_context=True)
                            tw = self._estimate_text_width(word_part)
                            ax.text(tx + tw/2, base_y - 0.4, word_part,
                                    color=color, fontsize=26, ha='center', va='top',
                                    fontweight=weight, zorder=2)
                            tx += tw
                            # 标点附加
                            if punct_part:
                                color, weight = self._classify_word(punct_part, is_main_context=True)
                                ax.text(tx, base_y - 0.4, punct_part,
                                        color=color, fontsize=26, ha='left', va='top',
                                        fontweight=weight, zorder=2)
                        else:
                            color, weight = self._classify_word(tok, is_main_context=True)
                            tw = self._estimate_text_width(tok)
                            ax.text(tx + tw/2, base_y - 0.4, tok,
                                    color=color, fontsize=26, ha='center', va='top',
                                    fontweight=weight, zorder=2)
                            tx += tw

                # 2) 前置修饰
                if pre_mods:
                    n = len(pre_mods)
                    line_dy = n * MOD_LINE_HEIGHT
                    line_dx = line_dy / SLOPE
                    line_start_x = main_x_start
                    line_start_y = base_y
                    line_end_x = main_x_start - line_dx
                    line_end_y = base_y + line_dy

                    ax.plot([line_start_x, line_end_x], [line_start_y, line_end_y],
                            color=COLOR_LINE, linewidth=1.5, zorder=1)

                    for i, mt in enumerate(pre_mods):
                        word_y = line_end_y - i * MOD_LINE_HEIGHT
                        word_x = line_end_x + (line_end_y - word_y) / SLOPE + 0.15
                        color, weight = self._classify_word(mt, is_main_context=False)
                        ax.text(word_x, word_y, mt,
                                color=color, fontsize=20, ha='left', va='center',
                                fontweight=weight, zorder=2)

                # 3) 后置修饰
                if post_mods:
                    n = len(post_mods)
                    line_dy = (n + 2) * MOD_LINE_HEIGHT
                    line_dx = line_dy / SLOPE
                    line_start_x = main_x_end
                    line_start_y = base_y
                    line_end_x = main_x_end + line_dx
                    line_end_y = base_y - line_dy

                    ax.plot([line_start_x, line_end_x], [line_start_y, line_end_y],
                            color=COLOR_LINE, linewidth=1.5, zorder=1)

                    for i, mt in enumerate(post_mods):
                        word_y = line_start_y - (i + 2) * MOD_LINE_HEIGHT
                        word_x = line_start_x + (line_start_y - word_y) / SLOPE + 0.15
                        color, weight = self._classify_word(mt, is_main_context=False)
                        ax.text(word_x, word_y, mt,
                                color=color, fontsize=20, ha='left', va='center',
                                fontweight=weight, zorder=2)

                if post_mods:
                    # 后续主干词紧跟当前主干词右侧, 不被 post_mods 的 line_end_x 拉远
                    cursor_x = main_x_end + MAIN_GAP
                else:
                    cursor_x = main_x_end + MAIN_GAP

            current_x = cursor_x + CLAUSE_GAP

            max_x = max(max_x, cursor_x)
            if segments:
                for seg in segments:
                    if seg['pre_mods']:
                        max_y = max(max_y, base_y + len(seg['pre_mods']) * MOD_LINE_HEIGHT + 0.5)
                for seg in segments:
                    if seg['post_mods']:
                        min_y = min(min_y, base_y - (len(seg['post_mods']) + 2) * MOD_LINE_HEIGHT - 0.5)

        ax.set_xlim(-1, max(max_x + 2, 20))
        ax.set_ylim(min(min_y, 0) - 0.5, max(max_y, 8))

        fig.canvas.draw()
        fig.savefig(output_path, bbox_inches='tight', dpi=120, facecolor='white')
        plt.close(fig)
        return True

    def render_from_normalized(self, normalized_text, output_path):
        """公共接口"""
        return self._draw_diagram(normalized_text, output_path)


def test_with_normalized():
    """测试：用 LLM 标准化后的括号文本作为输入"""
    visualizer = GrammarVisualizer()
    os.makedirs('examples', exist_ok=True)

    # 新格式测试用例
    normalized_sentences = [
        "()It()()is()(dinner)time().",
        "()You()()are(at a friend's house).",
        "(if)you()()feel(full), (kindly)say(\"No, thank you.\")",
        "(if)you()()drop()(your)spoon(on the floor), (do not)worry().",
    ]

    print("\n--- Testing with Word-level Bracket Format ---")
    for i, sent in enumerate(normalized_sentences):
        output_path = f"examples/wordlevel_{i+1:02d}.png"
        success = visualizer.render_from_normalized(sent, output_path)
        if success:
            print(f"[OK] {sent}")
            print(f"     -> {output_path}")
        else:
            print(f"[FAIL] {sent}")


if __name__ == "__main__":
    test_with_normalized()
