import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "generate_golden_fixtures.py"
GOLDEN_DIR = ROOT / "tests" / "data" / "golden"


def test_python_generator_matches_all_r_fixtures():
    result = subprocess.run(
        [sys.executable, "-I", "-S", str(SCRIPT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "All 12 fixtures match" in result.stdout


def test_python_generator_can_rebuild_from_the_csv_alone(tmp_path):
    script = tmp_path / SCRIPT.relative_to(ROOT)
    script.parent.mkdir()
    shutil.copyfile(SCRIPT, script)
    source = tmp_path / GOLDEN_DIR.relative_to(ROOT)
    source.mkdir(parents=True)
    shutil.copyfile(GOLDEN_DIR / "wosdata.csv", source / "wosdata.csv")
    output = tmp_path / "generated"

    subprocess.run(
        [sys.executable, "-I", "-S", str(script), "--output-dir", str(output)],
        check=True,
    )

    assert sorted(path.name for path in output.iterdir()) == sorted(
        path.name for path in GOLDEN_DIR.iterdir()
    )
    for fixture in output.glob("*.json"):
        assert json.loads(fixture.read_text()) == json.loads(
            (GOLDEN_DIR / fixture.name).read_text()
        )
    assert (output / "wosdata.csv").read_bytes() == (
        source / "wosdata.csv"
    ).read_bytes()
