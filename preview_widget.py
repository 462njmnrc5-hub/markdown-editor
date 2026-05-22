"""
预览组件 - 使用 QWebEngineView 渲染 HTML
如果 WebEngine 不可用则回退到 QTextBrowser
"""

import markdown
import re as _re

# ──────────────── Pygments 语法高亮 ────────────────
_HAS_PYGMENTS = False
_PYGMENTS_CSS = ""

try:
    from pygments import highlight as _pyg_highlight
    from pygments.lexers import get_lexer_by_name as _pyg_get_lexer
    from pygments.formatters import HtmlFormatter as _pyg_HtmlFormatter
    from pygments.util import ClassNotFound as _pyg_ClassNotFound

    _PYGMENTS_CSS = _pyg_HtmlFormatter(style='vs').get_style_defs('.highlight')
    _HAS_PYGMENTS = True
except ImportError:
    pass


# ──────────────── 数学公式保护 ────────────────
# markdown 库不处理 LaTeX 数学公式，需要在解析前保护，解析后还原

_MATH_BLOCKS = []


def _protect_math(text: str) -> str:
    """将 LaTeX 数学公式替换为占位符，防止 markdown 解析器误处理。"""
    global _MATH_BLOCKS
    _MATH_BLOCKS = []

    def _unescape_md(s: str) -> str:
        """将 markdown 转义符还原为字面字符（如 \\\\ → \\, \\{ → {, \\} → }）。"""
        # markdown 可转义字符: \ ` * _ { } [ ] ( ) # + - . ! | ~ < > &
        return _re.sub(
            r'\\\\([\\`*_{}\[\]()#+\-.!|~<>&\"\'%])',
            r'\\\1',
            s,
        )

    def _store_display(m):
        idx = len(_MATH_BLOCKS)
        _MATH_BLOCKS.append(("display", _unescape_md(m.group(1))))
        return f"MATHPLACEHOLDER{idx}END"

    def _store_inline(m):
        idx = len(_MATH_BLOCKS)
        _MATH_BLOCKS.append(("inline", _unescape_md(m.group(1))))
        return f"MATHPLACEHOLDER{idx}END"

    # 先保护 $$...$$
    text = _re.sub(
        r'\$\$(.+?)\$\$',
        _store_display,
        text,
        flags=_re.DOTALL,
    )
    # 再保护 $...$（使用 [^$]+ 避免跨过相邻 $ 匹配，正确处理 $a$$b$ ）
    text = _re.sub(
        r'\$(?!\$)([^$]+)\$',
        _store_inline,
        text,
    )

    return text


# ──────────────── LaTeX → HTML 简易转换（回退模式用）───────────────

# 希腊字母映射
_GREEK = {
    'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ε',
    'zeta': 'ζ', 'eta': 'η', 'theta': 'θ', 'iota': 'ι', 'kappa': 'κ',
    'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ', 'pi': 'π',
    'rho': 'ρ', 'sigma': 'σ', 'tau': 'τ', 'upsilon': 'υ', 'phi': 'φ',
    'chi': 'χ', 'psi': 'ψ', 'omega': 'ω',
    'Alpha': 'Α', 'Beta': 'Β', 'Gamma': 'Γ', 'Delta': 'Δ', 'Epsilon': 'Ε',
    'Zeta': 'Ζ', 'Eta': 'Η', 'Theta': 'Θ', 'Iota': 'Ι', 'Kappa': 'Κ',
    'Lambda': 'Λ', 'Mu': 'Μ', 'Nu': 'Ν', 'Xi': 'Ξ', 'Pi': 'Π',
    'Rho': 'Ρ', 'Sigma': 'Σ', 'Tau': 'Τ', 'Upsilon': 'Υ', 'Phi': 'Φ',
    'Chi': 'Χ', 'Psi': 'Ψ', 'Omega': 'Ω',
}

_SYMBOLS = {
    'sum': '∑', 'prod': '∏', 'int': '∫', 'infty': '∞',
    'pm': '±', 'mp': '∓',
    'times': '×', 'div': '÷', 'cdot': '·',
    'leq': '≤', 'le': '≤', 'ge': '≥', 'geq': '≥', 'neq': '≠', 'approx': '≈',
    'equiv': '≡', 'cong': '≅', 'simeq': '≃', 'propto': '∝',
    'sim': '∼', 'mid': '|', 'parallel': '∥',
    'forall': '∀', 'exists': '∃', 'nexists': '∄',
    'to': '→', 'rightarrow': '→', 'leftarrow': '←',
    'uparrow': '↑', 'downarrow': '↓',
    'Rightarrow': '⇒', 'Leftrightarrow': '⇔', 'implies': '⇒', 'iff': '⇔',
    'mapsto': '↦',
    'ldots': '…', 'cdots': '⋯', 'vdots': '⋮', 'ddots': '⋱', 'dots': '…',
    'partial': '∂', 'nabla': '∇',
    'neg': '¬', 'lnot': '¬', 'not': '¬',
    'land': '∧', 'lor': '∨', 'vee': '∨', 'wedge': '∧',
    'in': '∈', 'notin': '∉', 'ni': '∋', 'owns': '∋',
    'subset': '⊂', 'supset': '⊃',
    'subseteq': '⊆', 'supseteq': '⊇',
    'cup': '∪', 'cap': '∩', 'setminus': '∖',
    'circ': '∘', 'bullet': '•', 'star': '⋆',
    'oplus': '⊕', 'ominus': '⊖', 'otimes': '⊗', 'oslash': '⊘', 'odot': '⊙',
    'bigcirc': '○', 'Box': '□', 'Diamond': '◇',
    'triangle': '△', 'triangleleft': '◃', 'triangleright': '▹',
    'angle': '∠', 'measuredangle': '∡',
    'perp': '⊥', 'top': '⊤', 'bot': '⊥',
    'vdash': '⊢', 'dashv': '⊣', 'models': '⊧',
    'langle': '⟨', 'rangle': '⟩',
    'lceil': '⌈', 'rceil': '⌉', 'lfloor': '⌊', 'rfloor': '⌋',
    'Re': 'ℜ', 'Im': 'ℑ', 'aleph': 'ℵ',
    'hbar': 'ℏ', 'ell': 'ℓ', 'wp': '℘',
    'emptyset': '∅', 'varnothing': '∅',
    'tilde': '˜', 'hat': 'ˆ', 'bar': 'ˉ', 'vec': '→',
    'dot': '˙', 'ddot': '¨', 'acute': '´', 'grave': '`',
    'check': 'ˇ', 'breve': '˘',
    'therefore': '∴', 'because': '∵',
    'colon': ':',
}

# 数学函数名 → 直立文本（罗马体）
_MATH_FUNCS = {
    'max': 'max', 'min': 'min', 'log': 'log', 'lg': 'lg', 'ln': 'ln',
    'sin': 'sin', 'cos': 'cos', 'tan': 'tan', 'cot': 'cot',
    'sec': 'sec', 'csc': 'csc',
    'arcsin': 'arcsin', 'arccos': 'arccos', 'arctan': 'arctan',
    'sinh': 'sinh', 'cosh': 'cosh', 'tanh': 'tanh',
    'exp': 'exp', 'dim': 'dim', 'deg': 'deg', 'hom': 'hom',
    'ker': 'ker', 'lim': 'lim', 'det': 'det', 'gcd': 'gcd',
    'sup': 'sup', 'inf': 'inf', 'Pr': 'Pr', 'arg': 'arg',
    'mod': 'mod', 'bmod': 'mod',
}


def _convert_latex(latex: str) -> str:
    """递归转换 LaTeX 内容为 HTML（内部使用，不添加外层包装）。"""
    result = latex

    # 括号内容匹配：允许内部有 \{ \} 转义括号
    # 重要：\\\{ 和 \\\} 必须在 [^{}] 之前，否则 \ 会被 [^{}] 先匹配掉
    _BRACED = r'\{((?:\\\{|\\\}|[^{}])*)\}'

    # 分式 \frac{a}{b}
    def _render_frac(m):
        num = _convert_latex(m.group(1))
        den = _convert_latex(m.group(2))
        return (
            '<span class="frac"><span class="frac-num">' + num +
            '</span><span class="frac-den">' + den + '</span></span>'
        )

    result = _re.sub(r'\\frac' + _BRACED + _BRACED, _render_frac, result)

    # 上标 ^{...} 或 ^单字符
    result = _re.sub(r'\^' + _BRACED, lambda m: '<sup>' + _convert_latex(m.group(1)) + '</sup>', result)
    result = _re.sub(r'\^([a-zA-Z0-9])', r'<sup>\1</sup>', result)

    # 下标 _{...} 或 _单字符
    result = _re.sub(r'_' + _BRACED, lambda m: '<sub>' + _convert_latex(m.group(1)) + '</sub>', result)
    result = _re.sub(r'_([a-zA-Z0-9])', r'<sub>\1</sub>', result)

    # \text{...} / \mathrm{...} / \textbf{...}
    result = _re.sub(r'\\text' + _BRACED, r'\1', result)
    result = _re.sub(r'\\mathrm' + _BRACED, r'\1', result)
    result = _re.sub(r'\\textbf' + _BRACED, r'<b>\1</b>', result)

    # 数学函数名 → 直立罗马体（处理 \max, \sin, \log 等，阻止它们被下级规则匹配为 <code>）
    for name in sorted(_MATH_FUNCS, key=len, reverse=True):
        result = result.replace(
            '\\' + name,
            '<span class="math-func">' + _MATH_FUNCS[name] + '</span>',
        )

    # 合并所有 LaTeX 命令并按长度降序替换，避免短命令误匹配长命令
    _ALL_COMMANDS = {}
    _ALL_COMMANDS.update(_GREEK)
    _ALL_COMMANDS.update(_SYMBOLS)
    for name in sorted(_ALL_COMMANDS, key=len, reverse=True):
        result = result.replace('\\' + name, _ALL_COMMANDS[name])

    # LaTeX 转义括号 \{ \} → 字面括号 { }
    result = result.replace('\\{', '{').replace('\\}', '}')

    # \sqrt{x} → √x, \sqrt[n]{x} → ⁿ√x
    result = _re.sub(r'\\sqrt\[([^\]]+)\]' + _BRACED, r'<span class="sqrt">\1</span>√\2', result)
    result = _re.sub(r'\\sqrt' + _BRACED, r'√\1', result)

    # 处理未被识别的 LaTeX 命令，保留显示（如 \begin, \end, \newcommand 等）
    # 将剩余 \command 用 <code> 包裹，避免在 HTML 中丢失或显示异常
    result = _re.sub(
        r'\\([a-zA-Z]+(?:\*)?)',
        r'<code class="latex-cmd">\\\1</code>',
        result,
    )

    return result


def _latex_to_html(latex: str, display: bool = False) -> str:
    """将简易 LaTeX 公式转为 HTML，处理上下标、分式、希腊字母等。"""
    body = _convert_latex(latex)
    tag = 'div' if display else 'span'
    cls = 'math display' if display else 'math inline'
    return f'<{tag} class="{cls}">{body}</{tag}>'


def _restore_math(html: str, use_latex_convert: bool = False) -> str:
    """将占位符还原为数学公式的 HTML 标签。"""
    for idx, (kind, content) in enumerate(_MATH_BLOCKS):
        placeholder = f"MATHPLACEHOLDER{idx}END"
        if use_latex_convert:
            replacement = _latex_to_html(content, display=(kind == "display"))
        else:
            if kind == "display":
                replacement = f'<span class="math">$${content}$$</span>'
            else:
                replacement = f'<span class="math">${content}$</span>'
        html = html.replace(placeholder, replacement)
    _MATH_BLOCKS.clear()
    return html


# ──────────────── 代码块语法高亮后处理 ────────────────

def _highlight_code_blocks(html: str) -> str:
    """在 markdown 生成的 HTML 中查找代码块并用 Pygments 重新高亮。"""
    if not _HAS_PYGMENTS:
        return html

    def _highlight_match(m):
        lang = m.group(1) or ""
        # markdown 已对代码内容做了 HTML 转义，需要还原后再交给 Pygments
        code = m.group(2)
        import html as _html

        code = _html.unescape(code)

        if lang:
            try:
                lexer = _pyg_get_lexer(lang, stripall=True)
            except _pyg_ClassNotFound:
                lexer = None
            if lexer:
                return _pyg_highlight(
                    code, lexer, _pyg_HtmlFormatter(cssclass='highlight')
                )

        # 无语言或未知语言：保持原始 <pre><code> 结构
        escaped = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        cls = f' class="language-{lang}"' if lang else ""
        return f'<pre><code{cls}>{escaped}</code></pre>'

    # 匹配 markdown 库生成的代码块：<pre><code class="language-xxx">...</code></pre>
    html = _re.sub(
        r'<pre><code class="language-(\S*)">(.*?)</code></pre>',
        _highlight_match,
        html,
        flags=_re.DOTALL,
    )
    return html


# ──────────────── CSS 样式 ────────────────

PREVIEW_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
    font-family: "Noto Sans SC", "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif;
    background: #ffffff;
    color: #333333;
    padding: 28px 36px;
    line-height: 1.85;
    font-size: 15px;
}
h1, h2, h3, h4, h5, h6 {
    color: #1a1a1a;
    margin: 1.5em 0 0.5em;
    line-height: 1.35;
    font-weight: 600;
}
h1 { font-size: 2em;   border-bottom: 1px solid #e0e0e0; padding-bottom: .3em; }
h2 { font-size: 1.5em; border-bottom: 1px solid #eeeeee; padding-bottom: .25em; }
h3 { font-size: 1.2em; color: #333333; }
h4 { font-size: 1em;   color: #444444; }
p  { margin: .8em 0; }
a  { color: #0066cc; text-decoration: none; word-break: break-all; }
a:hover { text-decoration: underline; }
strong { color: #1a1a1a; font-weight: 700; }
em     { color: #444444; font-style: italic; }
del    { color: #999999; }
mark {
    background: #fff3a8;
    color: #333333;
    padding: 1px 3px;
    border-radius: 2px;
}

/* ── 行内代码 ── */
code {
    font-family: "Cascadia Code", "Fira Code", "JetBrains Mono", "SF Mono",
                 "Source Code Pro", Consolas, "Courier New", monospace;
    font-size: .87em;
    background: #f4f4f4;
    color: #c7254e;
    padding: .15em .45em;
    border-radius: 3px;
    border: 1px solid #e8e8e8;
    word-break: break-word;
}

/* ── 代码块容器 ── */
pre {
    display: block;
    background: #f6f8fa;
    border: 1px solid #d5d8dc;
    border-radius: 8px;
    padding: 18px 22px;
    overflow-x: auto;
    margin: 1.2em 0;
    line-height: 1.6;
}
pre code {
    display: block;
    background: none;
    color: #24292f;
    padding: 0;
    font-size: .875em;
    line-height: 1.65;
    border: none;
    font-family: "Cascadia Code", "Fira Code", "JetBrains Mono", "SF Mono",
                 "Source Code Pro", Consolas, "Courier New", monospace;
    white-space: pre;
    tab-size: 4;
    -moz-tab-size: 4;
}

/* Pygments 语法高亮容器 — 独立卡片样式 */
.highlight {
    display: block;
    background: #f6f8fa;
    border: 1px solid #d5d8dc;
    border-radius: 8px;
    margin: 1.2em 0;
    overflow-x: auto;
    box-shadow: 0 1px 2px rgba(0,0,0,.04);
}
.highlight pre {
    background: transparent !important;
    border: none;
    border-radius: 0;
    padding: 18px 22px;
    margin: 0;
    box-shadow: none;
}
.highlight code {
    background: none;
    color: #24292f;
    padding: 0;
    font-size: .875em;
    line-height: 1.65;
    border: none;
    font-family: "Cascadia Code", "Fira Code", "JetBrains Mono", "SF Mono",
                 "Source Code Pro", Consolas, "Courier New", monospace;
    white-space: pre;
    tab-size: 4;
    -moz-tab-size: 4;
}

blockquote {
    border-left: 3px solid #c0c7ce;
    margin: 1.2em 0;
    padding: 10px 18px;
    background: #f8f9fa;
    border-radius: 0 6px 6px 0;
    color: #555555;
}
blockquote p { margin: .4em 0; }

ul, ol { padding-left: 1.8em; margin: .8em 0; }
li { margin: .35em 0; }
li::marker { color: #555555; }

/* ── 任务列表 ── */
input[type="checkbox"] {
    margin-right: 6px;
    accent-color: #0066cc;
}

table { width: 100%; border-collapse: collapse; margin: 1.2em 0; font-size: .92em; overflow-x: auto; display: block; }
th {
    background: #f5f5f5;
    color: #333333;
    font-weight: 600;
    padding: 9px 14px;
    text-align: left;
    border: 1px solid #d0d0d0;
}
td { padding: 8px 14px; border: 1px solid #e0e0e0; }
tr:nth-child(even) td { background: #fafafa; }
tr:hover td { background: #f0f4ff; }
hr { border: none; border-top: 1px solid #e0e0e0; margin: 2em 0; }
img { max-width: 100%; border-radius: 4px; margin: .5em 0; }
.empty-hint {
    display: flex; align-items: center; justify-content: center;
    height: 200px; color: #999999; font-size: 14px;
}

/* 数学公式 */
.math { margin: 0; }
.math.display { display: block; margin: 1.2em 0; text-align: center; }
.math.inline {
    color: #333333;
    font-family: "Latin Modern Math", "Cambria Math", "STIX Two Math", serif;
    background: #f8f9fa;
    padding: 1px 3px;
    border-radius: 2px;
}
.math-func {
    font-family: "Latin Modern Math", "Cambria Math", "STIX Two Math", serif;
    font-style: normal;
}
.frac { display: inline-block; vertical-align: middle; text-align: center; }
.frac-num { display: block; border-bottom: 1px solid #0066cc; padding: 0 4px; }
.frac-den { display: block; padding: 0 4px; }
.sqrt { font-size: .8em; vertical-align: top; }
/* 未识别 LaTeX 命令 */
code.latex-cmd {
    font-family: "Cascadia Code", "Fira Code", Consolas, "Courier New", monospace;
    font-size: .82em;
    background: #fafafa;
    color: #0066cc;
    padding: 0 .25em;
    border: 1px solid #e8e8e8;
    border-radius: 2px;
}
/* KaTeX */
.katex { color: #333333; }
.katex-display { margin: 1.2em 0; }
.katex-display > .katex { display: inline-block; text-align: left; }
"""

# ──────────────── 列表规范化 ────────────────
# markdown 解析器要求列表前有空行，但用户常省略空行
# 此函数在列表项前自动插入空行，提供类似 Typora 的宽松解析体验


def _normalize_lists(text: str) -> str:
    """在列表项前插入空行，确保 markdown 解析器正确识别列表。"""
    lines = text.split('\n')
    result = []
    _LIST_RE = _re.compile(r'^(\s{0,3})([-*+]|\d{1,9}\.)(\s+|$)')

    for i, line in enumerate(lines):
        is_list = bool(_LIST_RE.match(line))

        if i > 0 and is_list:
            prev = lines[i - 1]
            prev_is_list = bool(_LIST_RE.match(prev))
            prev_is_blank = prev.strip() == ''
            prev_is_block = prev.startswith('```') or prev.startswith('>')
            if not prev_is_list and not prev_is_blank and not prev_is_block:
                result.append('')

        result.append(line)

    return '\n'.join(result)


# ──────────────── Markdown 扩展 ────────────────

MD_EXTENSIONS = [
    "fenced_code",
    "tables",
    "toc",
    "attr_list",
    "def_list",
    "footnotes",
    "sane_lists",
]

# KaTeX CDN（仅 WebEngine 使用）
KATEX_CSS = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css"
KATEX_JS = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"
KATEX_AUTO = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"


def _build_html_webengine(body_html: str) -> str:
    """构建完整 HTML 页面（WebEngine 版本，含 KaTeX）。"""
    pygments_css_block = f"\n{_PYGMENTS_CSS}" if _PYGMENTS_CSS else ""
    return f"""<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8"/>
<link rel="stylesheet" href="{KATEX_CSS}"/>
<style>{PREVIEW_CSS}{pygments_css_block}</style>
<script src="{KATEX_JS}"></script>
<script src="{KATEX_AUTO}"></script>
</head>
<body>
{body_html}
<script>
(function() {{
    try {{
        renderMathInElement(document.body, {{
            delimiters: [
                {{left: "$$", right: "$$", display: true}},
                {{left: "$", right: "$", display: false}},
                {{left: "\\\\[", right: "\\\\]", display: true}},
                {{left: "\\\\(", right: "\\\\)", display: false}}
            ],
            throwOnError: false
        }});
    }} catch(e) {{}}
}})();
</script>
</body>
</html>"""


# QTextBrowser 兼容的 CSS 覆写（Qt 富文本引擎不支持 flex、border-radius、rgba 等）
_FALLBACK_CSS = """
.empty-hint {
    display: block; text-align: center; padding: 80px 0;
    height: auto; color: #999999; font-size: 14px;
}
code {
    font-family: "Cascadia Code", "Fira Code", "JetBrains Mono",
                 Consolas, "Courier New", monospace;
    font-size: .87em; color: #c7254e;
    background: #f4f4f4;
    border: 1px solid #e8e8e8;
    padding: 1px 5px;
}
pre {
    display: block;
    background: #f6f8fa;
    border: 2px solid #d5d8dc;
    padding: 18px 22px;
    margin: 1.2em 0;
}
pre code {
    display: block;
    background: none; color: #24292f; padding: 0;
    font-size: .875em; line-height: 1.65;
    font-family: "Cascadia Code", "Fira Code", "JetBrains Mono",
                 Consolas, "Courier New", monospace;
    border: none;
}
.highlight {
    display: block;
    background: #f6f8fa;
    border: 2px solid #d5d8dc;
    margin: 1.2em 0;
}
.highlight pre { background: transparent; border: none; padding: 18px 22px; margin: 0; }
.highlight code {
    background: none; color: #24292f; padding: 0;
    font-size: .875em; line-height: 1.65;
    font-family: "Cascadia Code", "Fira Code", "JetBrains Mono",
                 Consolas, "Courier New", monospace;
    border: none;
}
blockquote { border-left: 3px solid #c0c7ce; margin: 1.2em 0; padding: 10px 18px; background: #f8f9fa; }
mark { background: #fff3a8; color: #333333; }
.math { font-family: Consolas, "Courier New", monospace; font-size: .92em; }
.math.display { display: block; margin: 1.2em 0; text-align: center; background: #fafafa; padding: 10px; }
.math.inline { color: #333333; background: #f5f5f5; padding: 1px 3px; }
.math-func { font-style: normal; }
.frac-num { display: block; border-bottom: 1px solid #0066cc; padding: 0 3px; }
.frac-den { display: block; padding: 0 3px; }
code.latex-cmd {
    font-family: "Cascadia Code", Consolas, "Courier New", monospace;
    font-size: .82em; color: #0066cc;
    background: #fafafa; border: 1px solid #e8e8e8;
    padding: 0 2px;
}
"""


def _build_html_fallback(body_html: str) -> str:
    """构建完整 HTML 页面（QTextBrowser 回退版本，不含 KaTeX JS）。"""
    pygments_css_block = f"\n{_PYGMENTS_CSS}" if _PYGMENTS_CSS else ""
    return f"""<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8"/>
<style>{PREVIEW_CSS}{pygments_css_block}{_FALLBACK_CSS}</style>
</head>
<body>
{body_html}
</body>
</html>"""


# ──────────────── 高亮标记后处理（==text== → <mark>）───────────────


def _add_highlight(html: str) -> str:
    """在 HTML 中将 ==text== 转换为 <mark>text</mark>，跳过代码块内部。"""
    # 临时保护代码块 / 行内代码，避免误替换其中的 ==
    _PROTECTED = []

    def _store(m):
        idx = len(_PROTECTED)
        _PROTECTED.append(m.group(0))
        return f"PROTECTBLOCK{idx}END"

    html = _re.sub(
        r'<(pre|code|script)\b[^>]*>.*?</\1>',
        _store,
        html,
        flags=_re.DOTALL,
    )

    # ==text== → <mark>text</mark>
    html = _re.sub(r'==(.+?)==', r'<mark>\1</mark>', html)

    # 还原保护的代码块
    for idx, block in enumerate(_PROTECTED):
        html = html.replace(f"PROTECTBLOCK{idx}END", block)

    return html


# ──────────────── 任务列表后处理（- [ ] / - [x] → 复选框）───────────────


def _add_task_lists(html: str) -> str:
    """在列表项中将 [ ] 和 [x] 转换为复选框。"""
    html = _re.sub(
        r'(<li[^>]*>)\s*\[ \]\s+',
        r'\1<input type="checkbox" disabled=""> ',
        html,
    )
    html = _re.sub(
        r'(<li[^>]*>)\s*\[[xX]\]\s+',
        r'\1<input type="checkbox" disabled="" checked=""> ',
        html,
    )
    return html


def _render_markdown(md_text: str, use_latex_converter: bool = False) -> str:
    """Markdown → HTML 渲染管线。

    1. 规范化列表（在列表前插入空行）
    2. 保护数学公式（避免 markdown 解析器误处理 $ 符号）
    3. 调用 markdown 库转换
    4. 还原数学公式
    5. 高亮标记 ==text== → <mark>（后处理，可正确处理内含 markdown 语法）
    6. 任务列表 [- ] [-x] → 复选框
    7. 对代码块应用 Pygments 语法高亮
    """
    if not md_text.strip():
        return ""

    text = _normalize_lists(md_text)
    text = _protect_math(text)
    html = markdown.markdown(text, extensions=MD_EXTENSIONS)
    html = _restore_math(html, use_latex_convert=use_latex_converter)
    html = _add_highlight(html)
    html = _add_task_lists(html)
    html = _highlight_code_blocks(html)
    return html


# ──────────────── 尝试使用 WebEngine ────────────────
import sys as _sys

try:
    from PyQt5.QtWebEngineWidgets import QWebEngineView

    class PreviewWidget(QWebEngineView):
        def __init__(self, parent=None):
            super().__init__(parent)
            self._current_html = ""
            self.page().setBackgroundColor(
                __import__("PyQt5.QtGui", fromlist=["QColor"]).QColor("#ffffff")
            )
            self.setHtml(
                _build_html_webengine(
                    '<div class="empty-hint">开始输入 Markdown，预览将出现在这里</div>'
                )
            )

        def render(self, md_text: str):
            if not md_text.strip():
                html = _build_html_webengine(
                    '<div class="empty-hint">开始输入 Markdown，预览将出现在这里</div>'
                )
            else:
                html = _build_html_webengine(_render_markdown(md_text))
            self._current_html = html
            self.page().runJavaScript(
                "window.scrollY", lambda y: self._set_html_with_scroll(html, y)
            )

        def _set_html_with_scroll(self, html, scroll_y):
            self.setHtml(html)
            if scroll_y:
                self.page().runJavaScript(f"window.scrollTo(0, {scroll_y})")

        def get_full_html(self):
            return self._current_html

    _USE_WEBENGINE = True

except ImportError:
    _USE_WEBENGINE = False

# ──────────────── 回退到 QTextBrowser ────────────────
if not _USE_WEBENGINE:
    from PyQt5.QtWidgets import QTextBrowser

    class PreviewWidget(QTextBrowser):
        def __init__(self, parent=None):
            super().__init__(parent)
            self._md_text = ""
            self.setOpenExternalLinks(True)
            self.setStyleSheet("""
                QTextBrowser {
                    background: #ffffff;
                    color: #333333;
                    border: none;
                    padding: 20px;
                    font-family: "Microsoft YaHei", sans-serif;
                    font-size: 14px;
                }
                QScrollBar:vertical { background: #f5f5f5; width: 10px; border-left: 1px solid #e0e0e0; }
                QScrollBar::handle:vertical { background: #c0c0c0; border-radius: 5px; }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
            """)
            self.setPlaceholderText("开始输入 Markdown，预览将出现在这里")

        def render(self, md_text: str):
            self._md_text = md_text
            if not md_text.strip():
                self.setHtml("")
                return
            self.setHtml(_build_html_fallback(_render_markdown(md_text, use_latex_converter=True)))

        def get_full_html(self):
            return _build_html_fallback(_render_markdown(self._md_text, use_latex_converter=True))
