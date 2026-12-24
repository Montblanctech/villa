"""The structure-tensor tools must be able to print to a non-UTF-8 stdout.

On Windows, Python encodes a redirected or piped stdout (``vesuvius.compute_st ... --verbose > st.log``,
``... --help | more``, a scheduler capturing output) with the ANSI code page, cp1252. A character it
does not have raises UnicodeEncodeError and ends the run.
"""
from __future__ import annotations

import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

import vesuvius.structure_tensor as structure_tensor

PACKAGE = Path(structure_tensor.__file__).parent


def _docstrings(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                yield body[0].value


@pytest.mark.parametrize("module", ["create_st", "compute_vf"])
def test_help_prints_to_a_cp1252_stdout(module):
    env = dict(os.environ, PYTHONIOENCODING="cp1252")
    result = subprocess.run(
        [sys.executable, "-m", f"vesuvius.structure_tensor.{module}", "--help"],
        env=env, capture_output=True,
    )
    assert result.returncode == 0, result.stderr.decode("cp1252", "replace")[-500:]


def test_messages_are_encodable_as_cp1252():
    """Every string the tools can print (help, progress, summaries), docstrings aside."""
    offenders = []
    for path in sorted(PACKAGE.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        skip = {id(node) for node in _docstrings(tree)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
                try:
                    node.value.encode("cp1252")
                except UnicodeEncodeError:
                    offenders.append(f"{path.name}:{node.lineno}: {node.value!r}")
    assert not offenders, "not printable on a cp1252 stdout:\n" + "\n".join(offenders)
