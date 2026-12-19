"""Explicit opt-in entry point for extracted historical training; not used in Phase 3."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('track', choices=['conversation', 'image', 'image-baseline', 'sms-reference'])
    parser.add_argument('--allow-training', action='store_true')
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--task', required=True)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--sanity-gate', type=Path)
    args = parser.parse_args(argv)
    if not args.allow_training:
        parser.error('Training is opt-in; read reproduction.md and use --allow-training')
    if args.track == 'conversation':
        from training.conversation import run_training
        return run_training(args.input, args.output, args.task)
    if args.track == 'image':
        if args.baseline is None:
            parser.error('--baseline is required for historical image tasks')
        from training.image_ablations import run_image_experiment
        return run_image_experiment(args.task, args.input, args.output, args.baseline)
    if args.track == 'image-baseline':
        if args.sanity_gate is None:
            parser.error('--sanity-gate is required for historical baselines')
        from training.image_baselines import run_baseline
        return run_baseline(args.input, args.output, args.sanity_gate, args.task)
    from training.sms_reference import run_sms_reference
    return run_sms_reference(args.task, args.input, args.output)

if __name__ == '__main__':
    main()
