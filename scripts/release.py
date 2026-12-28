"""Stage one exact source revision. The release workflow uploads to a draft."""

import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from panorama.records import require
from panorama.storage import digest


def run(*args, cwd=None):
    return subprocess.run(
        args, cwd=cwd, check=True, timeout=300, text=True, stdout=subprocess.PIPE
    ).stdout.strip()


def stage(output, revision):
    root = Path.cwd()
    require(
        revision == run("git", "rev-parse", "HEAD") and not run("git", "status", "--porcelain"),
        "clean checkout required",
    )
    require(not output.exists(), "staging destination exists")
    output.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = work / "venv"
        run("uv", "build", "--no-cache", "--wheel", "--out-dir", output)
        (wheel,) = output.glob("*.whl")
        run("uv", "venv", "--no-project", "--python", sys.executable, env)
        exe = env / "bin" / "python"
        run(
            "uv",
            "pip",
            "install",
            "--python",
            exe,
            "--require-hashes",
            "-r",
            root / "requirements.lock",
        )
        run("uv", "pip", "install", "--python", exe, "--no-deps", wheel)
        run("uv", "pip", "install", "--python", exe, "playwright==1.58.0")

        def invoke(*args):
            return run(exe, "-I", "-m", "panorama", *args, cwd=work)

        result = json.loads(invoke("audit"))
        require(result["captures"] == 231 and result["views"] == 251, "wheel corpus mismatch")
        evidence = work / "evidence"
        print(invoke("acceptance", evidence, "--revision", revision), flush=True)
        verified = invoke("verify", evidence, "--revision", revision, "--controls")
        print(verified, flush=True)
        (work / "verification.json").write_text(verified + "\n")
        browser = work / "browser"
        run(exe, "-I", root / "scripts/browser.py", browser, cwd=work)
        print(invoke("replay", browser / "replay.json"), flush=True)
        with zipfile.ZipFile(output / "acceptance.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for folder in (evidence, browser):
                for path in sorted(folder.iterdir()):
                    archive.write(path, path.relative_to(work))
            archive.write(work / "verification.json", "verification.json")
            archive.write(root / "panorama/data/ATTRIBUTION.md", "ATTRIBUTION.md")
            archive.write(root / "panorama/data/CC-BY-SA-4.0.txt", "CC-BY-SA-4.0.txt")
        for path in sorted(browser.glob("*.png")):
            (output / path.name).write_bytes(path.read_bytes())
        (output / "release-notes.md").write_text(
            (root / "docs/preview.md").read_text().replace("{{revision}}", revision)
        )
    assets = [p for p in sorted(output.iterdir()) if not p.name.startswith(".")]
    require(
        {p.name for p in assets}
        == {
            wheel.name,
            "acceptance.zip",
            "challenge.png",
            "mobile.png",
            "pair.png",
            "result.png",
            "release-notes.md",
        },
        "unexpected asset inventory",
    )
    sums = "".join(f"{digest(p)}  {p.name}\n" for p in assets)
    (output / "SHA256SUMS").write_text(sums)
    print(sums)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--revision", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    stage(args.output.resolve(), args.revision)
