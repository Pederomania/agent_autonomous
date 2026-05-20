"""Tools registry with built-in tools."""

import os
import re
import subprocess
from pathlib import Path
from typing import Any, Callable

<<<<<<< HEAD
TOOLS = {}
SCHEMAS = []

def tool(name, description, params=None):
    def decorator(func):
        TOOLS[name] = func
        SCHEMAS.append({"name": name, "description": description, "parameters": params or {}})
        return func
    return decorator

def execute_tool(name, args):
    func = TOOLS.get(name)
    if not func:
        if name in ("bash", "cmd", "run"):
            return exec_shell(args.get("command", ""))
        return f"Unknown tool: {name}"
    schema = next((s for s in SCHEMAS if s["name"] == name), {})
    params = schema.get("parameters", {})
    valid_args = {k: v for k, v in args.items() if k in params}
    return func(**valid_args)

def get_tool_schemas():
    return SCHEMAS.copy()

@tool("shell", "Execute shell command", {"command": "string"})
def exec_shell(command, timeout=30):
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
=======

# Tool registry
TOOLS: dict[str, Callable] = {}
SCHEMAS: list[dict] = []


def tool(name: str, description: str, params: dict = None):
    """Decorator to register a tool."""
    def decorator(func: Callable):
        TOOLS[name] = func
        SCHEMAS.append({
            "name": name,
            "description": description,
            "parameters": params or {}
        })
        return func
    return decorator


def execute_tool(name: str, args: dict) -> Any:
    """Execute a tool by name with arguments."""
    func = TOOLS.get(name)
    if not func:
        # Fallback to shell
        if name in ("bash", "cmd", "run"):
            return exec_shell(args.get("command", ""))
        return f"Unknown tool: {name}"
    
    # Validate args against schema
    schema = next((s for s in SCHEMAS if s["name"] == name), {})
    params = schema.get("parameters", {})
    
    # Filter valid args
    valid_args = {k: v for k, v in args.items() if k in params}
    
    return func(**valid_args)


def get_tool(name: str) -> Callable | None:
    """Get tool function."""
    return TOOLS.get(name)


def get_all_tools() -> dict[str, Callable]:
    """Get all tools."""
    return TOOLS.copy()


def get_tool_schemas() -> list[dict]:
    """Get tool schemas for LLM."""
    return SCHEMAS.copy()


# ============ BUILT-IN TOOLS ============

@tool("shell", "Execute shell command", {"command": "string"})
def exec_shell(command: str, timeout: int = 30) -> str:
    """Execute shell command and return output."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=os.getcwd()
        )
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        output = result.stdout or result.stderr or ""
        if result.returncode != 0:
            return f"[Error {result.returncode}] {output}"
        return output or "[OK]"
<<<<<<< HEAD
    except Exception as e:
        return f"[Error] {e}"

@tool("read", "Read file contents", {"path": "string"})
def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"[Error] {e}"

@tool("write", "Write content to file", {"path": "string", "content": "string"})
def write_file(path, content):
=======
    except subprocess.TimeoutExpired:
        return f"[Error] Timeout after {timeout}s"
    except Exception as e:
        return f"[Error] {e}"


@tool("read", "Read file contents", {"path": "string"})
def read_file(path: str) -> str:
    """Read file and return contents."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"[Error] File not found: {path}"
    except Exception as e:
        return f"[Error] {e}"


@tool("write", "Write content to file", {"path": "string", "content": "string"})
def write_file(path: str, content: str) -> str:
    """Write content to file."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"[OK] Written {len(content)} bytes to {path}"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("append", "Append content to file", {"path": "string", "content": "string"})
def append_file(path, content):
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(content)
        return f"[OK] Appended {len(content)} bytes"
    except Exception as e:
        return f"[Error] {e}"

@tool("ls", "List directory contents", {"path": "string", "pattern": "string"})
def list_dir(path=".", pattern="*"):
=======

@tool("append", "Append content to file", {"path": "string", "content": "string"})
def append_file(path: str, content: str) -> str:
    """Append content to file."""
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(content)
        return f"[OK] Appended {len(content)} bytes to {path}"
    except Exception as e:
        return f"[Error] {e}"


@tool("ls", "List directory contents", {"path": "string", "pattern": "string"})
def list_dir(path: str = ".", pattern: str = "*") -> str:
    """List files in directory."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        p = Path(path)
        if not p.exists():
            return f"[Error] Path not found: {path}"
<<<<<<< HEAD
        if p.is_file():
            return p.name
=======
        
        if p.is_file():
            return p.name
        
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        files = []
        for f in p.glob(pattern):
            if not f.name.startswith('.'):
                suffix = "/" if f.is_dir() else ""
                files.append(f"{f.name}{suffix}")
<<<<<<< HEAD
=======
        
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        return "\n".join(sorted(files)) or "[Empty]"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("grep", "Search pattern in files", {"pattern": "string", "path": "string"})
def grep(pattern, path="."):
    try:
        result = subprocess.run(["grep", "-r", "--line-number", pattern, path], capture_output=True, text=True)
=======

@tool("grep", "Search pattern in files", {"pattern": "string", "path": "string"})
def grep(pattern: str, path: str = ".") -> str:
    """Search pattern in files."""
    try:
        result = subprocess.run(
            ["grep", "-r", "--line-number", pattern, path],
            capture_output=True,
            text=True,
            timeout=10
        )
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        return result.stdout or "[No matches]"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("find", "Find files by pattern", {"pattern": "string", "path": "string"})
def find_files(pattern, path="."):
=======

@tool("find", "Find files by pattern", {"pattern": "string", "path": "string"})
def find_files(pattern: str, path: str = ".") -> str:
    """Find files matching pattern."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        matches = list(Path(path).rglob(pattern))
        return "\n".join([str(f) for f in matches[:50]]) or "[No matches]"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("mkdir", "Create directory", {"path": "string"})
def make_dir(path):
=======

@tool("mkdir", "Create directory", {"path": "string"})
def make_dir(path: str) -> str:
    """Create directory."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return f"[OK] Created {path}"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("rm", "Remove file or directory", {"path": "string", "recursive": "boolean"})
def remove(path, recursive=False):
=======

@tool("rm", "Remove file or directory", {"path": "string", "recursive": "boolean"})
def remove(path: str, recursive: bool = False) -> str:
    """Remove file or directory."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        p = Path(path)
        if not p.exists():
            return f"[Error] Not found: {path}"
<<<<<<< HEAD
        if p.is_dir():
            import shutil
            shutil.rmtree(p) if recursive else p.rmdir()
        else:
            p.unlink()
=======
        
        if p.is_dir():
            if recursive:
                import shutil
                shutil.rmtree(p)
            else:
                p.rmdir()
        else:
            p.unlink()
        
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        return f"[OK] Removed {path}"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("copy", "Copy file or directory", {"src": "string", "dst": "string"})
def copy(src, dst):
=======

@tool("copy", "Copy file or directory", {"src": "string", "dst": "string"})
def copy(src: str, dst: str) -> str:
    """Copy file or directory."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        import shutil
        if Path(src).is_dir():
            shutil.copytree(src, dst)
        else:
            Path(dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return f"[OK] Copied {src} to {dst}"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("move", "Move file or directory", {"src": "string", "dst": "string"})
def move(src, dst):
=======

@tool("move", "Move file or directory", {"src": "string", "dst": "string"})
def move(src: str, dst: str) -> str:
    """Move file or directory."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        import shutil
        shutil.move(src, dst)
        return f"[OK] Moved {src} to {dst}"
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("exists", "Check if path exists", {"path": "string"})
def exists(path):
    p = Path(path)
    return "true" if p.exists() else "false"

@tool("browse", "Browse URL", {"url": "string"})
def browse(url):
=======

@tool("exists", "Check if path exists", {"path": "string"})
def exists(path: str) -> str:
    """Check if path exists."""
    p = Path(path)
    if p.exists():
        return "true" if p.is_file() or p.is_dir() else "exists"
    return "false"


@tool("stat", "Get file stats", {"path": "string"})
def stat_file(path: str) -> str:
    """Get file statistics."""
    try:
        import os
        st = os.stat(path)
        return f"size: {st.st_size}, mtime: {st.st_mtime}"
    except Exception as e:
        return f"[Error] {e}"


@tool("run", "Run Python code", {"code": "string"})
def run_code(code: str) -> str:
    """Execute Python code."""
    try:
        exec(code, {"__builtins__": __builtins__})
        return "[OK]"
    except Exception as e:
        return f"[Error] {e}"


# Browser tools (optional)
@tool("browse", "Browse URL", {"url": "string"})
def browse(url: str) -> str:
    """Fetch URL content."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    try:
        import requests
        r = requests.get(url, timeout=10)
        return r.text[:5000]
    except Exception as e:
        return f"[Error] {e}"

<<<<<<< HEAD
@tool("search_web", "Search web", {"query": "string"})
def search_web(query):
    try:
        import requests
        r = requests.get("https://ddg-api.vercel.app/search", params={"q": query, "max_results": 5}, timeout=10)
        results = r.json()
        return "\n".join([f"{i+1}. {x['title']} - {x['url']}" for i, x in enumerate(results)])
    except Exception as e:
        return f"[Error] {e}"
=======

@tool("search_web", "Search web", {"query": "string"})
def search_web(query: str) -> str:
    """Search web."""
    try:
        import requests
        r = requests.get(
            "https://ddg-api.vercel.app/search",
            params={"q": query, "max_results": 5},
            timeout=10
        )
        results = r.json()
        return "\n".join([f"{i+1}. {x['title']} - {x['url']}" 
                       for i, x in enumerate(results)])
    except Exception as e:
        return f"[Error] {e}"


# Initialize default tools
# Already registered via decorators above
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
