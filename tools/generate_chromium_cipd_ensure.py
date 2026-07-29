#!/usr/bin/env python3
"""Generate the selected Chromium/WebRTC CIPD ensure file for a Chromium tag."""

import argparse
import json
from pathlib import Path
import sys

from generate_chromium_deps import (
    CHROMIUM_DEPS_URL,
    WEBRTC_DEPS_URL,
    fetch_gitiles_text,
    get_webrtc_revision,
    parse_deps,
    parse_gclient_gn_args,
)

DESCRIPTION_OVERRIDES = {
    "buildtools/linux64": "GN binary for Linux hosts.",
    "buildtools/mac": "GN binary for macOS hosts.",
    "buildtools/win": "GN binary for Windows hosts.",
    "buildtools/reclient": "Remote-execution client.",
    "third_party/ninja": "Ninja build tool for the current platform.",
}
# Reviewed non-Android CIPD dependencies. Android dependencies are generated
# by Chromium and are discovered directly from the selected WebRTC DEPS below.
# Keep this list independent of the local DEPS file, which is not an input to
# the Chromium/WebRTC CIPD update workflow.
CIPD_PATH_MAPPING = {
    # gn in buildtools
    "buildtools/linux64": (
        "src/buildtools/linux64",
        DESCRIPTION_OVERRIDES["buildtools/linux64"],
    ),
    "buildtools/mac": ("src/buildtools/mac", DESCRIPTION_OVERRIDES["buildtools/mac"]),
    "buildtools/win": ("src/buildtools/win", DESCRIPTION_OVERRIDES["buildtools/win"]),
    # clang-foramt in buildtools
    "buildtools/win-format": (
        "src/buildtools/win-format",
        "clang-format for win",
    ),
    "buildtools/mac-format": (
        "src/buildtools/mac-format",
        "clang-format for mac",
    ),
    "buildtools/mac_arm64-format": (
        "src/buildtools/mac_arm64-format",
        "clang-format for mac arm",
    ),
    "buildtools/linux-format": (
        "src/buildtools/linux-format",
        "clang-format for linux",
    ),
    "buildtools/reclient": (
        "src/buildtools/reclient",
        DESCRIPTION_OVERRIDES["buildtools/reclient"],
    ),
    "third_party/android_build_tools/aapt2/cipd": (
        "src/third_party/android_build_tools/aapt2/cipd",
        "Android aapt2 build tool.",
    ),
    "third_party/android_build_tools/bundletool/cipd": (
        "src/third_party/android_build_tools/bundletool/cipd",
        "Android bundletool.",
    ),
    "third_party/android_build_tools/error_prone/cipd": (
        "src/third_party/android_build_tools/error_prone/cipd",
        "Android Error Prone tool.",
    ),
    "third_party/android_build_tools/error_prone_javac/cipd": (
        "src/third_party/android_build_tools/error_prone_javac/cipd",
        "Android Error Prone javac tool.",
    ),
    "third_party/android_build_tools/manifest_merger/cipd": (
        "src/third_party/android_build_tools/manifest_merger/cipd",
        "Android manifest merger.",
    ),
    "third_party/android_build_tools/nullaway/cipd": (
        "src/third_party/android_build_tools/nullaway/cipd",
        "Android NullAway tool.",
    ),
    "third_party/android_sdk/public": (
        "src/third_party/android_sdk/public",
        "Android SDK.",
    ),
    "third_party/android_toolchain/ndk": (
        "src/third_party/android_toolchain/ndk",
        "Android NDK toolchain.",
    ),
    "third_party/androidx/cipd": (
        "src/third_party/androidx/cipd",
        "AndroidX dependencies.",
    ),
    "third_party/google-java-format/cipd": (
        "src/third_party/google-java-format/cipd",
        "Google Java Format.",
    ),
    "third_party/jdk/current": ("src/third_party/jdk/current", "Current JDK."),
    "third_party/jdk11": ("src/third_party/jdk11", "JDK 11 compatibility toolchain."),
    "third_party/kotlin_stdlib/cipd": (
        "src/third_party/kotlin_stdlib/cipd",
        "Kotlin standard library.",
    ),
    "third_party/kotlinc/current": (
        "src/third_party/kotlinc/current",
        "Kotlin compiler.",
    ),
    "third_party/ninja": (
        "src/third_party/ninja",
        DESCRIPTION_OVERRIDES["third_party/ninja"],
    ),
    "third_party/r8/cipd": ("src/third_party/r8/cipd", "Android R8 optimizer."),
    "third_party/r8/d8/cipd": ("src/third_party/r8/d8/cipd", "Android D8 dexer."),
    "third_party/turbine/cipd": (
        "src/third_party/turbine/cipd",
        "Turbine Java compiler.",
    ),
    "tools/clang/dsymutil": ("src/tools/clang/dsymutil", "macOS dSYM utility."),
}


def classify_cipd_paths(webrtc_dependencies, chromium_dependencies):
    """Resolve reviewed CIPD paths, preferring WebRTC then Chromium DEPS."""
    migrated = []
    not_migrated = []
    for destination, (deps_path, description) in CIPD_PATH_MAPPING.items():
        entry = webrtc_dependencies.get(deps_path)
        source = "WebRTC"
        if not isinstance(entry, dict) or entry.get("dep_type") != "cipd":
            chromium_entry = chromium_dependencies.get(deps_path)
            if (
                isinstance(chromium_entry, dict)
                and chromium_entry.get("dep_type") == "cipd"
            ):
                entry = chromium_entry
                source = "Chromium"
        if not isinstance(entry, dict) or entry.get("dep_type") != "cipd":
            not_migrated.append((destination, deps_path))
            continue
        migrated.append((destination, deps_path, description, entry, source))
    for deps_path, entry in sorted(webrtc_dependencies.items()):
        if not (
            deps_path.startswith("src/third_party/android_deps/")
            and isinstance(entry, dict)
            and entry.get("dep_type") == "cipd"
        ):
            continue
        destination = deps_path.removeprefix("src/")
        migrated.append(
            (
                destination,
                deps_path,
                "Android dependency generated by Chromium's android_deps tooling.",
                entry,
                "WebRTC Android DEPS",
            )
        )
    return migrated, not_migrated


def package_lines(migrated):
    """Yield destination path, package, and version for migrated CIPD entries."""
    for destination, webrtc_path, description, entry, _source in migrated:
        for package in entry.get("packages", []):
            package_name = package.get("package")
            version = package.get("version")
            if not package_name or not version:
                raise ValueError(f"Invalid CIPD package in {webrtc_path}")
            # DEPS escapes template variables for Python formatting; CIPD uses
            # the single-brace spelling in ensure files.
            yield (
                destination,
                description,
                package_name.replace("${{", "${").replace("}}", "}"),
                version,
            )


def write_ensure(
    webrtc_deps, chromium_deps, chromium_tag, webrtc_revision, output_path
):
    _, webrtc_dependencies = parse_deps(webrtc_deps)
    _, chromium_dependencies = parse_deps(chromium_deps)
    migrated, not_migrated = classify_cipd_paths(
        webrtc_dependencies, chromium_dependencies
    )
    lines = [
        "# Generated; do not edit package versions manually.",
        f"# Chromium tag: {chromium_tag}",
        f"# Chromium DEPS: {CHROMIUM_DEPS_URL.format(tag=chromium_tag)}",
        f"# WebRTC revision: {webrtc_revision}",
        f"# WebRTC DEPS: {WEBRTC_DEPS_URL.format(revision=webrtc_revision)}",
        "",
    ]
    count = 0
    current_destination = None
    for destination, description, package_name, version in package_lines(migrated):
        if destination != current_destination:
            if current_destination is not None:
                lines.append("")
            lines.append(f"# {description}")
            lines.append(f"@Subdir {destination}")
            current_destination = destination
        lines.append(f"{package_name} {version}")
        count += 1
    if current_destination is not None:
        lines.append("")
    with open(output_path, "w", encoding="utf-8") as output_file:
        output_file.write("\n".join(lines))
    return count, migrated, not_migrated


def write_migration_report(
    chromium_tag, webrtc_revision, migrated, not_migrated, output_path
):
    """Document which reviewed local DEPS paths still exist upstream."""
    lines = [
        "# Chromium/WebRTC CIPD migration report",
        "",
        f"- Chromium tag: `{chromium_tag}`",
        f"- Chromium DEPS: {CHROMIUM_DEPS_URL.format(tag=chromium_tag)}",
        f"- WebRTC revision: `{webrtc_revision}`",
        f"- WebRTC DEPS: {WEBRTC_DEPS_URL.format(revision=webrtc_revision)}",
        f"- Explicit non-Android paths reviewed: {len(CIPD_PATH_MAPPING)}",
        f"- Explicit paths from WebRTC DEPS: "
        f"{sum(source == 'WebRTC' for *_entry, source in migrated)}",
        f"- Explicit paths using Chromium DEPS fallback: "
        f"{sum(source == 'Chromium' for *_entry, source in migrated)}",
        f"- Android paths discovered directly from WebRTC DEPS: "
        f"{sum(source == 'WebRTC Android DEPS' for *_entry, source in migrated)}",
        f"- Not migrated because the path is absent from both DEPS files: {len(not_migrated)}",
        "",
        "## Explicitly migrated",
        "",
        "WebRTC DEPS is preferred for these reviewed paths. When it does not contain "
        "a path, the selected Chromium DEPS is used as a fallback.",
        "",
        "| Workspace path | DEPS path | Source | Packages |",
        "| --- | --- | --- | ---: |",
    ]
    lines.extend(
        f"| `{destination}` | `{webrtc_path}` | {source} | {len(entry.get('packages', []))} |"
        for destination, webrtc_path, _description, entry, source in migrated
        if source in {"WebRTC", "Chromium"}
    )
    lines.extend(
        (
            "",
            "## Android dependencies discovered from WebRTC DEPS",
            "",
            "These paths are generated by Chromium's `android_deps` tooling. They are "
            "not maintained in `CIPD_PATH_MAPPING`; all CIPD entries under "
            "`src/third_party/android_deps/` are included automatically for the selected "
            "WebRTC revision.",
            "",
            "| Workspace path | WebRTC DEPS path | Packages |",
            "| --- | --- | ---: |",
        )
    )
    lines.extend(
        f"| `{destination}` | `{webrtc_path}` | {len(entry.get('packages', []))} |"
        for destination, webrtc_path, _description, entry, source in migrated
        if source == "WebRTC Android DEPS"
    )
    lines.extend(
        (
            "",
            "## Not migrated",
            "",
            "These reviewed paths do not exist as CIPD entries in either selected DEPS "
            "file, so they are intentionally excluded rather than retaining stale versions.",
            "",
            "| Workspace path | Expected WebRTC DEPS path |",
            "| --- | --- |",
        )
    )
    lines.extend(
        f"| `{destination}` | `{webrtc_path}` |"
        for destination, webrtc_path in not_migrated
    )
    lines.append("")
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")


def gn_literal(value):
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, (int, float)):
        return str(value)
    raise ValueError(f"Unsupported GN argument value: {value!r}")


def write_gclient_args(
    webrtc_deps, chromium_deps, chromium_tag, webrtc_revision, output_path
):
    """Generate the GNI arguments prescribed by the pinned WebRTC DEPS."""
    arguments = parse_gclient_gn_args(webrtc_deps)
    source = "WebRTC"
    if not arguments:
        arguments = parse_gclient_gn_args(chromium_deps)
        source = "Chromium fallback"
    lines = [
        "# Generated from the Chromium/WebRTC-pinned DEPS; do not edit.",
        f"# Chromium tag: {chromium_tag}",
        f"# WebRTC revision: {webrtc_revision}",
        f"# gclient_gn_args source: {source} DEPS",
        "",
    ]
    lines.extend(f"{name} = {gn_literal(value)}" for name, value in arguments)
    lines.append("")
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")
    return len(arguments)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chromium_tag", help="Chromium tag, e.g. 150.0.7871.63")
    parser.add_argument(
        "--output",
        default="tools/chromium_webrtc_cipd.ensure",
        help="Output ensure file (default: tools/chromium_webrtc_cipd.ensure)",
    )
    parser.add_argument(
        "--report",
        default="chromium_webrtc_cipd_migration.md",
        help="Migration report path (default: chromium_webrtc_cipd_migration.md)",
    )
    parser.add_argument(
        "--gclient-args-output",
        default="tools/gclient_args.gni",
        help="GNI output path (default: tools/gclient_args.gni)",
    )
    arguments = parser.parse_args()

    chromium_deps = fetch_gitiles_text(
        CHROMIUM_DEPS_URL.format(tag=arguments.chromium_tag)
    )
    webrtc_revision = get_webrtc_revision(chromium_deps)
    webrtc_deps = fetch_gitiles_text(WEBRTC_DEPS_URL.format(revision=webrtc_revision))
    count, migrated, not_migrated = write_ensure(
        webrtc_deps,
        chromium_deps,
        arguments.chromium_tag,
        webrtc_revision,
        arguments.output,
    )
    write_migration_report(
        arguments.chromium_tag,
        webrtc_revision,
        migrated,
        not_migrated,
        arguments.report,
    )
    args_count = write_gclient_args(
        webrtc_deps,
        chromium_deps,
        arguments.chromium_tag,
        webrtc_revision,
        arguments.gclient_args_output,
    )
    print(f"Generated {arguments.output} with {count} CIPD packages.")
    print(
        f"Generated {arguments.report}: {len(migrated)} migrated, "
        f"{len(not_migrated)} not migrated."
    )
    print(f"Generated {arguments.gclient_args_output} with {args_count} GN arguments.")


if __name__ == "__main__":
    main()
