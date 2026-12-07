import json
from unittest import mock

import pytest

from latch_eval_tools import run_omnispatial as cli


def _eval(tmp_path):
    p = tmp_path / "e.json"
    p.write_text(json.dumps({"id": "e1", "task": "t", "grader": {"type": "numeric_tolerance", "config": {}}}))
    return p


@pytest.mark.parametrize(("passed", "code"), [(True, 0), (False, 1), (None, 1)])
def test_exit_status_follows_the_grader(tmp_path, passed, code):
    with mock.patch.object(cli, "EvalRunner") as runner:
        runner.return_value.run.return_value = {"passed": passed}
        assert cli.main([str(_eval(tmp_path)), "--model", "m"]) == code
    kwargs = runner.call_args.kwargs
    assert kwargs["cache_name"] == ".eval" and kwargs["benchmark_name"] == "Eval"


def test_agent_function_uses_the_omnispatial_harness(tmp_path):
    with mock.patch.object(cli, "EvalRunner") as runner, mock.patch.object(cli, "run_omnispatial_task", return_value={"answer": {}}) as run:
        runner.return_value.run.return_value = {"passed": True}
        cli.main([str(_eval(tmp_path)), "--model", "m1", "--image", "img:2", "--benchmark-name", "SpatialBench"])
        agent_function = runner.return_value.run.call_args.kwargs["agent_function"]
        agent_function("the task", tmp_path)
    run.assert_called_once_with("the task", tmp_path, model_name="m1", docker_image="img:2")
    assert runner.call_args.kwargs["cache_name"] == ".spatialbench"


def test_model_is_required(tmp_path):
    with pytest.raises(SystemExit) as e:
        cli.main([str(_eval(tmp_path))])
    assert e.value.code == 2
