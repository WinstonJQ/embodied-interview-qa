#!/usr/bin/env python3
"""Check canonical question coverage and generated HTML before publishing."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import ast
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.questions, self.hashes = [], [], [], []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        if tag == 'details' and 'qa' in a.get('class', '').split():
            assert 'open' not in a, 'Question should start collapsed'
            self.questions.append(a.get('id'))
        if tag == 'meta' and a.get('name') == 'aris:source-sha256':
            self.hashes.append(a.get('content'))


def main():
    pages = json.loads((ROOT / 'notes/2026-12-03_editorial_manifest.json').read_text())['pages']
    documents, total, code_total = {}, 0, 0
    coverage = []
    for item in pages:
        md = ROOT / 'docs/interviews' / (item['slug'] + '.md')
        source = md.read_text()
        html = md.with_suffix('.html')
        rendered = html.read_text()
        document = Page(rendered)
        assert len(document.ids) == len(set(document.ids)), f'Duplicate anchors: {md.name}'
        assert len(document.questions) == item['count'], f'Question count: {md.name}'
        assert document.hashes == [hashlib.sha256(md.read_bytes()).hexdigest()], f'Stale HTML: {md.name}'
        assert '{{' not in rendered, f'Unexpanded template: {md.name}'
        assert source.startswith(f"# {item['label']} · {item['title']}\n\n{item['intro']}\n"), md.name
        questions = re.findall(r'<details\b[^>]*>[\s\S]*?</details>', source)
        for question in questions:
            assert '**易错**：' in question, f'Missing reminder: {md.name}'
            assert '**答**：' in question or ('**考察点**：' in question and '**实现**：' in question), md.name
            for code in re.findall(r'```python\n([\s\S]*?)```', question):
                tree = ast.parse(code)
                for node in ast.walk(tree):
                    for attr in ('body', 'orelse', 'finalbody'):
                        body = getattr(node, attr, [])
                        if isinstance(body, list):
                            assert all(ast.dump(a) != ast.dump(b) for a, b in zip(body, body[1:])), f'Repeated code: {md.name}'
                code_total += 1
        for table in re.findall(r'(?:^\|.*\n)+', source, re.M):
            counts = [len(re.split(r'(?<!\\)\|', row.strip().strip('|'))) for row in table.splitlines()]
            assert len(set(counts)) == 1, f'Table column mismatch: {md.name}'
        documents[html.resolve()] = document
        total += len(document.questions)
        coverage.append({'path': str(md.relative_to(ROOT)), 'questions': len(document.questions), 'sha256': document.hashes[0]})
    index = ROOT / 'docs/index.html'
    documents[index.resolve()] = Page(index.read_text())
    for file, document in documents.items():
        for link in document.links:
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc:
                continue
            target = (file.parent / unquote(parsed.path)).resolve() if parsed.path else file
            assert target.exists(), f'Missing local target {file.name}: {link}'
            if parsed.fragment and target.suffix == '.html':
                other = documents.get(target) or Page(target.read_text())
                assert unquote(parsed.fragment) in other.ids, f'Missing anchor {file.name}: {link}'
    for old, new in [('09_frontier', 'appendix_agents'), ('10_evaluation', '09_benchmarks')]:
        redirect = (ROOT / 'docs/interviews' / (old + '.html')).read_text()
        assert new + '.html' in redirect and 'location.hash' in redirect
    assert (total, code_total) == (485, 84)
    for filename in ('2026-12-03_full_editorial.json', '2026-12-03_full_technical.json'):
        review = json.loads((ROOT / 'notes/reviews' / filename).read_text())
        assert review['verdict'] == 'PASS', f'Review is pending: {filename}'
        for entry in coverage:
            path = entry['path']
            assert review['reviewed_files_sha256'][path] == entry['sha256'], f'Review hash mismatch: {filename}: {path}'
            source = (ROOT / path).read_text()
            ids = [re.sub(r'^✍\s*', '', q) for q in re.findall(r'<summary>[^\n]*?<b>(.*?)</b>', source)]
            assert review['per_file_coverage'][path] == ids, f'Review coverage mismatch: {filename}: {path}'
    result = {'verdict': 'PASS', 'questions': total, 'python_syntax_checked': code_total,
              'checks': ['counts', 'uniform introductions', 'answer fields', 'unique anchors', 'collapsed questions',
                         'generated source hashes', 'table columns', 'local links', 'legacy redirect fragments', 'adjacent code duplication'],
              'coverage': coverage}
    output = ROOT / 'notes/reviews/2026-12-03_site_validation.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(f'PASS: {total} questions, {code_total} Python snippets, ten canonical pages and homepage')

if __name__ == '__main__':
    main()
