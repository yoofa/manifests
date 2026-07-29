#! /usr/bin/env python3
# vim:fenc=utf-8
#
# Copyright © 2026 youfa <vsyfar@gmail.com>
#
# Distributed under terms of the GPLv2 license.

""" """

#!/usr/bin/env python3
import os
import re
import xml.dom.minidom
import xml.etree.ElementTree as ET


# 读取 DEPS 内容的 Mock 环境
class Var:
    def __init__(self, name):
        self.name = name

    def __add__(self, other):
        return str(self) + str(other)

    def __radd__(self, other):
        return str(other) + str(self)

    def __str__(self):
        return f"${{{self.name}}}"


def parse_deps_file(deps_path):
    """解析 Python 语法的 DEPS 文件"""
    with open(deps_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Mock 常见的 DEPS 内置函数/变量
    global_env = {
        "Var": Var,
        "Str": str,
        "True": True,
        "False": False,
        "None": None,
    }
    local_env = {}

    # 执行 DEPS 内容以获取 deps 字典和 vars 字典
    exec(content, global_env, local_env)
    return local_env.get("deps", {}), local_env.get("vars", {})


def resolve_var(val, vars_dict):
    """递归展开 DEPS 中的 Var() 变量"""
    if isinstance(val, Var):
        var_name = val.name
        raw = vars_dict.get(var_name, "")
        return resolve_var(raw, vars_dict)
    if isinstance(val, str):
        # 匹配 ${var_name}
        def repl(match):
            var_name = match.group(1)
            return str(vars_dict.get(var_name, match.group(0)))

        return re.sub(r"\$\{([^}]+)\}", repl, val)
    return str(val)


def convert_deps_to_manifest(deps_path, output_manifest):
    deps, vars_dict = parse_deps_file(deps_path)

    # 1. 创建 Manifest XML 根节点
    manifest = ET.Element("manifest")

    # 默认 remotes 映射表，用来提取公共 Prefix
    remotes = {}
    projects = []

    for path, dep_info in deps.items():
        # CIPD packages are generated from the Chromium/WebRTC-pinned DEPS by
        # tools/generate_chromium_webrtc_deps.py, not from this legacy DEPS.
        if isinstance(dep_info, dict) and dep_info.get("dep_type") == "cipd":
            continue

        # B. 提取 Git 依赖
        url = ""
        if isinstance(dep_info, str):
            url = dep_info
        elif isinstance(dep_info, dict) and "url" in dep_info:
            url = dep_info["url"]

        if not url:
            continue

        # 展开 URL 中的变量
        url = resolve_var(url, vars_dict)

        # 解析 URL 和 Commit Hash (@部分)
        if "@" in url:
            git_url, revision = url.split("@", 1)
        else:
            git_url = url
            revision = "main"

        # 提取域名/Prefix 作为 remote_name
        # 示例: https://chromium.googlesource.com/chromium/src/build -> remote: googlesource
        if git_url.startswith("https://chromium.googlesource.com/"):
            remote_name = "chromium"
            base_fetch = "https://chromium.googlesource.com/"
        elif git_url.startswith("https://android.googlesource.com/"):
            remote_name = "android"
            base_fetch = "https://android.googlesource.com/"
        elif git_url.startswith("https://github.com/"):
            remote_name = "github"
            base_fetch = "https://github.com/"
        else:
            remote_name = "origin"
            base_fetch = git_url.rsplit("/", 1)[0] + "/"

        remotes[remote_name] = base_fetch

        # 计算 project name (去掉 base_fetch 前缀)
        if git_url.startswith(base_fetch):
            proj_name = git_url[len(base_fetch) :]
        else:
            proj_name = git_url

        proj_path = path

        if proj_name.endswith(".git"):
            proj_name = proj_name[:-4]

        projects.append(
            {
                "path": proj_path,
                "name": proj_name,
                "remote": remote_name,
                "revision": revision,
            }
        )

    # 2. 写入 <remote> 节点
    for r_name, r_fetch in remotes.items():
        remote_elem = ET.SubElement(manifest, "remote")
        remote_elem.set("name", r_name)
        remote_elem.set("fetch", r_fetch)

    # 3. 写入 <project> 节点
    for p in projects:
        proj_elem = ET.SubElement(manifest, "project")
        proj_elem.set("path", p["path"])
        proj_elem.set("name", p["name"])
        proj_elem.set("remote", p["remote"])
        proj_elem.set("revision", p["revision"])

    # 格式化美化并保存 XML
    raw_xml = ET.tostring(manifest, encoding="utf-8")
    parsed = xml.dom.minidom.parseString(raw_xml)
    pretty_xml = parsed.toprettyxml(indent="  ")

    with open(output_manifest, "w", encoding="utf-8") as f:
        f.write(pretty_xml)
    print(f"✅ 已成功转换 {len(projects)} 个 Git 仓库到 Manifest: {output_manifest}")

if __name__ == "__main__":
    DEPS_FILE = "DEPS"
    MANIFEST_OUT = "third_party.xml"

    if os.path.exists(DEPS_FILE):
        convert_deps_to_manifest(DEPS_FILE, MANIFEST_OUT)
    else:
        print(f"❌ 找不到 {DEPS_FILE} 文件，请检查路径！")
