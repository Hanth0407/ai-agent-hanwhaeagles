# .claude/hooks/protect_env.py — Claude가 .env를 건드리지 못하게 막는 PreToolUse 훅
# 종료 코드 2 = 도구 실행 차단 (stderr 내용이 Claude에게 이유로 전달된다)
import json
import re
import sys

# .env, .env.local 등은 막고 .env.example은 허용한다. .venv, os.environ은 해당하지 않는다.
ENV_FILE = re.compile(r"(?<![\w$])\.env(?!\w|\.example)", re.IGNORECASE)
# 도구 입력 중 '대상'을 가리키는 항목. 파일 내용(content 등)은 검사하지 않는다.
TARGET_KEYS = ("file_path", "notebook_path", "path", "glob", "command")


def main() -> None:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    tool_input = data.get("tool_input") or {}
    targets = [str(tool_input[k]) for k in TARGET_KEYS if tool_input.get(k)]
    if data.get("tool_name") == "Glob":
        targets.append(str(tool_input.get("pattern", "")))

    for target in targets:
        if ENV_FILE.search(target.replace('"', "").replace("'", "").replace("`", "")):
            sys.stderr.reconfigure(encoding="utf-8")
            print(".env는 보호된 파일이다. 읽기·수정·삭제할 수 없다. 우회하지 말고 사용자에게 알린다.", file=sys.stderr)
            sys.exit(2)


if __name__ == "__main__":
    main()
