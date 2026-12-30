"""从 ble_app 根目录生成定向测试命令。只读 Git 和文件路径，不运行 Flutter。"""

import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys


# 分组按用户行为组织。同一个 controller 的不同操作可能由不同文件验证。
GROUPS = {
    "home": (
        "test/features/home/home_connection_controller_test.dart",
        "test/features/home/home_page_test.dart",
    ),
    "credentials": (
        "test/features/home/home_connection_controller_test.dart",
        "test/features/provision/provision_auth_repository_test.dart",
    ),
    "race": (
        "test/shared/device_control/device_connection_coordinator_test.dart",
        "test/shared/device_control/device_session_registry_test.dart",
    ),
    "session": (
        "test/shared/device_control/device_link_coordinator_test.dart",
        "test/shared/device_control/device_control_session_test.dart",
        "test/shared/device_control/device_state_store_test.dart",
    ),
    "lifecycle": (
        "test/app/device_control/detail_session_activity_test.dart",
        "test/shared/device_control/device_connection_keeper_test.dart",
        "test/shared/device_control/device_session_keeper_test.dart",
    ),
    "frames": (
        "test/shared/bluetooth/ble_protocol_frame_codec_test.dart",
        "test/shared/bluetooth/ble_protocol_frame_assembler_test.dart",
        "test/shared/bluetooth/ble_protocol_frame_writer_test.dart",
    ),
    "provision": (
        "test/features/provision/provision_ble_protocol_test.dart",
        "test/features/provision/provision_ble_repository_test.dart",
    ),
    "discovery": (
        "test/features/provision/provision_controller_test.dart",
        "test/features/provision/provision_auth_repository_test.dart",
    ),
    "provision-ui": (
        "test/features/provision/provision_controller_test.dart",
        "test/features/provision/provision_error_test.dart",
        "test/features/provision/provision_page_test.dart",
    ),
    "bs01-ble": (
        "test/features/device_detail/bs01/bs01_dp_codec_test.dart",
        "test/features/device_detail/bs01/bs01_protocol_adapter_test.dart",
    ),
    "bs01-iot": (
        "test/features/device_detail/bs01/bs01_iot_mqtt_decoder_test.dart",
        "test/shared/device_control/iot_device_control_channel_test.dart",
    ),
    "bs01-session": ("test/features/device_detail/bs01/bs01_detail_session_test.dart",),
    "bs01-state": (
        "test/features/device_detail/bs01_detail_dp_parser_test.dart",
        "test/features/device_detail/bs01/bs01_detail_controller_test.dart",
    ),
    "wifi": (
        "test/features/device_detail/bs01/bs01_wifi_settings_dp_test.dart",
        "test/features/device_detail/bs01/bs01_wifi_settings_page_test.dart",
        "test/features/device_detail/bs01/bs01_detail_session_test.dart",
    ),
    "brightness": (
        "test/features/device_detail/bs01/bs01_light_controller_test.dart",
        "test/features/device_detail/bs01/bs01_light_mode_card_test.dart",
    ),
    "playback": (
        "test/features/device_detail/bs01/bs01_product_card_controller_test.dart",
        "test/features/device_detail/bs01/bs01_playback_sheet_test.dart",
    ),
    "ota": (
        "test/features/device_detail/bs01/bs01_firmware_update_controller_test.dart",
        "test/features/device_detail/bs01/bs01_firmware_update_repository_test.dart",
    ),
    "ar01": (
        "test/features/device_detail/ar01_detail_controller_test.dart",
        "test/features/device_detail/ar01_detail_dp_parser_test.dart",
    ),
    "login": (
        "test/core/session/auth_handler_test.dart",
        "test/features/login/sign_in_session_test.dart",
    ),
    "l10n": ("test/l10n/arb_consistency_test.dart",),
}


def changed_tests():
    """覆盖暂存、未暂存及未跟踪的新测试。用 NUL 分隔，以保留文件名原文。"""
    paths = set()
    for args in (
        ["diff", "--name-only", "--no-renames", "-z", "--", "test/"],
        ["diff", "--cached", "--name-only", "--no-renames", "-z", "--", "test/"],
        ["ls-files", "--others", "--exclude-standard", "-z", "--", "test/"],
    ):
        output = subprocess.check_output(["git", "--no-optional-locks", *args])
        for name in os.fsdecode(output).split("\0"):
            if name.endswith("_test.dart") and Path(name).is_file():
                paths.add(name)
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="列出行为分组和对应测试")
    parser.add_argument("targets", nargs="*", help="分组名或 test/ 下的具体测试文件")
    args = parser.parse_args()
    if args.list:
        for group, files in GROUPS.items():
            print(group, *files, sep="\n  ")
        return
    if not args.targets:
        parser.error("请指定分组或具体测试文件。用 --list 查看分组。")
    config = Path(__file__).resolve().parents[1] / "profile.json"
    markers = json.loads(config.read_text(encoding="utf-8"))["required_files"]
    if not all(Path(name).is_file() for name in markers):
        parser.error("请在 ble_app 根目录执行。")

    test_root = Path("test").resolve()
    selected = []
    for target in args.targets:
        for name in GROUPS.get(target, (target,)):
            path = Path(name)
            if not path.as_posix().startswith("test/") or not name.endswith("_test.dart"):
                parser.error(f"请使用已知分组或 test/ 下的 *_test.dart 文件。收到 {name!r}")
            if ".." in path.parts or not path.is_file() or test_root not in path.resolve().parents:
                parser.error(f"测试文件不存在或超出 test/ 目录。请核对 {name!r}")
            if path.as_posix() not in selected:
                selected.append(path.as_posix())

    try:
        missing = changed_tests().difference(selected)
    except (OSError, subprocess.CalledProcessError) as error:
        parser.error(f"无法核对 Git 差异。{error}")
    if missing:
        print("工作区另有以下变更测试。请对照开工基线，将本任务涉及的路径补入命令。", file=sys.stderr)
        for name in sorted(missing):
            print("  " + shlex.quote(name), file=sys.stderr)

    command = ["env"]
    for proxy in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        command.extend(["-u", proxy])
    print(shlex.join([*command, "flutter", "test", *selected]))


if __name__ == "__main__":
    main()
