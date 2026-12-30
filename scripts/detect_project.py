"""识别目标目录所属技术栈与项目资料，不加载或执行目标项目代码。"""

import argparse
import json
from pathlib import Path
import re


LIBRARY = Path(__file__).resolve().parents[1]
MARKERS = {
    "golang": ("go.mod", "go.work"),
    "python": ("pyproject.toml", "requirements.txt", "setup.py", "Pipfile", "uv.lock"),
    "web": ("package.json", "deno.json", "deno.jsonc"),
    "java": ("pom.xml",),
    "ios": ("Package.swift", "Podfile", "*.xcodeproj", "*.xcworkspace"),
    "embedded": ("platformio.ini", "west.yml", "sdkconfig.defaults", "*.ino"),
}


def stacks_at(folder):
    stacks = {}
    for stack, patterns in MARKERS.items():
        for pattern in patterns:
            marker = next(folder.glob(pattern), None)
            if marker:
                stacks[stack] = marker.name
                break

    pubspec = folder / "pubspec.yaml"
    if pubspec.is_file():
        content = pubspec.read_text(encoding="utf-8")
        is_flutter = re.search(r"(?m)^\s*sdk:\s*['\"]?flutter\b|^flutter:", content)
        stacks["flutter" if is_flutter else "dart"] = pubspec.name

    for name in ("build.gradle.kts", "build.gradle", "settings.gradle.kts", "settings.gradle"):
        build = folder / name
        if build.is_file():
            manifests = ("app/src/main/AndroidManifest.xml", "src/main/AndroidManifest.xml")
            android = any((folder / path).is_file() for path in manifests)
            if not android:
                android = "com.android." in build.read_text(encoding="utf-8")
            stacks["android" if android else "java"] = name
            break
    return stacks


def matching_profiles(root):
    matches = []
    for config in sorted((LIBRARY / "projects").glob("*/profile.json")):
        profile = config.with_name("PROJECT.md")
        data = json.loads(config.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{config} 的最外层应为 JSON 对象")
        markers = data.get("required_files")
        if not isinstance(markers, list) or not markers or not profile.is_file():
            raise ValueError(f"{config} 缺少 required_files 或同级 PROJECT.md")
        for name in markers:
            if not isinstance(name, str) or not name.strip():
                raise ValueError(f"{config} 中的文件名应为非空字符串")
            if Path(name).is_absolute() or ".." in Path(name).parts:
                raise ValueError(f"{config} 中的标记必须为项目内的相对文件路径")
        if all((root / name).is_file() for name in markers):
            matches.append(str(profile))
    return matches


def detect(target):
    target = target.expanduser().resolve(strict=True)
    folder = target if target.is_dir() else target.parent
    ancestors = [folder, *folder.parents]
    root = next((p for p in ancestors if (p / ".git").exists()), None)
    evidence = {}
    rules = []
    for parent in ancestors:
        if (parent / "AGENTS.md").is_file():
            rules.append(str(parent / "AGENTS.md"))
        for stack, marker in stacks_at(parent).items():
            evidence.setdefault(stack, str(parent / marker))
        if parent == root:
            break
        if root is None and (evidence or rules):
            root = parent
            break
    root = root or folder
    guides = [str(LIBRARY / "standards" / "common.md")]
    for stack in evidence:
        guide = "flutter" if stack == "dart" else stack
        path = str(LIBRARY / "standards" / f"{guide}.md")
        if path not in guides:
            guides.append(path)
    matches = matching_profiles(root)
    return {
        "root": str(root),
        "directory": str(folder),
        "stacks": evidence,
        "rules": list(reversed(rules)),
        "guides": guides,
        "profile": matches[0] if len(matches) == 1 else None,
        "ambiguous_profiles": matches if len(matches) > 1 else [],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", type=Path, default=Path.cwd(), help="目录或源码文件")
    args = parser.parse_args()
    try:
        info = detect(args.target)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
