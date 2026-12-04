"""Canonical environment identity for protected Tier 1 execution."""

import platform
import plistlib
import re
import sys
from hashlib import file_digest
from importlib.metadata import version
from os import fsdecode
from pathlib import Path

import numpy as np
from numpy._core import _multiarray_umath

from .config import canonical_sha256

# v2 adds the interpreter build identity (audit LOW-A). Version 1 pins are invalid.
POLICY = "fusionmind-verification-v2"

_PYTHON_LIBRARY = re.compile(
    r"(lib)?python3(\.?\d+)?[a-z]*\.(dll|dylib|so(\.\d+)*)", re.IGNORECASE
)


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


def _sha256(path):
    with Path(path).open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _file_identity(path):
    """Content identity of a binary, keyed by file name so relocation keeps the pin."""
    resolved = Path(path).resolve()
    if not resolved.is_file():
        raise ValueError(f"cannot identify the Python interpreter build: {path}")
    return {"name": resolved.name, "sha256": _sha256(resolved)}


def is_python_library(path):
    """Whether a loaded image is a shared CPython runtime on any supported layout."""
    path = Path(path)
    if path.name == "Python" and any(
        part.endswith("Python.framework") for part in path.parts
    ):
        return True  # macOS framework build: Python.framework/Versions/3.x/Python
    return _PYTHON_LIBRARY.fullmatch(path.name) is not None


def _python_executable_path():
    # The base executable can be a launcher for a separate framework executable.
    return Path(getattr(sys, "_base_executable", None) or sys.executable)


def _process_executable_path():
    """Return the resolved main executable on Darwin, independently of argv."""
    if platform.system() != "Darwin":
        return None

    import ctypes

    dyld = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
    get_path = dyld._NSGetExecutablePath
    get_path.argtypes = [ctypes.POINTER(ctypes.c_char), ctypes.POINTER(ctypes.c_uint32)]
    get_path.restype = ctypes.c_int
    buffer = ctypes.create_string_buffer(1024)
    size = ctypes.c_uint32(len(buffer))
    status = get_path(buffer, ctypes.byref(size))
    if status != 0 and size.value > len(buffer):
        buffer = ctypes.create_string_buffer(size.value)
        status = get_path(buffer, ctypes.byref(size))
    if status != 0:
        raise ValueError("cannot identify the Darwin process executable")
    path = Path(fsdecode(buffer.value))
    if not path.is_absolute() or not (resolved := path.resolve()).is_file():
        raise ValueError(f"cannot identify the Darwin process executable: {path}")
    return resolved


def _loaded_images():
    system = platform.system()
    if system == "Darwin":
        import ctypes

        dyld = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
        dyld._dyld_image_count.restype = ctypes.c_uint32
        dyld._dyld_get_image_name.argtypes = [ctypes.c_uint32]
        dyld._dyld_get_image_name.restype = ctypes.c_char_p
        return [
            dyld._dyld_get_image_name(index).decode()
            for index in range(dyld._dyld_image_count())
        ]
    if system == "Windows":
        import ctypes
        from ctypes import wintypes

        handle = getattr(sys, "dllhandle", None)
        if not handle:
            return []
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.GetModuleFileNameW.argtypes = [
            wintypes.HMODULE,
            wintypes.LPWSTR,
            wintypes.DWORD,
        ]
        kernel32.GetModuleFileNameW.restype = wintypes.DWORD
        buffer = ctypes.create_unicode_buffer(32768)
        length = kernel32.GetModuleFileNameW(handle, buffer, len(buffer))
        if not length or length >= len(buffer):
            raise ValueError("cannot identify the loaded Python DLL")
        return [buffer.value]
    if system == "Linux":
        maps = Path("/proc/self/maps").read_text(encoding="utf-8").splitlines()
        return [fields[5] for line in maps if len(fields := line.split(None, 5)) == 6]
    raise ValueError(f"unsupported platform for runtime verification: {system}")


def _loaded_python_libraries(process_executable):
    """Shared CPython runtimes mapped into this process; empty for a static build."""
    paths = {
        Path(image).resolve() for image in _loaded_images() if Path(image).is_absolute()
    }
    return sorted(
        path for path in paths if path != process_executable and is_python_library(path)
    )


def interpreter_identity():
    """The interpreter that executes protected work, including any shared libpython."""
    base_executable = _python_executable_path().resolve()
    executable = _file_identity(base_executable)
    process_executable = _process_executable_path()
    libraries = {}
    for path in _loaded_python_libraries(process_executable):
        identity = _file_identity(path)
        if (
            libraries.setdefault(identity["name"], identity["sha256"])
            != identity["sha256"]
        ):
            raise ValueError("two different Python runtimes share one library name")
    identity = {
        "python_sys_version": sys.version,
        "python_build": list(platform.python_build()),
        "python_compiler": platform.python_compiler(),
        "python_executable": executable,
        "python_libraries": dict(sorted(libraries.items())),
    }
    if process_executable is not None and process_executable != base_executable:
        process_identity = _file_identity(process_executable)
        if process_identity["sha256"] != executable["sha256"]:
            identity["python_process_executable"] = process_identity
    return identity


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
                libraries[path.relative_to(package.parent).as_posix()] = _sha256(path)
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
        "policy": POLICY,
        "os_family": system,
        "os_release": platform.release(),
        "os_build": platform.version(),
        "os_product_release": product_release() if product_release else "",
        "os_product_build": _os_product_build(system),
        "libc": list(platform.libc_ver()),
        "cpu_architecture": platform.machine().lower(),
        "python_implementation": sys.implementation.name,
        "python_version": platform.python_version(),
        **interpreter_identity(),
        "numpy_version": np.__version__,
        "pandas_version": version("pandas"),
        "numpy_build_sha256": canonical_sha256(
            {
                "native_libraries": libraries,
                "simd_features": _multiarray_umath.__cpu_features__,
            }
        ),
    }
