"""Launch a clean, local inference session. All inputs are synthetic."""
from pathlib import Path
import argparse
import json
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "integrations")]

from host import Qwen, check_assets, loopback_only


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--probe", action="store_true", help="verify local generation only")
    parser.add_argument("--engines", nargs="+", choices=("graphiti", "hindsight", "full"),
                        default=["graphiti", "hindsight", "full"])
    parser.add_argument("--smoke", action="store_true", help="separate integration fixture")
    parser.add_argument("--scenario", action="append")
    parser.add_argument("--variant", action="append")
    args = parser.parse_args()
    args.runtime = args.runtime.resolve(strict=True)
    args.out = args.out.resolve()
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    sys.addaudithook(loopback_only)
    check_assets(args.runtime)
    with tempfile.TemporaryDirectory(prefix="mb-model-") as td:
        model = Qwen(args.runtime, Path(td), args.out, "0" if args.cpu else "all")
        with model.running() as config:
            if args.probe:
                answer = model.complete({"messages": [{"role": "user", "content":
                    'A fictional package was marked J42. Reply with just the three-character mark.'}],
                    "max_tokens": 40})
                print(answer["choices"][0]["message"]["content"], flush=True)
                if "J42" not in answer["choices"][0]["message"]["content"]:
                    raise RuntimeError("Probe failed")
            else:
                from harness import run
                run(args, model, config)
    print(json.dumps({"model_stopped": True, "calls": len(model.calls)}), flush=True)


if __name__ == "__main__":
    main()
