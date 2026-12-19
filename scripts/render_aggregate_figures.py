"""Render saved development aggregates only; no models, private records or new metrics."""
import argparse
import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render_bars(title, data, source, ylabel='Macro-F1'):
    width = 1000
    height = 160 + len(data) * 42
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="20" y="30" font-family="sans-serif" font-size="19">{html.escape(title)}</text>']
    for i, (name, value) in enumerate(data):
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError('Invalid saved aggregate')
        y = 65 + i * 42
        parts += [f'<text x="20" y="{y+18}" font-family="sans-serif" font-size="13">{html.escape(name)}</text>',
                  f'<rect x="330" y="{y}" width="{value*540:.3f}" height="25" fill="#28708e"/>',
                  f'<text x="{340+value*540:.3f}" y="{y+18}" font-family="sans-serif" font-size="13">{value:.4f}</text>']
    parts += [f'<text x="330" y="{height-45}" font-family="sans-serif" font-size="12">{html.escape(ylabel)}; axis range 0–1; saved development aggregates</text>',
              f'<text x="20" y="{height-18}" font-family="sans-serif" font-size="11">{html.escape(source)}</text>', '</svg>']
    return '\n'.join(parts) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New directory; existing output is never overwritten')
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=False)
    definitions = [
        ('generator_holdout_macro_f1.svg', 'Synthetic generator holdout — development-only refits', 'results/conversation/robustness/T11A_leave_one_generator_out.json', lambda r: r['held_out_generator']+' / '+r['model']),
        ('conversation_validation_macro_f1.svg', 'Six synthetic-conversation validation comparisons', 'results/conversation/validation_comparison.json', lambda r: r['model']+' / '+r['variant']),
        ('image_validation_macro_f1.svg', 'Image validation comparison — selected by validation macro-F1', 'results/image/validation_comparison.json', lambda r: r['model']),
    ]
    for filename, title, source, label in definitions:
        rows = json.loads((ROOT/source).read_text(encoding='utf-8'))
        data = [(label(row), float(row['macro_f1'])) for row in rows]
        with (args.output/filename).open('x', encoding='utf-8', newline='') as stream:
            stream.write(render_bars(title, data, source))


if __name__ == '__main__':
    main()
