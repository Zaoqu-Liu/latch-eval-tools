"""Run one eval with the OmniSpatial harness: ``python -m latch_eval_tools.run_omnispatial EVAL.json --model MODEL``.

This is the single command for a maintainer who wants an OmniSpatial row next to the existing harness rows. It stages
the eval's data like ``spatialbench run``, runs :func:`run_omnispatial_task` in the OmniSpatial image, and grades the
answer with the eval's own grader. Exit status is 0 when the eval passed, 1 when it did not, 2 on a usage error.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from latch_eval_tools.harness.omnispatial import run_omnispatial_task
from latch_eval_tools.harness.runner import EvalRunner


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m latch_eval_tools.run_omnispatial", description=__doc__.split("\n\n")[0])
    parser.add_argument("eval_path", type=Path, help="eval JSON file")
    parser.add_argument("--model", required=True, help="model name as the pi harness expects it, e.g. openrouter/deepseek/deepseek-v4-flash-0731")
    parser.add_argument("--image", default=None, help="OmniSpatial agent image (default: $OMNISPATIAL_AGENT_IMAGE)")
    parser.add_argument("--run-id", default=None, help="label that keeps repeated runs of one eval apart")
    parser.add_argument("--benchmark-name", default="Eval", help="display name and cache/workspace namespace, e.g. SpatialBench")
    args = parser.parse_args(argv)

    namespace = "." + args.benchmark_name.lower().replace(" ", "")
    runner = EvalRunner(
        args.eval_path,
        keep_workspace=True,
        run_id=args.run_id,
        cache_name=namespace,
        workspace_name=namespace + "_workspace",
        benchmark_name=args.benchmark_name,
    )
    result = runner.run(
        agent_function=lambda task, work_dir: run_omnispatial_task(
            task, work_dir, model_name=args.model, docker_image=args.image
        )
    )
    return 0 if result.get("passed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
