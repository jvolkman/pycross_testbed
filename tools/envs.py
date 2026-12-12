"""PEP 508 marker environments matching rules_python 2.0.0 toolchains and _parity platforms.

Derived from aignas/rules_python_testbed (Apache 2.0), updated for rules_python 2.0.0's
MINOR_MAPPING patch versions so `python_full_version` matches what rules_pycross evaluates.
"""

# Exact patch versions resolved by rules_python 2.0.0's MINOR_MAPPING.
PYTHON_FULL_VERSIONS = {
    "3.10": "3.10.19",
    "3.11": "3.11.14",
    "3.12": "3.12.12",
    "3.13": "3.13.9",
    "3.14": "3.14.0",
}

_COMMON = {
    "implementation_name": "cpython",
    "platform_python_implementation": "CPython",
    # Unknown when cross-analyzing; rules_pycross leaves these empty as well.
    "platform_release": "",
    "platform_version": "",
}

PLATFORMS = {
    "linux_x86_64": {
        "os_name": "posix",
        "sys_platform": "linux",
        "platform_system": "Linux",
        "platform_machine": "x86_64",
    },
    "linux_aarch64": {
        "os_name": "posix",
        "sys_platform": "linux",
        "platform_system": "Linux",
        "platform_machine": "aarch64",
    },
    "osx_aarch64": {
        "os_name": "posix",
        "sys_platform": "darwin",
        "platform_system": "Darwin",
        "platform_machine": "arm64",
    },
    "windows_x86_64": {
        "os_name": "nt",
        "sys_platform": "win32",
        "platform_system": "Windows",
        "platform_machine": "AMD64",
    },
}


def full_python_version(py_version: str) -> str:
    """Resolve a minor version like '3.14' via PYTHON_FULL_VERSIONS, or return as-is."""
    return PYTHON_FULL_VERSIONS.get(py_version, py_version)


def marker_env(platform: str, py_version: str) -> dict[str, str]:
    """Return the PEP 508 marker environment dict for `(platform, py_version)`."""
    full_ver = full_python_version(py_version)
    major, minor, *_ = full_ver.split(".")
    return (
        _COMMON
        | PLATFORMS[platform]
        | {
            "python_version": f"{major}.{minor}",
            "python_full_version": full_ver,
            "implementation_version": full_ver,
        }
    )
