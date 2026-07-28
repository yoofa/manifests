#!/usr/bin/env python3
"""Install packages from a CIPD ensure file into a workspace."""

import argparse
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ensure_file", help="CIPD ensure file to install")
    parser.add_argument("--root", default=".", help="Destination workspace (default: .)")
    parser.add_argument("--cipd", default=shutil.which("cipd"), help="Path to cipd executable")
    arguments = parser.parse_args()

    if not arguments.cipd:
        parser.error("cipd executable not found; pass --cipd /path/to/cipd")
    command = [arguments.cipd, "ensure", "-ensure-file", arguments.ensure_file,
               "-root", arguments.root]
    print(f"==> Running: {' '.join(command)}")
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
