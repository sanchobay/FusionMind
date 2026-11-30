"""Canonical environment identity for protected Tier 1 execution."""

import platform
import plistlib
import sys
from hashlib import file_digest
from importlib.metadata import version
from pathlib import Path

import numpy as np
from numpy._core import _multiarray_umath

from .config import canonical_sha256


def _os_product_build(system):
    if system == "Darwin":
        with Path("/System/Library/CoreServices/SystemVersion.plist").open(
            "rb"
        ) as stream:
            return plistlib.load(stream)["ProductBuildVersion"]
    if system == "Windows":
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion",
            access=winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
        ) as key:
            return f"{winreg.QueryValueEx(key, 'CurrentBuildNumber')[0]}.{winreg.QueryValueEx(key, 'UBR')[0]}"
    return ""


def verification_environment():
    """Fingerprint the running numerical environment independently of install paths."""
    package = Path(np.__file__).resolve().parent
    libraries = {}
    for directory in (package, package.with_name("numpy.libs")):
        for path in directory.rglob("*"):
            if path.is_file() and (
                path.suffix.lower() in {".dylib", ".dll", ".pyd"}
                or ".so" in path.suffixes
            ):
                with path.open("rb") as stream:
                    libraries[path.relative_to(package.parent).as_posix()] = (
                        file_digest(stream, "sha256").hexdigest()
                    )
    core = Path(_multiarray_umath.__file__).resolve()
    if core.relative_to(package.parent).as_posix() not in libraries:
        raise ValueError("cannot identify the loaded NumPy native build")
    system = platform.system()
    product_release = {
        "Darwin": lambda: platform.mac_ver()[0],
        "Windows": lambda: platform.win32_ver()[1],
        "Linux": lambda: platform.freedesktop_os_release().get("VERSION_ID", ""),
    }.get(system)
    return {
        "policy": "fusionmind-verification-v1",
        "os_family": system,
        "os_release": platform.release(),
        "os_build": platform.version(),
        "os_product_release": product_release() if product_release else "",
        "os_product_build": _os_product_build(system),
        "libc": list(platform.libc_ver()),
        "cpu_architecture": platform.machine().lower(),
        "python_implementation": sys.implementation.name,
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "pandas_version": version("pandas"),
        "numpy_build_sha256": canonical_sha256(
            {
                "native_libraries": libraries,
                "simd_features": _multiarray_umath.__cpu_features__,
            }
        ),
    }
