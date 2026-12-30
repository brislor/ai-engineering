"""执行 -- 后明确给出的一条验证命令，保留工具输出并检查工作区是否发生变化。"""

import argparse
from pathlib import Path
import subprocess
import sys

from check_changes import changes


def snapshot(directory):
    status = changes(directory)
    root = Path(status["root"])
    # 路径列表相同也可能有二次编辑。只看文件元数据，避免读入未跟踪的私有内容。
    metadata = {}
    for group in ("staged", "unstaged", "untracked", "conflicts"):
        for path in status[group]:
            try:
                stat = (root / path).lstat()
                metadata[path] = (stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_mode)
            except FileNotFoundError:
                metadata[path] = None
    return status, metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__, usage="%(prog)s [--cwd 目录] -- 检查命令 [参数 ...]")
    parser.add_argument("--cwd", type=Path, default=Path.cwd(), help="Git 项目内的命令运行目录")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if len(args.command) < 2 or args.command[0] != "--":
        parser.error("请用 -- 分隔工具选项和要执行的检查命令")

    directory = args.cwd.expanduser().resolve()
    try:
        before = snapshot(directory)
        result = subprocess.run(args.command[1:], cwd=directory)
        after = snapshot(directory)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    code = result.returncode
    if code < 0:
        code = 128 - code
    print(f"检查命令退出码 {code}", file=sys.stderr)
    if before != after:
        print("检查期间 Git 基线、变更路径或文件元数据有变化。请核对后复验。", file=sys.stderr)
        return code or 3
    return code


if __name__ == "__main__":
    sys.exit(main())
