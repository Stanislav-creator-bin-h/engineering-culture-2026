"""Measure rollback with anonymous GHCR pulls; never publishes a tag or image."""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import uuid
import zipfile
from datetime import UTC, datetime
from pathlib import Path

IMAGE = "ghcr.io/stanislav-creator-bin-h/engineering-culture-2026"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published", action="store_true", help="Check both actual GHCR releases")
    parser.add_argument("--local", action="store_true", help="Rehearse with a local 0.1.1 build")
    args = parser.parse_args()
    if args.published == args.local:
        parser.error("Choose exactly one: --published or --local")
    repo = Path.cwd()
    containers = []
    report = {
        "started": datetime.now(UTC).isoformat(),
        "kind": "published GHCR releases" if args.published else "local rehearsal",
    }

    def docker(*parts, check=True, timeout=180):
        done = subprocess.run(
            ["docker", *parts],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        if check and done.returncode:
            raise RuntimeError(done.stderr[-3000:])
        return done

    def start(image, configured=False):
        name = "lr06-check-" + uuid.uuid4().hex[:12]
        command = ["run", "-d", "--name", name, "-p", "127.0.0.1::8000"]
        if configured:
            command += ["-e", "APP_ENV=production"]
        docker(*command, image)
        containers.append(name)
        return name

    def healthy(name):
        port = docker("port", name, "8000/tcp").stdout.strip().rsplit(":", 1)[1]
        for _ in range(100):
            try:
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/health", timeout=2
                ) as response:
                    return json.load(response)
            except (OSError, urllib.error.URLError):
                time.sleep(0.1)
        raise RuntimeError("Service did not become healthy")

    with tempfile.TemporaryDirectory(prefix="lr06-check-") as temporary:
        temp = Path(temporary)
        config = temp / "docker-config"
        config.mkdir()
        (config / "config.json").write_text('{"auths":{}}', encoding="utf-8")
        baseline = IMAGE + ":v0.1.0"
        candidate = IMAGE + ":v0.1.1" if args.published else "lr06-candidate:v0.1.1-local"
        docker("--config", str(config), "pull", baseline)
        if args.published:
            docker("--config", str(config), "pull", candidate)
        else:
            context = temp / "source"
            context.mkdir()
            bundle = subprocess.check_output(
                ["git", "archive", "--format=zip", "17d03c5368f1e99111533dfe6c09065dd184215b"],
                cwd=repo,
            )
            with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
                archive.extractall(context)
            docker("build", "-t", candidate, str(context))
        try:
            report["uid"] = docker("run", "--rm", baseline, "id").stdout.strip()
            assert "uid=1000" in report["uid"]
            old = start(baseline)
            report["health_before"] = healthy(old)
            docker("stop", old)
            started = time.monotonic()
            broken = start(candidate)
            exited = docker("wait", broken, timeout=30)
            report["exit_code"] = int(exited.stdout)
            logs = docker("logs", broken)
            report["broken_log"] = logs.stdout + logs.stderr
            assert report["exit_code"] != 0 and "APP_ENV" in report["broken_log"]
            fixed = start(baseline)
            report["health_after"] = healthy(fixed)
            report["seconds"] = round(time.monotonic() - started, 3)
            assert report["health_after"] == {"status": "ok", "version": "0.1.0"}
            configured = start(candidate, configured=True)
            report["health_configured"] = healthy(configured)
            assert report["health_configured"]["version"] == "0.1.1"
        finally:
            for name in containers:
                docker("rm", "-f", name, check=False)
    evidence = repo / "lr12-evidence"
    evidence.mkdir(exist_ok=True)
    (evidence / "rollback.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if args.published:
        doc = f"""# Відкат релізу

## Що сталось

Версія v0.1.1 без APP_ENV завершує запуск; зміна прийшла через PR #23.
Перевірка {report["started"]}; обидва образи анонімно завантажено з GHCR.

## Як зрозуміли

Код завершення: {report["exit_code"]}. Лог:

```text
{report["broken_log"].strip()}
```

## Що зробили

```powershell
docker run --rm -p 127.0.0.1:8000:8000 {IMAGE}:v0.1.1
docker run --rm -p 127.0.0.1:8000:8000 {IMAGE}:v0.1.0
```

Після зупинки старого процесу /health повернув {json.dumps(report["health_after"])}.
Від виявлення падіння до /health відновленого контейнера: {report["seconds"]} с,
тобто {report["seconds"] / 60:.3f} хв. Це локальне вимірювання, мережевий pull
виконано перед початком таймера. Процес: {report["uid"]}.

## Що далі

Для v0.1.1 додати -e APP_ENV=production; перевірено /health:
{json.dumps(report["health_configured"])}. Старі теги не перепризначати.

## Що зробили б інакше

Перевіряти запуск без конфігурації до тегування; несумісні зміни оточення
позначати в release notes. Коміт документа створити після публікації v0.1.1.
"""
        (repo / "docs/rollback.md").write_text(doc, encoding="utf-8")
    print(
        json.dumps(
            {key: value for key, value in report.items() if key != "broken_log"}, ensure_ascii=False
        )
    )


if __name__ == "__main__":
    main()
