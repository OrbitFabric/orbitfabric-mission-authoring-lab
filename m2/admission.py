"""Bounded acquisition from an operator-selected submission directory on Linux."""
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import re
import stat

import yaml
from jsonschema import ValidationError

from m1 import binding, contract

ART = contract.ROOT / "m1/artifact"
CONTRACT = "332d9da4beb719a7c4d655c7e5e5aa82b5e9c6a886153da863334c7ab35e5d69"
YAML_LIMIT = 128 * 1024
CONTEXT_LIMIT = 64 * 1024
TOTAL_LIMIT = 1024 * 1024


class GatewayError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def require(condition, code, message):
    if not condition:
        raise GatewayError(code, message)


class InputProblem(ValueError):
    """Fixed transport reason safe to retain in rejection evidence."""


def invalid(message):
    raise InputProblem(message)


def strict_json(raw):
    def pairs(items):
        result = dict(items)
        if len(result) != len(items):
            invalid("duplicate JSON key")
        return result

    value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)
    pending = [(value, 1)]
    count = 0
    while pending:
        item, depth = pending.pop()
        count += 1
        if count > 8192 or depth > 32:
            invalid("JSON complexity limit")
        if isinstance(item, float) and not math.isfinite(item):
            invalid("nonfinite JSON value")
        if isinstance(item, (list, dict)):
            children = item.values() if isinstance(item, dict) else item
            pending.extend((child, depth + 1) for child in children)
    return value


class PlainLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        keys = set()
        for key_node, _ in node.value:
            if key_node.tag != "tag:yaml.org,2002:str" or key_node.value in keys:
                invalid("unsupported or duplicate YAML key")
            keys.add(key_node.value)
        return super().construct_mapping(node, deep)


def check_yaml(raw, folder):
    depth = count = 0
    for event in yaml.parse(raw, Loader=yaml.SafeLoader):
        if getattr(event, "anchor", None) is not None or getattr(event, "tag", None) is not None:
            invalid("anchor, alias or explicit YAML tag")
        if isinstance(event, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
            depth += 1
        elif isinstance(event, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
            depth -= 1
        count += 1
        if count > 8192 or depth > 32:
            invalid("YAML complexity limit")
    # The pinned native loader opens UTF-8 text. Reject other encodings at the boundary.
    raw.decode("utf-8")
    value = yaml.load(raw, Loader=PlainLoader)
    if folder == "scenarios":
        ref = value.get("mission") if isinstance(value, dict) else None
        if not isinstance(ref, dict) or ref.get("path") != "../mission":
            invalid("scenario mission binding")


@contextmanager
def directory(path):
    path = Path(path)
    if ".." in path.parts:
        invalid("parent traversal")
    flags = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
    fd = os.open("/" if path.is_absolute() else ".", flags)
    try:
        for part in path.parts:
            if part == "/":
                continue
            next_fd = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        yield fd
    finally:
        os.close(fd)


def signature(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_ctime_ns, info.st_mtime_ns)


def acquire_file(parent, name, limit):
    # O_PATH inspects special entries without opening a device or waiting on a pipe.
    handle = os.open(name, os.O_PATH | os.O_NOFOLLOW, dir_fd=parent)
    try:
        before = os.fstat(handle)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_size > limit:
            invalid("file type, hard link or size limit")
        with open(f"/proc/self/fd/{handle}", "rb") as stream:
            raw = stream.read(limit + 1)
            after = os.fstat(stream.fileno())
        named = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if len(raw) != before.st_size or not signature(before) == signature(after) == signature(named):
            invalid("input changed during acquisition")
        return raw
    finally:
        os.close(handle)


def acquire(source, stage, index):
    count = 0
    try:
        with directory(source) as root:
            with os.scandir(root) as entries:
                names = set()
                for entry in entries:
                    if entry.name not in {"mission", "scenarios", "context.json"}:
                        invalid("unexpected submission entry")
                    names.add(entry.name)
            if names != {"mission", "scenarios", "context.json"}:
                invalid("incomplete submission")
            raw = acquire_file(root, "context.json", CONTEXT_LIMIT)
            context = strict_json(raw)
            binding.check_context(context, CONTRACT, ART)
            (stage / "context.json").write_bytes(raw)
            total = len(raw)
            allowed = json.loads((ART / "layout.json").read_bytes())["mission_files"]
            for folder in ("mission", "scenarios"):
                out = stage / "workspace" / folder
                out.mkdir(parents=True)
                fd = os.open(folder, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY, dir_fd=root)
                try:
                    with os.scandir(fd) as entries:
                        for entry in entries:
                            name = entry.name
                            count += 1
                            if count > 40 or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}\.yaml", name):
                                invalid("file count or filename")
                            if folder == "mission" and name not in allowed:
                                invalid("unknown mission filename")
                            raw = acquire_file(fd, name, min(YAML_LIMIT, TOTAL_LIMIT - total))
                            total += len(raw)
                            check_yaml(raw, folder)
                            (out / name).write_bytes(raw)
                finally:
                    os.close(fd)
        return binding.manifest(stage / "workspace", index, context, ART)
    except ValidationError:
        raise GatewayError("PREFLIGHT", "engineering context schema") from None
    except (ValueError, TypeError, OSError, yaml.YAMLError, RecursionError, OverflowError) as exc:
        # Never persist raw parser snippets, author-controlled paths or bytes.
        msg = str(exc) if isinstance(exc, InputProblem) else "invalid submission"
        raise GatewayError("PREFLIGHT", msg) from None
