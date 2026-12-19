"""Policy regression tests use temporary invented files, never research data."""
import importlib.util
import json
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]


def script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT/'scripts'/f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture_repository(tmp_path):
    (tmp_path/'results/figures').mkdir(parents=True)
    (tmp_path/'results/figures/FIGURE_MANIFEST.json').write_text('[]', encoding='utf-8')
    (tmp_path/'docs/reproducibility').mkdir(parents=True)
    (tmp_path/'docs/reproducibility/code_provenance.json').write_text('[]', encoding='utf-8')
    return tmp_path


def test_publication_gate_rejects_weight_artifact(tmp_path):
    root = fixture_repository(tmp_path)
    (root/'toy.joblib').write_bytes(b'toy fixture; not a serialized model')
    result = script('validate_repository').validate(root)
    assert not result['passed']
    assert any('forbidden' in error for error in result['failures'])


def test_publication_gate_rejects_unreviewed_image(tmp_path):
    root = fixture_repository(tmp_path)
    (root/'toy.png').write_bytes(b'toy fixture; not a real image')
    assert not script('validate_repository').validate(root)['passed']


def test_publication_gate_rejects_saved_output(tmp_path):
    root = fixture_repository(tmp_path)
    notebook = {'metadata': {}, 'cells': [{'cell_type': 'code', 'source': ['1'], 'execution_count': 1,
                                          'outputs': [{'output_type': 'stream', 'text': ['toy']}]}]}
    (root/'toy.ipynb').write_text(json.dumps(notebook), encoding='utf-8')
    result = script('validate_repository').validate(root)
    assert not result['passed']
    assert any('outputs' in error for error in result['failures'])


def test_publication_gate_rejects_record_prediction_columns(tmp_path):
    root = fixture_repository(tmp_path)
    (root/'toy.csv').write_text('id,label,prediction\ntoy-record,0,1\n', encoding='utf-8')
    assert not script('validate_repository').validate(root)['passed']


def test_figure_labels_are_xml_escaped():
    render = script('render_aggregate_figures').render_bars
    result = render('<script>toy</script>', [('toy & <label>', 0.5)], 'toy.json')
    assert '<script>' not in result
    assert '&lt;script&gt;' in result
    assert 'toy &amp; &lt;label&gt;' in result


@pytest.mark.parametrize('value', [-0.1, 1.1, float('nan')])
def test_figure_invalid_aggregate_rejected(value):
    with pytest.raises(ValueError):
        script('render_aggregate_figures').render_bars('toy', [('toy', value)], 'toy.json')
