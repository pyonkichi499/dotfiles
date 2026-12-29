#!/usr/bin/env python3
"""AI ツールの署名を含む git commit / gh pr の実行を止める PreToolUse フック。

標準入力でツール呼び出しの JSON を受け取り、終了コード 2 で実行を拒否する。
macOS 標準の Python 3.9 で動くようにしている。
"""
import json
import os
import re
import shlex
import sys

TARGET = re.compile(
    r"\bgit\b[^\n;|&]*\s(?:commit|merge)\b|\bgh\s+pr\s+(?:create|edit|merge)\b"
)

# 規約の説明文を誤検知しないよう、行や引数の先頭にある署名だけを対象にする
LINE_START = r"""(?:^|["'=]|\\n)[ \t]*"""
AI_AUTHOR = (
    r"(?:[^\n]*@(?:anthropic|openai)\.com"
    r"|claude(?:[ \t]+(?:code|opus|sonnet|haiku|fable)\b|[ \t]*(?:<|[\"']|$))"
    r"|(?:openai[ \t]+)?codex\b|(?:github[ \t]+)?copilot\b|cursor\b)"
)
SIGNATURE = re.compile(
    LINE_START
    + r"(?:co-authored-by[ \t]*[:=][ \t]*" + AI_AUTHOR
    + r"|(?:🤖[ \t]*)?generated (?:with|by) \[?(?:claude|codex|copilot|cursor)\b"
    + r"|claude-session[ \t]*[:=])",
    re.IGNORECASE | re.MULTILINE,
)


def message_files(command, cwd):
    """-F / --file / --body-file で渡されたファイルのパスを返す。"""
    try:
        args = shlex.split(command)
    except ValueError:
        return
    for i, arg in enumerate(args):
        if arg in ("-F", "--file", "--body-file") and i + 1 < len(args):
            path = args[i + 1]
        elif arg.startswith(("--file=", "--body-file=")):
            path = arg.split("=", 1)[1]
        else:
            continue
        path = os.path.join(cwd, os.path.expanduser(path))
        if os.path.isfile(path):
            yield path


def find_signature(command, cwd):
    if not TARGET.search(command):
        return None
    texts = [command]
    for path in message_files(command, cwd):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                texts.append(f.read())
        except OSError as e:
            print(f"block_ai_signature: {path} を読めません: {e}", file=sys.stderr)
    for text in texts:
        match = SIGNATURE.search(text)
        if match:
            return match.group().strip(" \t\n\"'=")
    return None


def main():
    try:
        data = json.load(sys.stdin)
        command = data["tool_input"]["command"]
    except (ValueError, KeyError, TypeError) as e:
        print(f"block_ai_signature: 入力を解釈できません: {e!r}", file=sys.stderr)
        return 1

    signature = find_signature(command, data.get("cwd") or os.getcwd())
    if signature is None:
        return 0
    print(
        f"AI ツールの署名が含まれています: {signature}\n"
        "コミットメッセージと PR の本文から署名の行を削除して、再実行してください。",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
