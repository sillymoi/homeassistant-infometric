"""Test helpers that load integration modules without Home Assistant."""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "infometric"


def load_component_modules(*module_names: str) -> dict[str, types.ModuleType]:
    """Load selected files from the integration as a lightweight package."""
    package_name = "infometric"
    if package_name not in sys.modules:
        package = types.ModuleType(package_name)
        package.__path__ = [str(COMPONENT)]  # type: ignore[attr-defined]
        sys.modules[package_name] = package

    loaded: dict[str, types.ModuleType] = {}
    for name in module_names:
        full_name = f"{package_name}.{name}"
        if full_name in sys.modules:
            loaded[name] = sys.modules[full_name]
            continue
        path = COMPONENT / f"{name}.py"
        spec = importlib.util.spec_from_file_location(full_name, path)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[full_name] = module
        spec.loader.exec_module(module)
        loaded[name] = module
        setattr(sys.modules[package_name], name, module)
    return loaded
