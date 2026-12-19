import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.heavy_hook import check


class HookTests(unittest.TestCase):
    def test_unguarded_launches_and_shell_chains_are_denied(self):
        for command in (
            "cd web && npx playwright test --workers=1",
            "env CI=1 ./gradlew :app:assembleRelease",
            "npm run build", "uv run pytest", "cargo test -p ui",
            "taskset -c 3,5 /opt/sdk/emulator/emulator -avd Quest",
            "FOO=b timeout 5m node ./tests/verify-countertop.cjs",
            "node test-results/run/live.cjs", "./tests/clients/run.sh demo",
            "bash -lc 'cd project; python3 /runner/check.py'",
            "python -c 'from playwright.sync_api import sync_playwright'",
            "node <<'JS'\nconst pw = require('playwright');\nJS",
            "nice -n 10 ffmpeg -i clip.mp4 out.mp4",
            "cmake --build out", "make -j24", "docker compose build",
            "python3 train.py --epochs 10", "blender -b file.blend -a",
            "npm run test:e2e", "yarn playwright test", "pnpm exec playwright test",
            "playbook-heavy run build -- make && cargo build",
            "echo playbook-heavy; ./gradlew test",
            "playbook-heavy status\nnohup ./gradlew test &",
            "cd web\nnpx playwright test", "x=$(cargo build)",
            "true # comment\n./gradlew test", "cd web && bash <<'SH'\nmake\nSH",
            "cat <<'END'\nno work\nEND\nffmpeg -i a b",
            "uv run python -m pytest", "pnpm exec playwright test --grep xyz",
            "python3 - <<'PY'\nfrom playwright.sync_api import sync_playwright\nPY",
            'echo ok | xargs -n 1 ffmpeg -i', "bash tests/clients/run.sh",
        ):
            with self.subTest(command=command):
                decision = check({"tool_name": "Bash", "tool_input": {"command": command}})
                self.assertEqual(decision["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_preserves_light_work_and_does_not_grant_tool_permissions(self):
        for command in (
            "git diff --check", "cat gradle.properties", "ps -C ffmpeg",
            "rg 'playwright test' docs", "echo 'cargo build'", "cargo --version",
            "ffmpeg -version", "node --check verify-countertop.cjs",
            "command -v blender", "adb devices", "npm run lint:types",
            "uv run --locked python -m unittest discover -s tests -v",
            "python -m pytest tests/test_parser.py::test_parse",
            'cd web && "$HOME/.local/bin/playbook-heavy" run browser -- npx playwright test',
            "~/.local/bin/playbook-heavy run --timeout 180 build -- ./gradlew test",
            "playbook-heavy run render -- bash -lc 'ffmpeg -i a out.mp4'",
            "test -x ./gradlew && playbook-heavy run build -- ./gradlew test",
            "git commit -m 'fix: limit gradle test overhead'",
            "ssh other 'cargo build'",
            "cat <<'END'\nmake install\nEND", "cargo build --help",
            "python3 - <<'PY'\nprint(\"user's text\")\nPY",
            "cat <<'END'\nthis isn't shell\nEND",
        ):
            with self.subTest(command=command):
                self.assertEqual(check({"tool_name": "Bash", "tool_input": {"command": command}}), {})
        self.assertEqual(check({"tool_name": "apply_patch", "tool_input": {"command": "make"}}), {})

    def test_stdin_contract_does_not_repeat_arguments(self):
        hook = Path(__file__).resolve().parents[1] / "scripts/heavy_hook.py"
        raw = json.dumps({"tool_name": "Bash", "tool_input": {"command": "make PRIVATE_ARGUMENT"}})
        result = subprocess.run([sys.executable, "-I", str(hook)], input=raw, text=True,
                                capture_output=True, check=True)
        self.assertNotIn("PRIVATE_ARGUMENT", result.stdout + result.stderr)
        message = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(message["hookEventName"], "PreToolUse")
        self.assertIn("playbook-heavy", message["permissionDecisionReason"])
