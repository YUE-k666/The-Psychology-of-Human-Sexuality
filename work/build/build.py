#!/usr/bin/env python3
"""合并译文并生成 PDF / DOCX / EPUB。用法：python3 -I build.py /path/to/pandoc（需 pandoc>=3）"""
import os, re, subprocess, sys, glob
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(W); B = W + '/build'
PANDOC = sys.argv[1] if len(sys.argv) > 1 else 'pandoc'
NAME = '人类性心理学（第3版）中文版'
order = ['ch%02d' % i for i in range(16)] + ['epilogue', 'ch16']
parts = []
for n in order:
    t = open(W + '/zh/%s.md' % n, encoding='utf-8').read().strip()
    # 统一排版：中文与英文、数字之间不留空格
    t = re.sub(r'(?<=[\u4e00-\u9fff，。、；：）》”]) (?=[A-Za-z0-9])|(?<=[A-Za-z0-9.%)]) (?=[\u4e00-\u9fff（《“])', '', t)
    r = W + '/src/%s.refs.md' % n
    if os.path.exists(r):
        t += '\n\n## 参考文献\n\n::: refs\n' + open(r, encoding='utf-8').read().strip() + '\n:::'
    parts.append(t)
open(B + '/book.md', 'w', encoding='utf-8').write('\n\n'.join(parts) + '\n')
meta = ['-M', 'title=人类性心理学（第3版）', '-M', 'author=[美] Justin J. Lehmiller 著',
        '-M', 'date=中文译本（AI翻译，仅供个人学习使用，请勿传播）', '-M', 'lang=zh-CN']
base = [PANDOC, B + '/book.md', '-f', 'markdown-tex_math_dollars-citations', '--resource-path', W,
        '--lua-filter', B + '/filter.lua', '--toc', '--toc-depth=2', '--top-level-division=chapter'] + meta
def run(extra):
    subprocess.run(base + extra, check=True, cwd=W)
run(['-s', '-o', B + '/book.tex', '-H', B + '/header.tex', '-V', 'documentclass=ctexbook',
     '-V', 'classoption=UTF8', '-V', 'classoption=openany', '-V', 'classoption=oneside', '-V', 'classoption=fontset=none',
     '-V', 'CJKmainfont=Noto Serif CJK SC', '-V', 'CJKsansfont=Noto Sans CJK SC', '-V', 'CJKmonofont=Noto Sans Mono CJK SC',
     '-V', 'mainfont=Liberation Serif', '-V', 'sansfont=Liberation Sans', '-V', 'fontsize=11pt',
     '-V', 'geometry=a4paper,margin=2.3cm', '-V', 'colorlinks=true', '-V', 'linkcolor=bookblue', '-V', 'urlcolor=bookblue'])
for i in range(2 + 1):
    p = subprocess.run(['xelatex', '-interaction=nonstopmode', '-output-directory', B, B + '/book.tex'],
                       cwd=W, stdout=subprocess.PIPE)
if os.path.exists(B + '/book.pdf'):
    os.replace(B + '/book.pdf', OUT + '/' + NAME + '.pdf')
print('xelatex exit', p.returncode)
run(['-o', OUT + '/' + NAME + '.docx', '--reference-doc', B + '/reference.docx'])
run(['-o', OUT + '/' + NAME + '.epub', '--css', B + '/epub.css', '--split-level=1',
     '--epub-cover-image', W + '/images/cover.jpg'])
print('done')
