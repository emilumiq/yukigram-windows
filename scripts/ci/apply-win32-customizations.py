"""Apply Yukigram Windows branding and build tweaks that live in version-mutable upstream files."""

import pathlib
import re
import sys


def replace_anchor(text, pattern, replacement, label, count=1):
    result, found = re.subn(pattern, replacement, text, count=count)
    if found == 0:
        raise SystemExit(f"Missing anchor for {label}")
    return result


def customize_rc(path, values, icon):
    text = path.read_text(encoding="utf-8")
    if icon:
        text = replace_anchor(
            text,
            r'(IDI_ICON1\s+ICON\s+)"[^"]+"',
            lambda m: m.group(1) + r'"..\\art\\yukigram.ico"',
            f"icon in {path.name}",
        )
    for key, value in values.items():
        text = replace_anchor(
            text,
            r'(VALUE "' + re.escape(key) + r'",\s*)"[^"]*"',
            lambda m, value=value: m.group(1) + '"' + value + '"',
            f"{key} in {path.name}",
        )
    path.write_text(text, encoding="utf-8", newline="")


def customize_prepare(path):
    text = path.read_text(encoding="utf-8")
    text = replace_anchor(
        text,
        r'(?m)^([ \t]*SET "ToolsetProp=)"',
        lambda m: m.group(1) + '/property:PlatformToolset=v145"',
        "ToolsetProp in prepare.py",
    )
    win = r"cargo add --path ..\\wallet-engine"
    mac = "cargo add --path ../wallet-engine"
    win_copy = r"copy ..\wallet-engine\Cargo.lock Cargo.lock"
    mac_copy = "cp ../wallet-engine/Cargo.lock Cargo.lock"
    if win in text and win_copy not in text:
        text = replace_anchor(
            text,
            r'(?m)^([ \t]*)(' + re.escape(win) + r')',
            lambda m: (
                m.group(1) + "# wallet-engine pins a yanked serde; its committed Cargo.lock keeps it resolvable.\n"
                + m.group(1) + win_copy + "\n"
                + m.group(2)
            ),
            "Windows wallet-engine Cargo.lock in prepare.py",
        )
    if "bash --login ../patches/build_libvpx_win.sh" in text and "gen_msvs_vcxproj.sh" not in text:
        text = replace_anchor(
            text,
            r"(?m)^([ \t]*)bash --login \.\./patches/build_libvpx_win\.sh\n",
            lambda m: (
                m.group(1) + "sed -i 's/MultiProcessorCompilation true/MultiProcessorCompilation false/' build/make/gen_msvs_vcxproj.sh\n"
                + m.group(0)
            ),
            "libvpx build script in prepare.py",
        )
    if mac in text and mac_copy not in text:
        text = replace_anchor(
            text,
            r'(?m)^([ \t]*)(' + re.escape(mac) + r')',
            lambda m: (
                m.group(1) + "# wallet-engine pins a yanked serde; its committed Cargo.lock keeps it resolvable.\n"
                + m.group(1) + mac_copy + "\n"
                + m.group(2)
            ),
            "macOS wallet-engine Cargo.lock in prepare.py",
        )
    path.write_text(text, encoding="utf-8", newline="")


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    customize_rc(
        root / "Telegram/Resources/winrc/Telegram.rc",
        {
            "CompanyName": "Yukigram",
            "FileDescription": "Yukigram",
            "ProductName": "Yukigram",
        },
        icon=True,
    )
    customize_rc(
        root / "Telegram/Resources/winrc/Updater.rc",
        {
            "CompanyName": "Yukigram",
            "FileDescription": "Yukigram Updater",
            "ProductName": "Yukigram",
        },
        icon=False,
    )
    customize_prepare(root / "Telegram/build/prepare/prepare.py")


if __name__ == "__main__":
    main()
