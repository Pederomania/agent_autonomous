<<<<<<< HEAD
"""Skills: reusable agent capabilities."""

import subprocess
from typing import Callable


SKILLS = {}
SKILL_DESCRIPTIONS = {}


def skill(name, description=""):
    def decorator(func):
=======
"""Skills: Reusable agent capabilities."""

import os
import subprocess
from typing import Any, Callable


# Skill registry
SKILLS: dict[str, Callable] = {}
SKILL_DESCRIPTIONS: dict[str, str] = {}


def skill(name: str, description: str = ""):
    """Decorator to register a skill."""
    def decorator(func: Callable):
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        SKILLS[name] = func
        SKILL_DESCRIPTIONS[name] = description or func.__doc__ or ""
        return func
    return decorator


<<<<<<< HEAD
def get_skill(name): return SKILLS.get(name)
def list_skills(): return SKILL_DESCRIPTIONS.copy()


@skill("debug", "Debug and fix code errors")
def debug_code(error_msg, file=None):
    return f"Analizando: {error_msg}"


@skill("test", "Run tests")
def run_tests(pattern="test*.py"):
    result = subprocess.run(["python", "-m", "pytest", "-v", pattern], capture_output=True, text=True)
=======
def get_skill(name: str) -> Callable | None:
    """Get skill function."""
    return SKILLS.get(name)


def list_skills() -> dict[str, str]:
    """List all skills."""
    return SKILL_DESCRIPTIONS.copy()


# ============ CODE SKILLS ============

@skill("debug", "Debug and fix code errors")
def debug_code(error_msg: str, file: str = None) -> str:
    """Analyze error and suggest fix."""
    # TODO: Use LLM to analyze
    return f"Analyzing: {error_msg}"


@skill("test", "Run tests")
def run_tests(pattern: str = "test*.py") -> str:
    """Run tests."""
    result = subprocess.run(
        ["python", "-m", "pytest", "-v", pattern],
        capture_output=True,
        text=True
    )
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    return result.stdout or result.stderr


@skill("lint", "Run linter")
<<<<<<< HEAD
def run_linter(path="."):
    for tool in ["ruff", "flake8", "pylint"]:
        result = subprocess.run([tool, path], capture_output=True, text=True)
=======
def run_linter(path: str = ".") -> str:
    """Run linter."""
    for tool in ["ruff", "flake8", "pylint"]:
        result = subprocess.run(
            [tool, path],
            capture_output=True,
            text=True
        )
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        if result.returncode == 0 or "not found" not in result.stderr:
            return result.stdout or result.stderr
    return "[Error] No linter found"


@skill("format", "Format code")
<<<<<<< HEAD
def format_code(path="."):
    result = subprocess.run(["ruff", "check", "--select=I", "--fix", path], capture_output=True, text=True)
    return result.stdout or "[OK]"


@skill("git_commit", "Git commit with message")
def git_commit(message, files="."):
    subprocess.run(["git", "add", files], capture_output=True)
    result = subprocess.run(["git", "commit", "-m", message], capture_output=True, text=True)
=======
def format_code(path: str = ".") -> str:
    """Format code."""
    result = subprocess.run(
        ["ruff", "check", "--select=I", "--fix", path],
        capture_output=True,
        text=True
    )
    return result.stdout or "[OK]"


# ============ GIT SKILLS ============

@skill("git_commit", "Git commit with message")
def git_commit(message: str, files: str = ".") -> str:
    """Git add and commit."""
    subprocess.run(["git", "add", files], capture_output=True)
    result = subprocess.run(
        ["git", "commit", "-m", message],
        capture_output=True,
        text=True
    )
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    return result.stdout or result.stderr


@skill("git_push", "Git push")
<<<<<<< HEAD
def git_push(remote="origin", branch="main"):
    result = subprocess.run(["git", "push", remote, branch], capture_output=True, text=True)
=======
def git_push(remote: str = "origin", branch: str = "main") -> str:
    """Git push."""
    result = subprocess.run(
        ["git", "push", remote, branch],
        capture_output=True,
        text=True
    )
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    return result.stdout or result.stderr


@skill("git_status", "Git status")
<<<<<<< HEAD
def git_status():
    result = subprocess.run(["git", "status", "--short"], capture_output=True, text=True)
    return result.stdout or "Clean"


@skill("init", "Initialize project")
def init_project(name, template="default"):
    return f"[OK] Proyecto {name} creado"


@skill("deps", "Install dependencies")
def install_deps():
    for cmd in ["pip install -r requirements.txt", "uv sync"]:
        result = subprocess.run(cmd, shell=True, capture_output=True)
        if result.returncode == 0:
            return "[OK] Dependencias instaladas"
    return "[Error] No se encontró package manager"


@skill("build", "Build project")
def build_project():
    for cmd in ["python -m build", "uv build"]:
        result = subprocess.run(cmd, shell=True, capture_output=True)
        if result.returncode == 0:
            return "[OK] Build completado"
    return "[Error] Build falló"


@skill("crawl", "Crawl website")
def crawl(url, limit=10):
=======
def git_status() -> str:
    """Git status."""
    result = subprocess.run(
        ["git", "status", "--short"],
        capture_output=True,
        text=True
    )
    return result.stdout or "Clean"


# ============ FILE SKILLS ============

@skill("read_json", "Read and parse JSON")
def read_json(path: str) -> str:
    """Read JSON file."""
    import json
    with open(path) as f:
        return json.dumps(json.load(f), indent=2)


@skill("write_json", "Write JSON")
def write_json(path: str, data: Any) -> str:
    """Write JSON file."""
    import json
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return f"[OK] {path}"


@skill("find_files", "Find files by pattern")
def find_files(pattern: str, path: str = ".") -> str:
    """Find files."""
    from pathlib import Path
    matches = list(Path(path).rglob(pattern))
    return "\n".join([str(m) for m in matches])


# ============ PROJECT SKILLS ============

@skill("init", "Initialize project")
def init_project(name: str, template: str = "default") -> str:
    """Initialize project."""
    # TODO: Use templates
    return f"[OK] Project {name} created"


@skill("deps", "Install dependencies")
def install_deps() -> str:
    """Install dependencies."""
    for cmd in ["pip install -r requirements.txt", "uv sync"]:
        result = subprocess.run(cmd, shell=True, capture_output=True)
        if result.returncode == 0:
            return "[OK] Dependencies installed"
    return "[Error] No package manager found"


@skill("build", "Build project")
def build_project() -> str:
    """Build project."""
    for cmd in ["python -m build", "uv build"]:
        result = subprocess.run(cmd, shell=True, capture_output=True)
        if result.returncode == 0:
            return "[OK] Built"
    return "[Error] Build failed"


# ============ WEB SKILLS ============

@skill("crawl", "Crawl website")
def crawl(url: str, limit: int = 10) -> str:
    """Crawl website."""
    # Simple crawler
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    import requests
    try:
        r = requests.get(url, timeout=10)
        return r.text[:2000]
    except Exception as e:
        return f"[Error] {e}"


@skill("api", "Call API")
<<<<<<< HEAD
def call_api(url, method="GET", data=None):
=======
def call_api(url: str, method: str = "GET", data: dict = None) -> str:
    """Call API."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    import requests
    try:
        r = requests.request(method, url, json=data, timeout=10)
        return r.text[:1000]
    except Exception as e:
        return f"[Error] {e}"