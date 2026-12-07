from unittest import mock

import latch_eval_tools
from latch_eval_tools.harness import omnispatial
from latch_eval_tools.harness.omnispatial import (
    OMNISPATIAL_IMAGE_ENV,
    OMNISPATIAL_PROMPT_NOTE,
    omnispatial_image,
    run_omnispatial_task,
)


def test_exported_at_top_level():
    assert latch_eval_tools.run_omnispatial_task is run_omnispatial_task


def test_image_resolution(monkeypatch):
    monkeypatch.delenv(OMNISPATIAL_IMAGE_ENV, raising=False)
    assert omnispatial_image() == omnispatial.OMNISPATIAL_DEFAULT_IMAGE
    monkeypatch.setenv(OMNISPATIAL_IMAGE_ENV, "img:env")
    assert omnispatial_image() == "img:env"
    assert omnispatial_image("img:arg") == "img:arg"


def test_runs_pi_with_omnispatial_image_and_note(tmp_path):
    with mock.patch.object(omnispatial, "_run_cli_agent", return_value={"answer": {}}) as run:
        run_omnispatial_task("Count cells.", tmp_path, model_name="gemini/x", docker_image="img:1")
    kwargs = run.call_args.kwargs
    assert kwargs["agent_type"] == "pi" and kwargs["cli_command"] == ["pi"]
    assert kwargs["docker_image"] == "img:1"
    assert kwargs["prompt_suffix"].endswith(OMNISPATIAL_PROMPT_NOTE)
    assert "omnispatial-cli" in kwargs["prompt_suffix"]
    assert kwargs["model_name"] == "google/x"  # same model-name mapping as run_pi_task
    assert kwargs["task_prompt"] == "Count cells."


def test_arguments_match_run_pi_task():
    """The harness takes the same knobs as run_pi_task, so a caller can swap one for the other."""
    import inspect

    from latch_eval_tools.harness.pi import run_pi_task

    ours = inspect.signature(run_omnispatial_task).parameters
    theirs = inspect.signature(run_pi_task).parameters
    assert list(ours) == list(theirs)


def test_explicit_prompt_suffix_is_kept_verbatim(tmp_path):
    with mock.patch.object(omnispatial, "_run_cli_agent", return_value={}) as run:
        run_omnispatial_task("t", tmp_path, prompt_suffix="only this")
    assert run.call_args.kwargs["prompt_suffix"] == "only this"
