#!/usr/bin/env python3
"""Generate a minimal non-Git DEPS file for gclient-managed tool artifacts."""

import argparse
from pathlib import Path

from generate_chromium_deps import (
    CHROMIUM_DEPS_URL,
    WEBRTC_DEPS_URL,
    fetch_gitiles_text,
    get_webrtc_revision,
    parse_deps,
    parse_gclient_gn_args,
)


# Reviewed non-Git CIPD dependencies. Keep this mapping self-contained so the
# generated-DEPS workflow has no dependency on legacy ensure/GCS generators.
CIPD_DEPS_PATH_MAPPING = {
    "buildtools/linux64": "src/buildtools/linux64",
    "buildtools/mac": "src/buildtools/mac",
    "buildtools/reclient": "src/buildtools/reclient",
    "buildtools/win": "src/buildtools/win",
    "third_party/android_build_tools/aapt2/cipd": "src/third_party/android_build_tools/aapt2/cipd",
    "third_party/android_build_tools/bundletool/cipd": "src/third_party/android_build_tools/bundletool/cipd",
    "third_party/android_build_tools/error_prone/cipd": "src/third_party/android_build_tools/error_prone/cipd",
    "third_party/android_build_tools/error_prone_javac/cipd": "src/third_party/android_build_tools/error_prone_javac/cipd",
    "third_party/android_build_tools/manifest_merger/cipd": "src/third_party/android_build_tools/manifest_merger/cipd",
    "third_party/android_build_tools/nullaway/cipd": "src/third_party/android_build_tools/nullaway/cipd",
    "third_party/android_sdk/public": "src/third_party/android_sdk/public",
    "third_party/android_toolchain/ndk": "src/third_party/android_toolchain/ndk",
    "third_party/androidx/cipd": "src/third_party/androidx/cipd",
    "third_party/google-java-format/cipd": "src/third_party/google-java-format/cipd",
    "third_party/jdk/current": "src/third_party/jdk/current",
    "third_party/jdk11": "src/third_party/jdk11",
    "third_party/kotlin_stdlib/cipd": "src/third_party/kotlin_stdlib/cipd",
    "third_party/kotlinc/current": "src/third_party/kotlinc/current",
    "third_party/ninja": "src/third_party/ninja",
    "third_party/r8/cipd": "src/third_party/r8/cipd",
    "third_party/r8/d8/cipd": "src/third_party/r8/d8/cipd",
    "third_party/turbine/cipd": "src/third_party/turbine/cipd",
    "tools/clang/dsymutil": "src/tools/clang/dsymutil",
}

# These are workspace-relative because this generated DEPS is copied to the
# workspace root, whereas upstream Chromium spells the same paths with src/.
RECURSEDEPS = ["buildtools", "third_party/instrumented_libs"]
GCLIENT_GN_ARGS_FILE = "build/config/gclient_args.gni"
HOOKS = [
    {
        "name": "install_linux_sysroot",
        "pattern": ".",
        "condition": 'host_os == "linux"',
        "action": [
            "python3",
            "build/linux/sysroot_scripts/install-sysroot.py",
            "--arch=amd64",
        ],
    },
]


class DepsExpression:
    """A DEPS expression that must be emitted without Python string quoting."""

    def __init__(self, expression):
        self.expression = expression


def entry_for_type(webrtc_dependencies, chromium_dependencies, deps_path, dep_type):
    """Return a typed entry, preferring WebRTC DEPS over Chromium DEPS."""
    for source, dependencies in (("WebRTC", webrtc_dependencies),
                                 ("Chromium", chromium_dependencies)):
        entry = dependencies.get(deps_path)
        if isinstance(entry, dict) and entry.get("dep_type") == dep_type:
            return entry, source
    return None, None


def collect_deps(webrtc_deps, chromium_deps):
    """Collect reviewed non-Git DEPS entries using workspace-relative paths."""
    _webrtc_vars, webrtc_dependencies = parse_deps(webrtc_deps)
    _chromium_vars, chromium_dependencies = parse_deps(chromium_deps)
    dependencies = {}
    sources = {}
    missing = []

    for destination, deps_path in CIPD_DEPS_PATH_MAPPING.items():
        entry, source = entry_for_type(
            webrtc_dependencies, chromium_dependencies, deps_path, "cipd")
        if entry is None:
            missing.append((destination, deps_path, "cipd"))
            continue
        dependencies[destination] = entry
        sources[destination] = source

    # Android dependencies are selected dynamically from the pinned WebRTC
    # DEPS, as required by Chromium's android_deps generator.
    for deps_path, entry in sorted(webrtc_dependencies.items()):
        if not (deps_path.startswith("src/third_party/android_deps/")
                and isinstance(entry, dict) and entry.get("dep_type") == "cipd"):
            continue
        destination = deps_path.removeprefix("src/")
        dependencies[destination] = entry
        sources[destination] = "WebRTC Android DEPS"

    # gclient makes its standard host variables available. This variable is
    # not guaranteed for a non-Chromium solution, but is required by the
    # upstream clang-format GCS conditions.
    variables = {
        "checkout_android": True,
        "checkout_linux": True,
        "checkout_mac": True,
        "checkout_win": True,
        "non_git_source": True,
    }
    return variables, dependencies, sources, missing


def format_value(value, indent=0):
    """Format DEPS values one field per line for reviewable generated files."""
    if isinstance(value, DepsExpression):
        return [value.expression]
    if isinstance(value, dict):
        lines = ["{"]
        for key, nested_value in sorted(value.items()):
            nested_lines = format_value(nested_value, indent + 2)
            lines.append(f"{' ' * (indent + 2)}{key!r}: {nested_lines[0]}")
            lines.extend(nested_lines[1:])
            lines[-1] += ","
        lines.append(f"{' ' * indent}}}")
        return lines
    if isinstance(value, list):
        lines = ["["]
        for nested_value in value:
            nested_lines = format_value(nested_value, indent + 2)
            lines.append(f"{' ' * (indent + 2)}{nested_lines[0]}")
            lines.extend(nested_lines[1:])
            lines[-1] += ","
        lines.append(f"{' ' * indent}]")
        return lines
    return [repr(value)]


def format_assignment(name, value):
    """Format a top-level DEPS assignment."""
    rendered = format_value(value)
    return [f"{name} = {rendered[0]}", *rendered[1:]]


def format_deps(dependencies):
    """Format each dependency separately to keep long package lists legible."""
    lines = ["deps = {"]
    for destination, entry in sorted(dependencies.items()):
        rendered = format_value(entry, indent=2)
        lines.append(f"  {destination!r}: {rendered[0]}")
        lines.extend(rendered[1:])
        lines[-1] += ","
    lines.append("}")
    return lines


def write_deps(chromium_tag, webrtc_revision, webrtc_deps, chromium_deps,
               output_path):
    variables, dependencies, sources, missing = collect_deps(
        webrtc_deps, chromium_deps)
    gclient_gn_args = parse_gclient_gn_args(webrtc_deps)
    if not gclient_gn_args:
        gclient_gn_args = parse_gclient_gn_args(chromium_deps)
    variables.update(gclient_gn_args)
    if "android_ndk_version" in variables:
        variables["android_ndk_version"] = DepsExpression(
            f"Str({variables['android_ndk_version']!r})")

    lines = [
        "# Generated from Chromium/WebRTC DEPS; do not edit.",
        f"# Chromium tag: {chromium_tag}",
        f"# Chromium DEPS: {CHROMIUM_DEPS_URL.format(tag=chromium_tag)}",
        f"# WebRTC revision: {webrtc_revision}",
        f"# WebRTC DEPS: {WEBRTC_DEPS_URL.format(revision=webrtc_revision)}",
        "# This file intentionally excludes Git dependencies; repo manages those.",
        "",
        f"gclient_gn_args_file = {GCLIENT_GN_ARGS_FILE!r}",
        "",
    ]
    lines.extend(format_assignment(
        "gclient_gn_args", [name for name, _value in gclient_gn_args]))
    lines.append("")
    lines.extend(format_assignment("vars", variables))
    lines.append("")
    lines.extend(format_deps(dependencies))
    lines.append("")
    lines.extend(format_assignment("recursedeps", RECURSEDEPS))
    lines.append("")
    lines.extend(format_assignment("hooks", HOOKS))
    lines.append("")
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")
    return len(dependencies), sources, missing


def write_report(chromium_tag, webrtc_revision, sources, missing, output_path):
    """Record which selected entries came from WebRTC or Chromium DEPS."""
    lines = [
        "# Chromium/WebRTC non-Git DEPS migration report",
        "",
        f"- Chromium tag: `{chromium_tag}`",
        f"- Chromium DEPS: {CHROMIUM_DEPS_URL.format(tag=chromium_tag)}",
        f"- WebRTC revision: `{webrtc_revision}`",
        f"- WebRTC DEPS: {WEBRTC_DEPS_URL.format(revision=webrtc_revision)}",
        "- This generated DEPS intentionally contains only direct CIPD entries; recursive DEPS may add GCS objects.",
        "- `recursedeps` manages buildtools and instrumented_libs transitive artifacts.",
        "- Hooks install the Linux amd64 sysroot during `gclient sync`.",
        "",
        "## Selected entries",
        "",
        "| Workspace path | Source |",
        "| --- | --- |",
    ]
    lines.extend(f"| `{path}` | {source} |" for path, source in sorted(sources.items()))
    lines.extend((
        "",
        "## Unresolved reviewed entries",
        "",
        "| Workspace path | Upstream DEPS path | Expected type |",
        "| --- | --- | --- |",
    ))
    lines.extend(
        f"| `{destination}` | `{deps_path}` | `{dep_type}` |"
        for destination, deps_path, dep_type in missing
    )
    lines.append("")
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chromium_tag", help="Chromium tag, e.g. 150.0.7871.63")
    parser.add_argument(
        "--output",
        default="tools/chromium_webrtc.DEPS",
        help="Generated DEPS path (default: tools/chromium_webrtc.DEPS)",
    )
    parser.add_argument(
        "--report",
        default="tools/chromium_webrtc_deps_migration.md",
        help="Migration report path (default: tools/chromium_webrtc_deps_migration.md)",
    )
    arguments = parser.parse_args()

    chromium_deps = fetch_gitiles_text(
        CHROMIUM_DEPS_URL.format(tag=arguments.chromium_tag))
    webrtc_revision = get_webrtc_revision(chromium_deps)
    webrtc_deps = fetch_gitiles_text(WEBRTC_DEPS_URL.format(revision=webrtc_revision))
    count, sources, missing = write_deps(
        arguments.chromium_tag, webrtc_revision, webrtc_deps, chromium_deps,
        arguments.output)
    write_report(
        arguments.chromium_tag, webrtc_revision, sources, missing,
        arguments.report)
    print(f"Generated {arguments.output} with {count} non-Git entries.")
    print(f"Generated {arguments.report}.")
    print("Sources: " + ", ".join(
        f"{source}={sum(value == source for value in sources.values())}"
        for source in sorted(set(sources.values()))))
    if missing:
        print("Unresolved entries:")
        for destination, deps_path, dep_type in missing:
            print(f"  {destination} ({deps_path}; {dep_type})")


if __name__ == "__main__":
    main()
