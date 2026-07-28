#!/usr/bin/env python3
"""Generate the selected Chromium/WebRTC CIPD ensure file for a Chromium tag."""

import argparse
import sys

from generate_chromium_deps import (
    CHROMIUM_DEPS_URL,
    WEBRTC_DEPS_URL,
    fetch_gitiles_text,
    get_webrtc_revision,
    parse_deps,
)


# Manifest workspace paths mapped to their WebRTC DEPS keys. Keep this list
# explicit: WebRTC DEPS also contains optional Android and Fuchsia packages.
CIPD_PATH_MAPPING = {
    "buildtools/third_party/mold/cipd": (
        "src/buildtools/third_party/mold/cipd", "Mold linker for Linux builds."),
    "buildtools/linux64": (
        "src/buildtools/linux64", "GN binary for Linux hosts."),
    "buildtools/mac": (
        "src/buildtools/mac", "GN binary for macOS hosts."),
    "buildtools/win": (
        "src/buildtools/win", "GN binary for Windows hosts."),
    "buildtools/reclient": (
        "src/buildtools/reclient", "Remote-execution client."),
    "third_party/ninja": (
        "src/third_party/ninja", "Ninja build tool for the current platform."),
    "third_party/siso/cipd": (
        "src/third_party/siso/cipd", "Siso build scheduler for the current platform."),
    "tools/resultdb": (
        "src/tools/resultdb", "ResultDB adapter for the current platform."),
    "third_party/pipewire/linux-amd64": (
        "src/third_party/pipewire/linux-amd64", "PipeWire runtime and WirePlumber for Linux."),
}


def package_lines(dependencies):
    """Yield destination path, package, and version for selected CIPD entries."""
    for destination, (webrtc_path, description) in CIPD_PATH_MAPPING.items():
        entry = dependencies.get(webrtc_path)
        if not isinstance(entry, dict) or entry.get("dep_type") != "cipd":
            print(f"warning: {webrtc_path} is not a CIPD dependency", file=sys.stderr)
            continue
        for package in entry.get("packages", []):
            package_name = package.get("package")
            version = package.get("version")
            if not package_name or not version:
                raise ValueError(f"Invalid CIPD package in {webrtc_path}")
            # DEPS escapes template variables for Python formatting; CIPD uses
            # the single-brace spelling in ensure files.
            yield (destination, description,
                   package_name.replace("${{", "${").replace("}}", "}"), version)


def write_ensure(webrtc_deps, chromium_tag, webrtc_revision, output_path):
    _, dependencies = parse_deps(webrtc_deps)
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
    for destination, description, package_name, version in package_lines(dependencies):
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
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chromium_tag", help="Chromium tag, e.g. 150.0.7871.63")
    parser.add_argument("--output", default="chromium_cipd.ensure",
                        help="Output ensure file (default: chromium_cipd.ensure)")
    arguments = parser.parse_args()

    chromium_deps = fetch_gitiles_text(
        CHROMIUM_DEPS_URL.format(tag=arguments.chromium_tag))
    webrtc_revision = get_webrtc_revision(chromium_deps)
    webrtc_deps = fetch_gitiles_text(
        WEBRTC_DEPS_URL.format(revision=webrtc_revision))
    count = write_ensure(webrtc_deps, arguments.chromium_tag, webrtc_revision,
                         arguments.output)
    print(f"Generated {arguments.output} with {count} CIPD packages.")


if __name__ == "__main__":
    main()
