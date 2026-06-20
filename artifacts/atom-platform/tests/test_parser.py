"""
Unit tests for the Python AST parser.
Tests import extraction, class parsing, function parsing, async detection,
decorator extraction, call extraction, and complexity computation.
"""

from __future__ import annotations

import pytest

from atom_platform.core.shared.models import Language
from atom_platform.scanners.python_ast import PythonASTParser


@pytest.fixture
def parser() -> PythonASTParser:
    return PythonASTParser()


SAMPLE_MODULE = """\
import os
import sys
from pathlib import Path
from typing import Optional, List

GLOBAL_VAR = 42


class BaseService:
    pass


class MyService(BaseService):
    \"\"\"A sample service class.\"\"\"

    state: dict = {}

    def __init__(self, name: str) -> None:
        self.name = name

    async def fetch(self, url: str) -> Optional[str]:
        \"\"\"Async fetch.\"\"\"
        result = requests.get(url)
        return result.text

    @staticmethod
    def validate(data: dict) -> bool:
        return bool(data)


def standalone_func(x: int, y: int) -> int:
    if x > 0:
        for i in range(y):
            pass
    return x + y


async def async_top_level() -> None:
    pass
"""


def test_imports_plain(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", "import os\nimport sys\n")
    assert len(meta.imports) == 2
    modules = [i.module for i in meta.imports]
    assert "os" in modules
    assert "sys" in modules
    for imp in meta.imports:
        assert not imp.is_from


def test_imports_from(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", "from pathlib import Path\nfrom typing import Optional, List\n")
    assert len(meta.imports) == 2
    assert all(i.is_from for i in meta.imports)
    path_imp = next(i for i in meta.imports if i.module == "pathlib")
    assert "Path" in path_imp.names


def test_class_extraction(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    class_names = [c.name for c in meta.classes]
    assert "BaseService" in class_names
    assert "MyService" in class_names


def test_class_bases(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    my_svc = next(c for c in meta.classes if c.name == "MyService")
    assert "BaseService" in my_svc.bases


def test_class_methods(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    my_svc = next(c for c in meta.classes if c.name == "MyService")
    assert "__init__" in my_svc.methods
    assert "fetch" in my_svc.methods
    assert "validate" in my_svc.methods


def test_class_docstring(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    my_svc = next(c for c in meta.classes if c.name == "MyService")
    assert my_svc.docstring is not None
    assert "service" in my_svc.docstring.lower()


def test_function_extraction(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    func_names = [f.name for f in meta.functions]
    assert "standalone_func" in func_names


def test_async_function_detection(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    async_funcs = [f for f in meta.functions if f.is_async]
    async_names = [f.name for f in async_funcs]
    assert "fetch" in async_names
    assert "async_top_level" in async_names


def test_function_return_annotation(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    standalone = next(f for f in meta.functions if f.name == "standalone_func")
    assert standalone.return_annotation == "int"


def test_function_args(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    standalone = next(f for f in meta.functions if f.name == "standalone_func")
    assert "x" in standalone.args
    assert "y" in standalone.args


def test_complexity_computation(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    standalone = next(f for f in meta.functions if f.name == "standalone_func")
    assert standalone.complexity >= 3


def test_assignments(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    assert "GLOBAL_VAR" in meta.assignments


def test_line_count(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", SAMPLE_MODULE)
    assert meta.line_count == SAMPLE_MODULE.count("\n") + 1


def test_syntax_error_handled(parser: PythonASTParser) -> None:
    broken = "def foo(\n    # broken\n"
    meta = parser.parse("broken.py", broken)
    assert len(meta.parse_errors) >= 1
    assert meta.language == Language.PYTHON


def test_source_hash_set(parser: PythonASTParser) -> None:
    meta = parser.parse("test.py", "x = 1\n")
    assert len(meta.raw_source_hash) == 32


def test_decorator_extraction(parser: PythonASTParser) -> None:
    src = """\
from functools import lru_cache

@lru_cache(maxsize=128)
def expensive(n: int) -> int:
    return n * n
"""
    meta = parser.parse("test.py", src)
    assert any(f.name == "expensive" for f in meta.functions)
    expensive = next(f for f in meta.functions if f.name == "expensive")
    assert any("lru_cache" in d for d in expensive.decorators)


def test_static_method_decorator(parser: PythonASTParser) -> None:
    src = """\
class Foo:
    @staticmethod
    def bar() -> None:
        pass

    @classmethod
    def baz(cls) -> None:
        pass
"""
    meta = parser.parse("test.py", src)
    foo = next(c for c in meta.classes if c.name == "Foo")
    assert "bar" in foo.methods
    assert "baz" in foo.methods
