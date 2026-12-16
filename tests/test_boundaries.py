"""Architecture boundary tests enforcing package isolation rules."""

from __future__ import annotations

import ast
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"

FORBIDDEN_EVERYWHERE = frozenset({"foumar_lab"})

# Map package prefix -> forbidden imported package prefixes.
BOUNDARY_RULES: dict[str, tuple[str, ...]] = {
    "foumar_core": ("foumar_mcp", "foumar_providers"),
    "foumar_core.schemas": (
        "foumar_core.storage",
        "foumar_core.graders",
        "foumar_core.cli",
    ),
    "foumar_core.storage": ("foumar_core.graders",),
    "foumar_core.graders": ("foumar_core.storage",),
    "foumar_mcp": ("foumar_providers",),
    "foumar_providers": ("foumar_mcp",),
}


def _module_name(py_file: Path, root: Path) -> str:
    rel = py_file.relative_to(root).with_suffix("")
    parts = list(rel.parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _iter_imports(py_file: Path) -> list[tuple[int, str]]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    imports: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append((node.lineno, node.module))
    return imports


def _matches_prefix(target: str, prefix: str) -> bool:
    return target == prefix or target.startswith(prefix + ".")


def find_boundary_violations(src_root: Path) -> list[str]:
    """Return human-readable architecture boundary violations under src_root."""
    violations: list[str] = []
    if not src_root.exists():
        return violations

    for py_file in sorted(src_root.rglob("*.py")):
        mod = _module_name(py_file, src_root)
        rel_path = py_file.relative_to(src_root)
        for lineno, imported in _iter_imports(py_file):
            for banned in FORBIDDEN_EVERYWHERE:
                if _matches_prefix(imported, banned):
                    violations.append(
                        f"{rel_path}:{lineno}: forbidden import '{imported}'"
                    )
            for owner_prefix, banned_prefixes in BOUNDARY_RULES.items():
                if _matches_prefix(mod, owner_prefix):
                    for banned in banned_prefixes:
                        if _matches_prefix(imported, banned):
                            violations.append(
                                f"{rel_path}:{lineno}: '{mod}' must not import '{imported}'"
                            )
    return violations


def test_src_respects_architecture_boundaries() -> None:
    violations = find_boundary_violations(SRC_ROOT)
    assert violations == [], "Architecture boundary violations:\n" + "\n".join(violations)


def test_boundary_checker_rejects_foumar_lab_and_cross_layer_imports(tmp_path: Path) -> None:
    bad_files = {
        "foumar_core/bad_private.py": "import foumar_lab\n",
        "foumar_core/bad_private_from.py": "from foumar_lab.models import tuned\n",
        "foumar_core/bad_mcp.py": "import foumar_mcp.server\n",
        "foumar_core/schemas/bad_io.py": "from foumar_core.storage import local\n",
        "foumar_core/graders/bad_storage.py": "import foumar_core.storage\n",
        "foumar_mcp/bad_provider.py": "import foumar_providers\n",
    }
    for rel, content in bad_files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    violations = find_boundary_violations(tmp_path)
    assert len(violations) == len(bad_files)
    assert any("foumar_lab" in v for v in violations)
    assert any("foumar_mcp" in v for v in violations)
    assert any("foumar_core.storage" in v for v in violations)
    assert any("foumar_providers" in v for v in violations)
