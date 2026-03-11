#!/usr/bin/env python3
"""environ - Environment variable explorer and comparator.

Single-file, zero-dependency CLI.
"""

import sys
import argparse
import os
import json


def cmd_list(args):
    env = dict(os.environ)
    if args.filter:
        env = {k: v for k, v in env.items() if args.filter.lower() in k.lower()}
    for k in sorted(env):
        v = env[k]
        if args.mask and len(v) > 8:
            v = v[:4] + "***"
        if len(v) > 80 and not args.full:
            v = v[:77] + "..."
        print(f"  {k}={v}")
    print(f"\n  {len(env)} variables")


def cmd_path(args):
    """Show PATH entries."""
    var = args.var or "PATH"
    value = os.environ.get(var, "")
    sep = ":" if ":" in value else ";"
    entries = value.split(sep)
    for i, entry in enumerate(entries, 1):
        exists = os.path.isdir(entry)
        emoji = "✅" if exists else "❌"
        print(f"  {i:3d}. {emoji} {entry}")
    dupes = len(entries) - len(set(entries))
    missing = sum(1 for e in entries if not os.path.isdir(e))
    print(f"\n  {len(entries)} entries, {dupes} duplicates, {missing} missing")


def cmd_snap(args):
    """Snapshot env to file."""
    with open(args.output, "w") as f:
        json.dump(dict(os.environ), f, indent=2, sort_keys=True)
    print(f"  Saved {len(os.environ)} vars to {args.output}")


def cmd_diff(args):
    """Compare current env to snapshot."""
    with open(args.file) as f:
        old = json.load(f)
    curr = dict(os.environ)
    added = set(curr) - set(old)
    removed = set(old) - set(curr)
    changed = {k for k in set(curr) & set(old) if curr[k] != old[k]}
    for k in sorted(added):
        print(f"  🟢 + {k}")
    for k in sorted(removed):
        print(f"  🔴 - {k}")
    for k in sorted(changed):
        print(f"  🟡 ~ {k}")
    print(f"\n  +{len(added)} -{len(removed)} ~{len(changed)}")


def main():
    p = argparse.ArgumentParser(prog="environ", description="Environment variable explorer")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("list", aliases=["ls"], help="List env vars")
    s.add_argument("-f", "--filter"); s.add_argument("-m", "--mask", action="store_true")
    s.add_argument("--full", action="store_true")
    s = sub.add_parser("path", help="Show PATH-like var")
    s.add_argument("var", nargs="?")
    s = sub.add_parser("snap", help="Snapshot to file")
    s.add_argument("output")
    s = sub.add_parser("diff", help="Diff vs snapshot")
    s.add_argument("file")
    args = p.parse_args()
    if not args.cmd: p.print_help(); return 1
    cmds = {"list": cmd_list, "ls": cmd_list, "path": cmd_path, "snap": cmd_snap, "diff": cmd_diff}
    return cmds[args.cmd](args) or 0


if __name__ == "__main__":
    sys.exit(main())
