# -*- coding: utf-8 -*-
"""扫描 ZP/ 目录，生成作品清单 ZP/works.json，并同步 index.html 里的内联兜底数据。
只要 ZP/ 下有文件增删改，GitHub Action 就会自动跑一遍这个脚本。
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZP = os.path.join(ROOT, 'ZP')
IMG = ('.jpg', '.jpeg', '.png', '.webp', '.gif')
TXT = os.path.join(ZP, 'works.json')


def read_title(folder):
    for f in sorted(os.listdir(folder)):
        if f.lower() == 's.txt':
            try:
                with io.open(os.path.join(folder, f), encoding='utf-8', errors='ignore') as fh:
                    for line in fh.read().splitlines():
                        if line.strip():
                            return line.strip()
            except Exception:
                pass
    return None


def build():
    projects = []
    for name in sorted(os.listdir(ZP)):
        p = os.path.join(ZP, name)
        if not os.path.isdir(p):
            continue
        title = read_title(p) or name
        cover = None
        for f in sorted(os.listdir(ZP)):
            low = f.lower()
            if low.startswith(name.lower() + '.') and low.endswith(IMG):
                cover = 'ZP/' + f
                break
        plans, renders = [], []
        for sub, bucket in (('彩平', plans), ('效果图', renders)):
            d = os.path.join(p, sub)
            if not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d), key=lambda s: s):
                if f.lower().endswith(IMG):
                    bucket.append('ZP/%s/%s/%s' % (name, sub, f))
        projects.append({
            'folder': name,
            'title': title,
            'cover': cover,
            'plans': plans,
            'renders': renders,
        })
    return {'projects': projects}


def main():
    data = build()
    with io.open(TXT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(data, ensure_ascii=False, indent=1))

    hp = os.path.join(ROOT, 'index.html')
    with io.open(hp, encoding='utf-8') as fh:
        s = fh.read()
    blob = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    s2 = re.sub(r'window\.__WORKS__=\{"projects":.*?\};',
                lambda m: 'window.__WORKS__=' + blob + ';', s, count=1, flags=re.S)
    if s2 != s:
        with io.open(hp, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(s2)

    for p in data['projects']:
        print('%s -> %s | 彩平 %d | 效果图 %d' % (p['folder'], p['title'], len(p['plans']), len(p['renders'])))


if __name__ == '__main__':
    main()