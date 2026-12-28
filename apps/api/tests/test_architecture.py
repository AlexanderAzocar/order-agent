import ast
import sys
from pathlib import Path

import pytest

import order_agent

PACKAGE = Path(order_agent.__file__).parent

# What each layer may import, besides Python itself.
ALLOWED = {
    "domain": ("order_agent.domain",),
    "application": ("order_agent.domain", "order_agent.application", "argon2"),
}


def imports(file: Path) -> list[str]:
    names = []
    for node in ast.walk(ast.parse(file.read_text())):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, f"{file.name}: use the full path of the module"
            names += [f"{node.module}.{alias.name}" for alias in node.names]
    return names


@pytest.mark.parametrize("layer", ALLOWED)
def test_the_inside_does_not_know_the_outside(layer: str) -> None:
    files = [file for file in (PACKAGE / layer).rglob("*.py") if file.read_text()]
    assert files

    forbidden = [
        f"{file.relative_to(PACKAGE)} imports {name}"
        for file in files
        for name in imports(file)
        if name.split(".")[0] not in sys.stdlib_module_names
        and not f"{name}.".startswith(
            tuple(f"{allowed}." for allowed in ALLOWED[layer])
        )
    ]

    assert forbidden == []
