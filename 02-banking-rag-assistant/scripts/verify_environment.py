
"""Verify the Banking RAG development environment."""

import os
import sys
import importlib
from importlib.metadata import version
from pathlib import Path

# Identify the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

failures = []


def check(name, condition):
    """Display and record a verification result."""
    if condition:
        print(f"[PASS] {name}")
    else:
        print(f"[FAIL] {name}")
        failures.append(name)


print("=" * 60)
print("BANKING RAG - ENVIRONMENT VERIFICATION")
print("=" * 60)

# 1. Verify Python and Conda environment
print("\n1. Python Environment")

check(
    "Python version is 3.12.10",
    sys.version_info[:3] == (3, 12, 10)
)

check(
    "Conda environment is banking-rag",
    os.getenv("CONDA_DEFAULT_ENV") == "banking-rag"
)

# 2. Verify required Python libraries
print("\n2. Required Python Libraries")

required_modules = [
    "openai",
    "azure.search.documents",
    "azure.storage.blob",
    "azure.identity",
    "azure.keyvault.secrets",
    "pymupdf",
    "langchain_text_splitters",
    "tiktoken",
    "numpy",
    "fastapi",
    "uvicorn",
    "pydantic",
    "pydantic_settings",
    "dotenv",
    "tenacity",
    "pytest",
    "httpx",
    "reportlab",
]

for module in required_modules:
    try:
        importlib.import_module(module)
        check(module, True)
    except Exception as error:
        check(module, False)
        print(f"       {error}")

# 3. Verify project directories
print("\n3. Project Directory Structure")

required_directories = [
    "app",
    "app/api",
    "app/core",
    "app/ingestion",
    "app/retrieval",
    "app/generation",
    "app/guardrails",
    "data/raw",
    "data/processed",
    "data/evaluation",
    "scripts",
    "evaluation",
    "tests",
    "docs",
]

for directory in required_directories:
    check(directory, (PROJECT_ROOT / directory).is_dir())

# 4. Verify configuration files
print("\n4. Configuration Files")

required_files = [
    ".gitignore",
    ".env.example",
    ".env",
    "requirements.txt",
    "requirements-lock.txt",
]

for filename in required_files:
    check(filename, (PROJECT_ROOT / filename).is_file())

# 5. Verify locked package versions
print("\n5. Dependency Version Synchronization")

lock_file = PROJECT_ROOT / "requirements-lock.txt"
locked_packages = 0

if lock_file.is_file():
    for line in lock_file.read_text().splitlines():
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if "==" not in line:
            check(f"Portable lock entry: {line}", False)
            continue

        package, expected = line.split("==", 1)
        locked_packages += 1

        try:
            installed = version(package)

            if installed != expected:
                check(
                    f"{package}: expected {expected}, "
                    f"installed {installed}",
                    False
                )

        except Exception as error:
            check(f"{package}: {error}", False)

    check("Dependency lock contains packages", locked_packages > 0)
    print(f"Total locked packages checked: {locked_packages}")

# 6. Display final verification result
print("\n" + "=" * 60)

if failures:
    print(f"VERIFICATION FAILED: {len(failures)} issue(s)")
    for failure in failures:
        print(f" - {failure}")
    sys.exit(1)

print("ALL ENVIRONMENT VERIFICATIONS PASSED")
print("=" * 60)
