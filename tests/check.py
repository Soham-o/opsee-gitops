"""Renders every application with Helm and checks what comes out. Needs only Python and Helm."""

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).parents[1]
DIGEST = "sha256:" + "a" * 64


def render(values: pathlib.Path, *extra: str) -> tuple[int, str]:
    command = ["helm", "template", "x", str(ROOT / "charts/service"), "--values", str(values), *extra]
    run = subprocess.run(command, capture_output=True, text=True, check=False)
    return run.returncode, run.stdout + run.stderr


def main() -> int:
    problems = []

    def check(name: str, ok: bool) -> None:
        print("ok  " if ok else "FAIL", name)
        if not ok:
            problems.append(name)

    apps = sorted((ROOT / "apps").glob("*.yaml"))
    check("six applications", len(apps) == 6)
    argo = (ROOT / "argocd/applications.yaml").read_text(encoding="utf-8")
    ports = []
    for app in apps:
        text = app.read_text(encoding="utf-8")
        service, environment = app.stem.split("-", 1)
        ports += re.findall(r"^nodePort: (\d+)$", text, re.M)
        check(f"{app.stem}: named after its content", f"service: {service}\n" in text and f"environment: {environment}\n" in text)
        check(f"{app.stem}: image of its own service", f"repository: ghcr.io/soham-o/opsee-demo-{service}\n" in text)
        check(f"{app.stem}: exactly one digest line", len(re.findall(r"^\s*digest:", text, re.M)) == 1)
        check(f"{app.stem}: known to Argo CD", f"valueFiles: [/apps/{app.name}]" in argo)
        code, out = render(app, "--set", f"image.digest={DIGEST}")
        check(f"{app.stem}: renders", code == 0 and f'image: "ghcr.io/soham-o/opsee-demo-{service}@{DIGEST}"' in out)
        check(f"{app.stem}: one outside network may connect", re.findall(r"cidr: (\S+)", out) == ["10.123.77.0/24"])
        code, out = render(app, "--set", "image.digest=")
        check(f"{app.stem}: renders nothing without a digest", code == 0 and "kind:" not in out)
    check("ports are not shared", len(set(ports)) == 6)
    for name, change in {
        "a tag instead of a digest": "image.digest=latest",
        "a foreign image": "image.repository=docker.io/evil/image",
        "two replicas": "replicas=2",
        "an unknown setting": "privileged=true",
    }.items():
        check(f"refused: {name}", render(apps[0], "--set", change)[0] != 0)
    print(json.dumps({"problems": problems}))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
