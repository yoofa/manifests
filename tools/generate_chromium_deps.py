#!/usr/bin/env python3
"""Generate a repo manifest for selected WebRTC Chromium dependencies."""

import argparse
import ast
import base64
import re
import sys
import urllib.parse
import urllib.request
import xml.dom.minidom
import xml.etree.ElementTree as ET

PATH_MAPPING = {
    "build": "src/build",
    "buildtools": "src/buildtools",
    "testing": "src/testing",
    "tools": "src/tools",
    "third_party/depot_tools": "src/third_party/depot_tools",
    "third_party/clang-format/script": "src/third_party/clang-format/script",
    "third_party/libc++/src": "src/third_party/libc++/src",
    "third_party/libc++abi/src": "src/third_party/libc++abi/src",
    "third_party/llvm-libc/src": "src/third_party/llvm-libc/src",
    "third_party/libunwind/src": "src/third_party/libunwind/src",
    "third_party/googletest/src": "src/third_party/googletest/src",
    "third_party/re2/src": "src/third_party/re2/src",
    "third_party/google_benchmark/src": "src/third_party/google_benchmark/src",
    "third_party/google-truth/src": "src/third_party/google-truth/src",
    "third_party/jsoncpp/source": "src/third_party/jsoncpp/source",
    "third_party/perfetto": "src/third_party/perfetto",
    "third_party/protobuf-javascript/src": "src/third_party/protobuf-javascript/src",
    "third_party/libsrtp": "src/third_party/libsrtp",
    "third_party/catapult": "src/third_party/catapult",
    "third_party/ffmpeg": "src/third_party/ffmpeg",
    "third_party/nasm": "src/third_party/nasm",
    "third_party/libyuv": "src/third_party/libyuv",
    "third_party/libpfm4/src": "src/third_party/libpfm4/src",
    "third_party/libjpeg_turbo": "src/third_party/libjpeg_turbo",
    "third_party/colorama/src": "src/third_party/colorama/src",
    "third_party/compiler-rt/src": "src/third_party/compiler-rt/src",
}

CHROMIUM_DEPS_URL = (
    "https://chromium.googlesource.com/chromium/src/+/refs/tags/{tag}/DEPS"
)
WEBRTC_DEPS_URL = "https://webrtc.googlesource.com/src/+/{revision}/DEPS"


def fetch_gitiles_text(url):
    """Fetch a Gitiles file through its base64-encoded raw-content endpoint."""
    request = urllib.request.Request(f"{url}?format=TEXT")
    with urllib.request.urlopen(request, timeout=30) as response:
        return base64.b64decode(response.read()).decode("utf-8")


def evaluate(node, variables):
    """Evaluate the small, data-only Python subset used in DEPS files."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Dict):
        return {
            evaluate(key, variables): evaluate(value, variables)
            for key, value in zip(node.keys, node.values)
        }
    if isinstance(node, (ast.List, ast.Tuple)):
        return [evaluate(element, variables) for element in node.elts]
    if isinstance(node, ast.Name):
        return {"True": True, "False": False, "None": None}.get(node.id, node.id)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return evaluate(node.left, variables) + evaluate(node.right, variables)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        arguments = [evaluate(argument, variables) for argument in node.args]
        if node.func.id == "Var" and len(arguments) == 1:
            return variables.get(arguments[0], f"${{{arguments[0]}}}")
        if node.func.id == "Str" and len(arguments) == 1:
            return str(arguments[0])
    raise ValueError(f"Unsupported DEPS expression: {ast.dump(node)}")


def parse_deps(text):
    """Return the `vars` and `deps` dictionaries without executing the file."""
    variables = {}
    dependencies = {}
    for statement in ast.parse(text).body:
        if not isinstance(statement, ast.Assign) or len(statement.targets) != 1:
            continue
        target = statement.targets[0]
        if not isinstance(target, ast.Name) or target.id not in {"vars", "deps"}:
            continue
        value = evaluate(statement.value, variables)
        if target.id == "vars":
            variables = value
        else:
            dependencies = value
    return variables, dependencies


def parse_gclient_gn_args(text):
    """Return gclient GN argument names and their values from a DEPS file."""
    variables, _ = parse_deps(text)
    for statement in ast.parse(text).body:
        if not isinstance(statement, ast.Assign) or len(statement.targets) != 1:
            continue
        target = statement.targets[0]
        if isinstance(target, ast.Name) and target.id == "gclient_gn_args":
            names = evaluate(statement.value, variables)
            return [(name, variables[name]) for name in names if name in variables]
    return []


def dependency_url(entry):
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict):
        return entry.get("url", "")
    return ""


def get_webrtc_revision(chromium_deps):
    _, dependencies = parse_deps(chromium_deps)
    url = dependency_url(dependencies.get("src/third_party/webrtc"))
    match = re.search(r"@([0-9a-f]{40})$", url)
    if not match:
        raise ValueError("Could not find a pinned src/third_party/webrtc revision")
    return match.group(1)


def remote_for_url(git_url):
    known_remotes = (
        ("https://chromium.googlesource.com/", "chromium"),
        ("https://webrtc.googlesource.com/", "webrtc"),
        ("https://android.googlesource.com/", "android"),
        ("https://github.com/", "github"),
    )
    for fetch, name in known_remotes:
        if git_url.startswith(fetch):
            return name, fetch, git_url[len(fetch) :]
    fetch, name = git_url.rsplit("/", 1)[0] + "/", "origin"
    return name, fetch, git_url[len(fetch) :]


def find_dependency(webrtc_dependencies, chromium_dependencies, path):
    """Return a DEPS entry, preferring WebRTC over Chromium."""
    entry = webrtc_dependencies.get(path)
    if entry is not None:
        return entry, "WebRTC"
    entry = chromium_dependencies.get(path)
    if entry is not None:
        return entry, "Chromium"
    return None, None


def generate_manifest(webrtc_deps, chromium_deps, chromium_tag, webrtc_revision,
                      output_path):
    _, webrtc_dependencies = parse_deps(webrtc_deps)
    _, chromium_dependencies = parse_deps(chromium_deps)
    manifest = ET.Element("manifest")
    ET.SubElement(manifest, "notice").text = (
        f"Chromium tag: {chromium_tag} | "
        f"Chromium DEPS: {CHROMIUM_DEPS_URL.format(tag=chromium_tag)} | "
        f"WebRTC revision: {webrtc_revision} | "
        f"WebRTC DEPS: {WEBRTC_DEPS_URL.format(revision=webrtc_revision)}"
    )
    remotes = {}
    projects = []

    for manifest_path, deps_path in PATH_MAPPING.items():
        entry, source = find_dependency(
            webrtc_dependencies, chromium_dependencies, deps_path)
        url = dependency_url(entry)
        if not url:
            print(
                f"warning: {deps_path} is not present in WebRTC or Chromium DEPS",
                file=sys.stderr,
            )
            continue
        if source == "Chromium":
            print(f"Using Chromium DEPS fallback for {deps_path}.", file=sys.stderr)
        git_url, separator, revision = url.rpartition("@")
        if not separator:
            print(f"warning: {deps_path} is not pinned: {url}", file=sys.stderr)
            continue
        remote_name, fetch, project_name = remote_for_url(git_url)
        remotes[remote_name] = fetch
        projects.append(
            (manifest_path, project_name.removesuffix(".git"), remote_name, revision)
        )

    for name in sorted(remotes):
        ET.SubElement(manifest, "remote", name=name, fetch=remotes[name])
    for path, name, remote, revision in projects:
        ET.SubElement(
            manifest, "project", path=path, name=name, remote=remote, revision=revision
        )

    rendered = xml.dom.minidom.parseString(ET.tostring(manifest, encoding="utf-8"))
    with open(output_path, "w", encoding="utf-8") as output_file:
        output_file.write(
            rendered.toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")
        )
    return len(projects)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chromium_tag", help="Chromium tag, e.g. 150.0.7871.63")
    parser.add_argument(
        "--output",
        default="chromium_deps.xml",
        help="Output manifest path (default: chromium_deps.xml)",
    )
    arguments = parser.parse_args()

    tag = urllib.parse.quote(arguments.chromium_tag, safe="._-")
    chromium_url = CHROMIUM_DEPS_URL.format(tag=tag)
    print(f"Fetching Chromium DEPS for {arguments.chromium_tag}...", file=sys.stderr)
    chromium_deps = fetch_gitiles_text(chromium_url)
    webrtc_revision = get_webrtc_revision(chromium_deps)
    print(f"Using WebRTC revision {webrtc_revision}...", file=sys.stderr)
    webrtc_deps = fetch_gitiles_text(WEBRTC_DEPS_URL.format(revision=webrtc_revision))
    count = generate_manifest(
        webrtc_deps, chromium_deps, arguments.chromium_tag, webrtc_revision,
        arguments.output
    )
    print(f"Generated {arguments.output} with {count} projects.")


if __name__ == "__main__":
    main()
