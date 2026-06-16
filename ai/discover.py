"""Tool discovery script for YOLO."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


CONFIG_DIR = Path.home() / ".config" / "ai"
TOOLS_FILE = CONFIG_DIR / "tools.json"

# Common binary directories on macOS
SCAN_DIRS = [
    Path("/usr/local/bin"),
    Path("/opt/homebrew/bin"),
    Path("/usr/bin"),
    Path("/usr/sbin"),
    Path("/usr/libexec"),
    Path.home() / "bin",
    Path.home() / ".local" / "bin",
]


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        prog="ai-discover",
        description="Discover available CLI tools on macOS",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=TOOLS_FILE,
        help=f"Output JSON file (default: {TOOLS_FILE})",
    )
    parser.add_argument(
        "-f", "--force",
        action="store_true",
        help="Force re-discovery even if file exists",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed progress",
    )
    parser.add_argument(
        "--with-versions",
        action="store_true",
        help="Include version info (slower)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",
    )
    return parser.parse_args()


def get_version(tool_path: Path) -> Optional[str]:
    """Try to get version info for a tool.
    
    Args:
        tool_path: Path to the executable
        
    Returns:
        Version string or None
    """
    try:
        result = subprocess.run(
            [str(tool_path), "--version"],
            capture_output=True,
            timeout=2,
        )
        output = (result.stdout + result.stderr)
        try:
            output = output.decode("utf-8", errors="replace").strip()
        except AttributeError:
            output = str(output).strip()
        if output and len(output) < 200:
            first_line = output.split("\n")[0].strip()
            if first_line:
                return first_line
    except (subprocess.TimeoutExpired, OSError, PermissionError):
        pass
    
    return None


def scan_directory(directory: Path, with_versions: bool = False) -> list[dict]:
    """Scan a directory for executables.
    
    Args:
        directory: Directory to scan
        with_versions: If True, try to get version info (slower)
        
    Returns:
        List of tool dicts with name, path
    """
    tools = []
    
    if not directory.exists() or not directory.is_dir():
        return tools
    
    try:
        for item in directory.iterdir():
            if item.is_file() and os.access(item, os.X_OK):
                tool = {
                    "name": item.name,
                    "path": str(item),
                    "directory": str(directory),
                }
                
                if with_versions:
                    version = get_version(item)
                    if version:
                        tool["version"] = version
                
                tools.append(tool)
    except PermissionError:
        pass
    
    return tools


def discover_tools_from_path() -> list[dict]:
    """Scan PATH directories for executable files.
    
    Returns:
        List of tool dicts
    """
    tools = []
    seen = set()
    
    path_dirs = os.environ.get("PATH", "").split(":")
    
    for dir_str in path_dirs:
        path_dir = Path(dir_str)
        if not path_dir.exists() or not path_dir.is_dir():
            continue
        
        try:
            for item in path_dir.iterdir():
                if item.is_file() and os.access(item, os.X_OK) and item.name not in seen:
                    seen.add(item.name)
                    tools.append({
                        "name": item.name,
                        "path": str(item),
                        "source": "path",
                    })
        except PermissionError:
            continue
    
    return tools


def deduplicate_tools(tools: list[dict]) -> list[dict]:
    """Remove duplicate tools, keeping the first occurrence.
    
    Args:
        tools: List of tool dicts
        
    Returns:
        Deduplicated list
    """
    seen = set()
    unique = []
    
    for tool in tools:
        key = tool["name"]
        if key not in seen:
            seen.add(key)
            unique.append(tool)
    
    return unique


def discover_all_tools(verbose: bool = False, with_versions: bool = False) -> list[dict]:
    """Run all discovery methods and merge results.
    
    Args:
        verbose: Print progress messages
        with_versions: If True, try to get version info (slower)
        
    Returns:
        List of unique tool dicts
    """
    all_tools = []
    
    # Method 1: Scan known directories
    if verbose:
        print("Scanning known directories...")
    for scan_dir in SCAN_DIRS:
        if verbose:
            print(f"  Scanning {scan_dir}...")
        tools = scan_directory(scan_dir, with_versions=with_versions)
        all_tools.extend(tools)
        if verbose:
            print(f"    Found {len(tools)} tools")
    
    # Method 2: Scan PATH directories
    if verbose:
        print("Discovering via PATH...")
    path_tools = discover_tools_from_path()
    all_tools.extend(path_tools)
    if verbose:
        print(f"    Found {len(path_tools)} tools via PATH")
    
    # Deduplicate
    unique_tools = deduplicate_tools(all_tools)
    
    if verbose:
        print(f"\nTotal unique tools: {len(unique_tools)}")
    
    return unique_tools


def save_tools(tools: list[dict], output_path: Path) -> None:
    """Save discovered tools to JSON file.
    
    Args:
        tools: List of tool dicts
        output_path: Path to save JSON
    """
    # Ensure directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    data = {
        "discovered_at": datetime.now().isoformat(),
        "tool_count": len(tools),
        "tools": tools,
    }
    
    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)


def main() -> None:
    """Main entry point for yolo-discover."""
    args = parse_args()
    
    # Check if file exists and force flag
    if args.output.exists() and not args.force:
        print(f"Tools file already exists: {args.output}")
        print("Use --force to re-discover")
        sys.exit(0)
    
    # Discover tools
    print("Discovering available tools...")
    tools = discover_all_tools(verbose=args.verbose, with_versions=args.with_versions)
    
    # Save results
    save_tools(tools, args.output)
    
    print(f"\nDiscovered {len(tools)} tools")
    print(f"Saved to: {args.output}")


if __name__ == "__main__":
    main()