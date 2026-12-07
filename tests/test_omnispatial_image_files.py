import py_compile
import re
from pathlib import Path

IMAGE_DIR = Path(__file__).resolve().parents[1] / "agent_env" / "omnispatial"


def test_cli_skill_frontmatter_matches_its_folder():
    text = (IMAGE_DIR / "skills" / "omnispatial-cli" / "SKILL.md").read_text()
    front = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
    assert re.search(r"^name: omnispatial-cli$", front, re.M)
    assert re.search(r"^description: .{40,}", front, re.M)


def test_dockerfile_copies_from_the_build_context_only_the_skill_and_the_dump_script():
    """No eval material can enter the image: the only local COPY sources are our own two paths, and they exist."""
    dockerfile = (IMAGE_DIR / "Dockerfile").read_text()
    local_sources = re.findall(r"^COPY (?!--from)(\S+) ", dockerfile, re.M)
    assert sorted(local_sources) == ["dump_tools.py", "skills/omnispatial-cli/"]
    for src in local_sources:
        assert (IMAGE_DIR / src).exists(), src


def test_dump_tools_compiles(tmp_path):
    py_compile.compile(str(IMAGE_DIR / "dump_tools.py"), doraise=True, cfile=str(tmp_path / "x.pyc"))
