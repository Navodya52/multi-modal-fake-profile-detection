"""Local publication/static gate. Reads repository artifacts only; never imports ML."""
import ast
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = {'.git', '__pycache__', '.pytest_cache', '.ruff_cache'}
ALLOWED = {'.py', '.md', '.json', '.toml', '.txt', '.csv', '.ipynb', '.svg', '.png'}
SECRET = re.compile(r'sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----')
RECORD_ID = re.compile(r'(?<![A-Za-z0-9_])(?:C\d{3,5}|pilot_[A-Za-z]+_C\d+)(?![A-Za-z0-9_])')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(root=ROOT):
    failures = []
    counts = {'files': 0, 'python_syntax': 0, 'notebooks': 0, 'reviewed_pngs': 0, 'svg_figures': 0}
    manifest_path = root/'results/figures/FIGURE_MANIFEST.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    pngs = {entry['path']: entry for entry in manifest if entry['path'].endswith('.png')}
    private_parts = ('content', 'drive', 'MyDrive')
    private_prefixes = ['/' + '/'.join(private_parts[:2]), '/' + private_parts[2]]
    private_account = re.compile(r'[A-Za-z]:[/\\]Users[/\\]|'
                                 + re.escape('/' + 'Users' + '/') + '|'
                                 + re.escape('/' + 'home' + '/')
                                 + r'|https?://(?:drive|docs)\.google\.com')
    for path in sorted(root.rglob('*')):
        if any(part in EXCLUDED_PARTS for part in path.relative_to(root).parts):
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        counts['files'] += 1
        if path.is_symlink():
            failures.append(relative + ': symlink')
            continue
        if path.name == '.gitignore':
            continue
        if path.suffix not in ALLOWED:
            failures.append(relative + ': forbidden/unreviewed extension')
            continue
        if path.suffix == '.png':
            if relative not in pngs or sha(path) != pngs[relative]['sha256']:
                failures.append(relative + ': image not in reviewed exact-hash allowlist')
            else:
                counts['reviewed_pngs'] += 1
            continue
        try:
            text = path.read_text(encoding='utf-8-sig')
        except UnicodeError:
            failures.append(relative + ': unexpected binary content')
            continue
        if SECRET.search(text) or RECORD_ID.search(text) or private_account.search(text) or any(s in text for s in private_prefixes):
            failures.append(relative + ': credential/record-identifier/private-path pattern')
        if path.stat().st_size > 2 * 1024**2:
            failures.append(relative + ': unexpectedly large publication file')
        try:
            if path.suffix == '.py':
                compile(text, relative, 'exec', dont_inherit=True)  # compile only, never execute
                counts['python_syntax'] += 1
            elif path.suffix == '.json':
                json.loads(text)
            elif path.suffix == '.ipynb':
                notebook = json.loads(text)
                counts['notebooks'] += 1
                for cell in notebook['cells']:
                    if cell.get('outputs') or cell.get('execution_count') is not None or cell.get('attachments') or cell.get('metadata'):
                        failures.append(relative + ': outputs/execution/attachment/cell metadata retained')
                if set(notebook.get('metadata', {})) - {'language_info', 'kernelspec'}:
                    failures.append(relative + ': unreviewed notebook metadata')
            elif path.suffix == '.csv':
                reader = csv.DictReader(text.splitlines())
                columns = set(reader.fieldnames or [])
                if columns & {'id', 'conversation_id', 'group_id', 'text', 'conversation_text', 'image_path', 'filepath', 'prediction', 'probability'}:
                    failures.append(relative + ': record-level CSV columns')
                if relative.startswith('results/training_curves/'):
                    for row in reader:
                        for value in row.values():
                            if value:
                                float(value)
            elif path.suffix == '.svg':
                counts['svg_figures'] += 1
                if any(s in text.lower() for s in ['<image', '<script', 'data:image', 'xlink:href', 'foreignobject']):
                    failures.append(relative + ': embedded/unreviewed SVG content')
        except (ValueError, SyntaxError, KeyError, TypeError) as exc:
            failures.append(relative + ': parse/structure failure: ' + str(exc))
    for entry in manifest:
        path = root/entry['path']
        if not path.is_file() or sha(path) != entry['sha256']:
            failures.append(entry['path'] + ': figure hash mismatch/missing')
    provenance_path = root/'docs/reproducibility/code_provenance.json'
    for entry in json.loads(provenance_path.read_text(encoding='utf-8')):
        path = root/entry['repository_path']
        if not path.is_file() or sha(path) != entry['destination_sha256']:
            failures.append(entry['repository_path'] + ': extracted-code provenance hash mismatch')
    if (root/'.git').exists():
        failures.append('Unexpected .git directory in local candidate')
    return {'passed': not failures, 'counts': counts, 'failures': failures,
            'scope': 'technical local checks, not publication-rights clearance or exhaustive semantic privacy proof'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
