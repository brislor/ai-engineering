"""只读列出整个 Git 工作区的基线、暂存、未暂存、未跟踪和冲突路径。"""

import argparse
import json
import os
from pathlib import Path
import subprocess


def git(folder, *args):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(folder), *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if result.returncode:
        raise ValueError(os.fsdecode(result.stderr).strip() or "无法读取 Git 状态")
    return os.fsdecode(result.stdout)


def changes(folder):
    root = Path(git(folder, "rev-parse", "--show-toplevel").removesuffix("\n"))
    # --porcelain=v2 的 initial 标记支持尚未创建第一个提交的仓库。
    data = git(
        root, "status", "--porcelain=v2", "--branch", "--no-renames",
        "--untracked-files=all", "-z",
    )
    result = {
        "root": str(root), "head": None, "branch": None,
        "staged": [], "unstaged": [], "untracked": [], "conflicts": [],
    }
    for record in data.split("\0"):
        if record.startswith("# branch.oid "):
            oid = record.removeprefix("# branch.oid ")
            result["head"] = None if oid == "(initial)" else oid
        elif record.startswith("# branch.head "):
            result["branch"] = record.removeprefix("# branch.head ")
        elif record.startswith("? "):
            result["untracked"].append(record[2:])
        elif record.startswith("u "):
            result["conflicts"].append(record.split(" ", 10)[10])
        elif record.startswith("1 "):
            fields = record.split(" ", 8)
            index, worktree = fields[1]
            path = fields[8]
            if index != ".":
                result["staged"].append(path)
            if worktree != ".":
                result["unstaged"].append(path)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        status = changes(args.directory.expanduser())
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(status, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
