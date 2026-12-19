"""Prove imports/help/refused training do not touch models or require ML imports."""
import importlib
import importlib.abc
import subprocess
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('name', ['preprocessing.conversation', 'preprocessing.image', 'preprocessing.split_validation',
                                 'training.conversation', 'training.image_baselines', 'training.image_ablations', 'training.sms_reference',
                                 'evaluation.classification', 'evaluation.validation', 'explainability.text', 'explainability.image'])
def test_import_is_safe_without_frameworks(name):
    code = '''import importlib, importlib.abc, sys
class BlockML(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {'numpy','pandas','sklearn','tensorflow','torch','transformers','matplotlib','joblib','datasets'}:
            raise RuntimeError('Optional ML import attempted at module import')
sys.meta_path.insert(0, BlockML())
sys.path.insert(0, sys.argv[1])
importlib.import_module(sys.argv[2])
'''
    result = subprocess.run([sys.executable, '-B', '-c', code, str(ROOT/'src'), name], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr


def test_training_help_does_not_import_frameworks():
    result = subprocess.run([sys.executable, '-B', str(ROOT/'scripts/train_research.py'), '--help'], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0
    assert '--allow-training' in result.stdout


def test_training_requires_explicit_opt_in(tmp_path):
    output = tmp_path/'not-created'
    result = subprocess.run([sys.executable, '-B', str(ROOT/'scripts/train_research.py'), 'conversation',
                             '--task', 'tfidf', '--input', str(tmp_path), '--output', str(output)],
                            capture_output=True, text=True, timeout=15)
    assert result.returncode != 0
    assert 'Training is opt-in' in result.stderr
    assert not output.exists()
