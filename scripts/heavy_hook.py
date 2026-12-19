#!/usr/bin/python3 -I
"""Codex PreToolUse reminder for common local launchers. Never execute or log input."""
import json
import re
import shlex
import sys


PREFIX = {"env", "nice", "ionice", "time", "timeout", "nohup", "taskset", "stdbuf",
          "xargs", "exec", "uv", "npx", "pnpx", "bunx", "xvfb-run", "setsid"}
SHELL = {"sh", "bash", "zsh", "dash"}
RUNNERS = {"npm", "pnpm", "yarn", "bun"}
VERSION = {"--help", "-h", "--version", "-version", "-V", "--list", "-list-avds"}
BROWSER_CODE = re.compile(r"""(?:from\s+['"]?playwright|import\s+playwright|require\(['"](?:playwright|puppeteer)|\.(?:launch|launchPersistentContext)\s*\()""")
SCRIPT = re.compile(r"(?:^|/)(?:verify-[^/]+\.[cm]?js|live\.cjs|tests/clients/run\.sh|runner/check\.py|(?:train|finetune|render)\.py)$")


def heavy(words, depth):
    while words and re.match(r"^[a-zA-Z_]\w*=", words[0]):
        words = words[1:]
    if not words:
        return False
    name = words[0].rsplit("/", 1)[-1]
    args = words[1:]
    if name == "playbook-heavy" or (args and args[0] in VERSION):
        return False
    if name in PREFIX or name in {"if", "then", "do", "else", "!"}:
        # Only unwrap launchers, never arbitrary operands of cat, rg, ps, git, etc.
        for i, item in enumerate(args):
            if not item.startswith("-") and item.rsplit("/", 1)[-1] == "playbook-heavy":
                return False
            if heavy_candidate(item, args[i+1:], depth):
                return True
        return False
    return heavy_candidate(words[0], args, depth)


def heavy_candidate(program, args, depth):
    name = program.rsplit("/", 1)[-1]
    if not name or name.startswith("-") or (args and args[0] in VERSION):
        return False
    if name == "cargo" and "--help" in args:
        return False
    if name in SHELL:
        for i, arg in enumerate(args[:-1]):
            if re.fullmatch(r"-[a-zA-Z]*c[a-zA-Z]*", arg):
                return depth >= 4 or needs_guard(args[i+1], depth+1)
    if name in RUNNERS:
        return any(re.fullmatch(r"(?:build|test|e2e|playwright|vitest|cypress)(?::.*)?", s)
                   for s in args)
    if name in ("cargo", "docker", "go"):
        return any(s in {"build", "buildx", "test", "bench", "clippy", "check", "nextest"}
                   for s in args)
    if name == "cmake":
        return "--build" in args
    if name in ("pytest", "py.test"):
        return not any("::" in v for v in args)
    if name in SHELL or name in ("node", "nodejs") or re.fullmatch(r"python(?:\d+(?:\.\d+)?)?", name):
        if args[:1] == ["--check"]:
            return False
        if args[:2] == ["-m", "pytest"]:
            return heavy_candidate("pytest", args[2:], depth)
        if args[:2] == ["-m", "playwright"]:
            return True
        return any(SCRIPT.search(arg) or BROWSER_CODE.search(arg) for arg in args)
    return bool(SCRIPT.search(program)) or name in {
        "gradle", "gradlew", "kotlinc", "mvn", "mvnw", "make", "ninja", "rustc",
        "emulator", "qemu-system-x86_64", "blender", "ffmpeg", "torchrun",
        "playwright", "cypress", "vitest", "chromium", "google-chrome", "firefox",
    }


def shell_text(command):
    # Treat common literal heredocs as data. Feed interpreter bodies back as
    # one quoted argument, so examples written with cat are not commands.
    lines = command.splitlines()
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        match = re.search(r"""(?<!<)<<-?\s*(['"]?)(\w+)\1(?=\s|$)""", line)
        if match:
            end = next((j for j in range(i, len(lines))
                        if lines[j].lstrip("\t") == match[2]), None)
            if end is not None:
                body = "\n".join(lines[i:end])
                i = end + 1
                line = line[:match.start()] + " -c " + shlex.quote(body) + line[match.end():]
        result.append(line)
    # shlex consumes the first newline after a shell comment.
    return "\n\n".join(result)


def needs_guard(command, depth=0):
    separators = ";&|()\n"
    lexer = shlex.shlex(shell_text(command.replace("\\\n", "")), posix=True,
                        punctuation_chars=separators)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    words = []
    for token in lexer:
        if token and all(ch in separators for ch in token):
            if heavy(words, depth):
                return True
            words = []
        else:
            words.append(token)
    return heavy(words, depth)


def deny(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
            "permissionDecision": "deny", "permissionDecisionReason": reason}}


def check(event):
    if event.get("tool_name") != "Bash":
        return {}
    command = event["tool_input"]["command"]
    if needs_guard(command):
        return deny("4090 重型工作須先讀工程指南，使用 ~/.local/bin/playbook-heavy run "
                    "類別 -- 原指令。一次一項，保留原批准範圍，忙碌或過熱不可繞過。")
    return {}


if __name__ == "__main__":
    try:
        response = check(json.load(sys.stdin))
    except (ValueError, TypeError, KeyError, AttributeError):
        response = deny("無法解析本次指令，請拆成可核對的獨立命令。")
    print(json.dumps(response))
