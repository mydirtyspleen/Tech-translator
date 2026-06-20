"""
ATOM_PLATFORM Python AST parser.

Implements IParser for Python source files using the stdlib `ast` module.

Extracts:
- imports (import X, from X import Y)
- class definitions with bases, decorators, methods, attributes
- function/async function definitions with decorators, args, return types
- top-level assignments
- function call targets (approximated from AST)
- cyclomatic complexity (simplified)
- docstrings
"""

from __future__ import annotations

import ast
import logging
import textwrap
from pathlib import Path
from typing import Optional

from atom_platform.core.contracts.interfaces import IParser
from atom_platform.core.shared.models import (
    ASTMetadata,
    ClassDef,
    FunctionDef,
    ImportRef,
    Language,
)

logger = logging.getLogger("atom.scanner.python_ast")


class PythonASTParser(IParser):
    """Full Python AST parser powered by the stdlib `ast` module."""

    @property
    def supported_language(self) -> Language:
        return Language.PYTHON

    def parse(self, file_path: str, source: str) -> ASTMetadata:
        meta = ASTMetadata(
            file_path=file_path,
            language=Language.PYTHON,
            line_count=source.count("\n") + 1,
        )
        import hashlib
        meta.raw_source_hash = hashlib.md5(source.encode()).hexdigest()

        try:
            tree = ast.parse(source, filename=file_path)
        except SyntaxError as exc:
            msg = f"SyntaxError at line {exc.lineno}: {exc.msg}"
            logger.warning("Parse failed for %s — %s", file_path, msg)
            meta.parse_errors.append(msg)
            return meta

        extractor = _ASTExtractor(file_path)
        extractor.visit(tree)

        meta.imports = extractor.imports
        meta.classes = extractor.classes
        meta.functions = extractor.functions
        meta.assignments = extractor.assignments
        meta.decorators = extractor.top_decorators

        return meta


class _ASTExtractor(ast.NodeVisitor):
    """Internal visitor that walks the AST and populates extraction results."""

    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
        self.imports: list[ImportRef] = []
        self.classes: list[ClassDef] = []
        self.functions: list[FunctionDef] = []
        self.assignments: list[str] = []
        self.top_decorators: list[str] = []
        self._current_class: Optional[str] = None

    # ---- IMPORTS --------------------------------------------------------

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.imports.append(
                ImportRef(
                    module=alias.name,
                    names=[],
                    alias=alias.asname,
                    is_from=False,
                    line=node.lineno,
                )
            )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        module = node.module or ""
        names = [alias.name for alias in node.names]
        self.imports.append(
            ImportRef(
                module=module,
                names=names,
                alias=None,
                is_from=True,
                line=node.lineno,
            )
        )
        self.generic_visit(node)

    # ---- CLASSES --------------------------------------------------------

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        bases = [_unparse_expr(b) for b in node.bases]
        decorators = [_unparse_expr(d) for d in node.decorator_list]
        methods: list[str] = []
        attributes: list[str] = []
        is_dataclass = "dataclass" in decorators
        is_abstract = any("ABC" in b or "Abstract" in b for b in bases)

        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.append(item.name)
            elif isinstance(item, ast.Assign):
                for t in item.targets:
                    if isinstance(t, ast.Name):
                        attributes.append(t.id)
            elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                attributes.append(item.target.id)

        docstring: Optional[str] = ast.get_docstring(node)

        cls_def = ClassDef(
            name=node.name,
            bases=bases,
            decorators=decorators,
            methods=methods,
            attributes=attributes,
            is_dataclass=is_dataclass,
            is_abstract=is_abstract,
            line=node.lineno,
            docstring=docstring,
        )
        self.classes.append(cls_def)

        prev = self._current_class
        self._current_class = node.name
        self.generic_visit(node)
        self._current_class = prev

    # ---- FUNCTIONS ------------------------------------------------------

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._process_function(node, is_async=False)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._process_function(node, is_async=True)

    def _process_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        is_async: bool,
    ) -> None:
        decorators = [_unparse_expr(d) for d in node.decorator_list]
        args = [a.arg for a in node.args.args]
        return_ann: Optional[str] = None
        if node.returns:
            return_ann = _unparse_expr(node.returns)

        calls = _extract_calls(node)
        complexity = _cyclomatic_complexity(node)
        docstring: Optional[str] = ast.get_docstring(node)

        is_method = self._current_class is not None

        func_def = FunctionDef(
            name=node.name,
            is_async=is_async,
            is_method=is_method,
            decorators=decorators,
            args=args,
            return_annotation=return_ann,
            calls=calls,
            line=node.lineno,
            docstring=docstring,
            complexity=complexity,
        )
        self.functions.append(func_def)

        if not is_method:
            for dec in decorators:
                if dec not in self.top_decorators:
                    self.top_decorators.append(dec)

        self.generic_visit(node)

    # ---- ASSIGNMENTS ----------------------------------------------------

    def visit_Assign(self, node: ast.Assign) -> None:
        if self._current_class is None:
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.assignments.append(target.id)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if self._current_class is None and isinstance(node.target, ast.Name):
            self.assignments.append(node.target.id)
        self.generic_visit(node)


def _unparse_expr(node: ast.expr) -> str:
    """Safely unparse an expression node to a string."""
    try:
        return ast.unparse(node)
    except Exception:
        return repr(node)


def _extract_calls(func_node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Extract function/method call targets within a function body."""
    calls: list[str] = []
    for node in ast.walk(func_node):
        if isinstance(node, ast.Call):
            target = _unparse_expr(node.func)
            if target and target not in calls:
                calls.append(target)
    return calls[:64]


def _cyclomatic_complexity(func_node: ast.AST) -> int:
    """
    Compute simplified cyclomatic complexity:
    1 + number of branching nodes (if, for, while, except, with, assert, ternary).
    """
    branch_nodes = (
        ast.If, ast.For, ast.While, ast.ExceptHandler,
        ast.With, ast.Assert, ast.IfExp, ast.Match,
    )
    return 1 + sum(1 for n in ast.walk(func_node) if isinstance(n, branch_nodes))
