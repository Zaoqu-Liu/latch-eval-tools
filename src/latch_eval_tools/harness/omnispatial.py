"""OmniSpatial harness: the pi agent inside an image that has OmniSpatial installed.

It is the same pi run as :func:`run_pi_task` (same flags, same extensions, same retry and answer handling), with two
differences:

* the container image is one that has the ``omnispatial`` binary, its environments and its skills installed
  (``agent_env/omnispatial/Dockerfile`` builds it on top of the stock agent image);
* a short note after the data instructions tells the agent that OmniSpatial is available and where to start.

pi has no MCP support (the stock image pins pi 0.79.10, whose README says "No MCP"), so the agent reaches OmniSpatial the way
pi intends: skills plus a command line. The skills are in ``/root/.agents/skills``; the ``omnispatial-cli`` skill says how to
run each OmniSpatial tool as ``omnispatial call <tool> <file> --params JSON --session DIR``.

The image is chosen with ``docker_image=`` or the ``OMNISPATIAL_AGENT_IMAGE`` environment variable.
"""

import os
from pathlib import Path

from latch_eval_tools.harness._cli_runner import (
    DEFAULT_PROVIDER_RETRY_WAIT_SECONDS,
    EVAL_TIMEOUT,
    _run_cli_agent,
)
from latch_eval_tools.harness.pi import _map_model_name
from latch_eval_tools.harness.utils import load_data_instructions

OMNISPATIAL_IMAGE_ENV = "OMNISPATIAL_AGENT_IMAGE"
OMNISPATIAL_DEFAULT_IMAGE = "omnispatial-benchmark-agent:latest"

OMNISPATIAL_PROMPT_NOTE = (
    "\n\nOmniSpatial is installed here for spatial omics analysis. Its skills are in the skill list: start with the"
    " `omnispatial-cli` skill, which says how to run its tools from the shell, then the `omnispatial` skill. Use them"
    " where they fit. The answer protocol above is unchanged: the result must still be written to the answer file."
)


def omnispatial_image(docker_image: str | None = None) -> str:
    return docker_image or os.environ.get(OMNISPATIAL_IMAGE_ENV) or OMNISPATIAL_DEFAULT_IMAGE


def run_omnispatial_task(
    task_prompt: str,
    work_dir: Path,
    model_name: str | None = None,
    eval_timeout: int = EVAL_TIMEOUT,
    docker_image: str | None = None,
    memory_limit_bytes: int | None = None,
    system_prompt: str | None = None,
    prompt_suffix: str | None = None,
    completion: bool = False,
    benchmark: bool = False,
    operation_timeout: int = 0,
    completion_file_path: str | None = None,
    provider_retry_wait_seconds: float = DEFAULT_PROVIDER_RETRY_WAIT_SECONDS,
) -> dict:
    if prompt_suffix is None:
        prompt_suffix = load_data_instructions() + OMNISPATIAL_PROMPT_NOTE
    return _run_cli_agent(
        agent_type="pi",
        cli_command=["pi"],
        task_prompt=task_prompt,
        work_dir=work_dir,
        model_name=_map_model_name(model_name),
        eval_timeout=eval_timeout,
        docker_image=omnispatial_image(docker_image),
        memory_limit_bytes=memory_limit_bytes,
        system_prompt=system_prompt,
        prompt_suffix=prompt_suffix,
        completion=completion,
        benchmark=benchmark,
        operation_timeout=operation_timeout,
        completion_file_path=completion_file_path,
        provider_retry_wait_seconds=provider_retry_wait_seconds,
    )
