"""Main CLI entry point for AI."""

import argparse
import os
import subprocess
import sys
import time
from typing import Optional

from ai.api import generate_command, explain_result, get_api_key


class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    REVERSE = "\033[7m"
    
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"
    
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"


I = {
    "ai": "\uf7a1",
    "brain": "\uf5ec",
    "sparkle": "\uf0c7",
    "command": "\uf120",
    "terminal": "\uf120",
    "check": "\uf00c",
    "cross": "\uf00d",
    "edit": "\uf044",
    "arrow": "\uf061",
    "play": "\uf04b",
    "rocket": "\uf135",
    "lightning": "\uf0e7",
    "magic": "\uf0d3",
    "wand": "\uf0d3",
    "gem": "\uf3a5",
    "star": "\uf005",
    "fire": "\uf135",
    "bolt": "\uf0e7",
    "crown": "\uf521",
    "trophy": "\uf091",
    "target": "\uf135",
    "compass": "\uf124",
    "globe": "\uf0ac",
    "gear": "\uf013",
    "shield": "\uf132",
    "lock": "\uf023",
    "key": "\uf084",
    "search": "\uf002",
    "eye": "\uf06e",
    "chart": "\uf201",
    "code": "\uf121",
    "file": "\uf15b",
    "folder": "\uf07b",
    "download": "\uf019",
    "upload": "\uf093",
    "sync": "\uf021",
    "refresh": "\uf021",
    "undo": "\uf0e2",
    "redo": "\uf01e",
    "music": "\uf001",
    "volume": "\uf028",
    "image": "\uf03e",
    "camera": "\uf030",
    "video": "\uf03d",
    "phone": "\uf095",
    "laptop": "\uf109",
    "desktop": "\uf108",
    "server": "\uf233",
    "database": "\uf1c0",
    "wifi": "\uf1eb",
    "link": "\uf0c1",
    "tag": "\uf02b",
    "bookmark": "\uf02e",
    "flag": "\uf024",
    "map": "\uf279",
    "clock": "\uf017",
    "calendar": "\uf073",
    "history": "\uf1da",
    "bell": "\uf0f3",
    "user": "\uf007",
    "users": "\uf0c0",
    "smile": "\uf118",
    "thumbs_up": "\uf164",
    "loading": "\uf110",
    "spinner": "\uf110",
    "dots": "\uf141",
    "menu": "\uf0c9",
    "list": "\uf00b",
    "grid": "\uf00a",
    "plus": "\uf067",
    "minus": "\uf068",
    "save": "\uf0c7",
    "copy": "\uf0c5",
    "paste": "\uf0ea",
    "cut": "\uf0c4",
    "trash": "\uf1f8",
}


HEADER = f"""{C.BRIGHT_CYAN}{C.BOLD}
     █████╗ ██╗     
    ██╔══██╗██║     
    ███████║██║     
    ██╔══██║██║     
    ██║  ██║███████╗
    ╚═╝  ╚═╝╚══════╝{C.RESET}"""


def clear_line():
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()


def move_up(lines: int = 1):
    sys.stdout.write(f"\033[{lines}A")
    sys.stdout.flush()


def move_down(lines: int = 1):
    sys.stdout.write(f"\033[{lines}B")
    sys.stdout.flush()


def type_text(text: str, delay: float = 0.02, color: str = ""):
    for char in text:
        sys.stdout.write(f"{color}{char}{C.RESET}")
        sys.stdout.flush()
        time.sleep(delay)
    print()


def typing_animation(text: str, delay: float = 0.03):
    colors = [C.CYAN, C.BRIGHT_CYAN, C.BRIGHT_BLUE, C.BLUE, C.MAGENTA, C.BRIGHT_MAGENTA]
    for i, char in enumerate(text):
        color = colors[i % len(colors)]
        sys.stdout.write(f"{color}{char}{C.RESET}")
        sys.stdout.flush()
        time.sleep(delay)
    print()


def wave_animation(text: str, iterations: int = 2):
    chars = list(text)
    for _ in range(iterations):
        for i in range(len(chars)):
            clear_line()
            result = ""
            for j, c in enumerate(chars):
                offset = abs(j - i) 
                if offset == 0:
                    result += f"{C.BOLD}{C.BRIGHT_CYAN}{c}{C.RESET}"
                elif offset == 1:
                    result += f"{C.CYAN}{c}{C.RESET}"
                elif offset == 2:
                    result += f"{C.DIM}{c}{C.RESET}"
                else:
                    result += c
            sys.stdout.write(f"\r  {result}")
            sys.stdout.flush()
            time.sleep(0.05)
    clear_line()
    print(f"  {C.BOLD}{C.BRIGHT_CYAN}{text}{C.RESET}")


def matrix_animation(duration: float = 1.0):
    chars = "01アイウエオカキクケコサシスセソタチツテト"
    width = 50
    height = 8
    start = time.time()
    
    while time.time() - start < duration:
        sys.stdout.write("\033[H")
        for _ in range(height):
            line = ""
            for _ in range(width):
                if time.time() - start < duration * 0.7:
                    line += f"{C.GREEN}{chars[int(time.time() * 10) % len(chars)]}{C.RESET}"
                else:
                    line += " "
            print(f"  {line}")
        sys.stdout.flush()
        time.sleep(0.05)


def loading_bar(progress: int, width: int = 40, label: str = "Loading"):
    filled = int(width * progress / 100)
    bar = "█" * filled + "░" * (width - filled)
    colors = [C.GREEN, C.BRIGHT_GREEN, C.YELLOW, C.BRIGHT_YELLOW, C.RED, C.BRIGHT_RED]
    color = colors[min(progress // 20, 5)]
    sys.stdout.write(f"\r  {label} {color}{bar}{C.RESET} {progress}%")
    sys.stdout.flush()


def progress_animation(duration: float = 1.5, label: str = "Processing"):
    start = time.time()
    while time.time() - start < duration:
        elapsed = time.time() - start
        progress = min(int((elapsed / duration) * 100), 100)
        loading_bar(progress, label=label)
        time.sleep(0.05)
    loading_bar(100, label=label)
    print()


def pulse_animation(text: str, pulses: int = 3):
    for _ in range(pulses):
        for style in [C.DIM, C.NORMAL, C.BOLD, C.NORMAL]:
            clear_line()
            sys.stdout.write(f"\r  {style}{text}{C.RESET}")
            sys.stdout.flush()
            time.sleep(0.15)
    clear_line()
    print(f"  {C.BOLD}{text}{C.RESET}")


def bounce_animation(text: str, bounces: int = 3):
    for _ in range(bounces):
        for height in [0, 1, 2, 1, 0]:
            clear_line()
            if height > 0:
                print()
            sys.stdout.write(f"\r{'  ' * (3 - height)}{C.BOLD}{C.CYAN}{text}{C.RESET}")
            sys.stdout.flush()
            time.sleep(0.1)
    clear_line()
    print(f"  {C.BOLD}{C.CYAN}{text}{C.RESET}")


def spin_colors():
    spinner_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    colors = [C.RED, C.YELLOW, C.GREEN, C.CYAN, C.BLUE, C.MAGENTA]
    return spinner_frames, colors


def rainbow_text(text: str) -> str:
    colors = [C.RED, C.YELLOW, C.GREEN, C.CYAN, C.BLUE, C.MAGENTA]
    result = ""
    for i, char in enumerate(text):
        color = colors[i % len(colors)]
        result += f"{color}{char}"
    return result + C.RESET


def gradient_text(text: str) -> str:
    colors = [f"\033[38;5;{c}m" for c in range(75, 88)]
    result = ""
    for i, char in enumerate(text):
        color = colors[i % len(colors)]
        result += f"{color}{char}"
    return result + C.RESET


class Spinner:
    def __init__(self):
        self.running = False
        self.thread = None
        self.frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self.colors = [C.RED, C.YELLOW, C.GREEN, C.CYAN, C.BLUE, C.MAGENTA]
        self.index = 0
        self.color_index = 0
        self.dots = 0

    def start(self, message: str = "Thinking"):
        self.running = True
        self.message = message
        self.thread = __import__("threading").Thread(target=self._spin, daemon=True)
        self.thread.start()

    def _spin(self):
        import sys
        while self.running:
            frame = self.frames[self.index]
            color = self.colors[self.color_index % len(self.colors)]
            dots = "." * (self.dots % 4)
            sys.stdout.write(f"\r{color}{frame} {self.message}{dots}{C.RESET}   ")
            sys.stdout.flush()
            self.index = (self.index + 1) % len(self.frames)
            self.color_index += 1
            self.dots += 1
            time.sleep(0.08)

    def stop(self, message: str = ""):
        self.running = False
        if self.thread:
            self.thread.join()
        sys.stdout.write(f"\r{' ' * (len(self.message) + 10)}\r")
        sys.stdout.flush()
        if message:
            print(f"  {C.GREEN}{I['check']}{C.RESET} {message}")


def show_header():
    print()
    
    ascii_lines = HEADER.split("\n")
    for line in ascii_lines:
        typing_animation(line, delay=0.005)
        time.sleep(0.02)
    
    print()


def show_command(command: str) -> None:
    print()
    
    border_color = C.BLUE
    box_width = 50
    
    sys.stdout.write(f"\r  {border_color}╭{'─' * (box_width - 2)}╮{C.RESET}\n")
    sys.stdout.flush()
    
    title = f"  {I['command']}  Generated Command  "
    padding = box_width - 4 - len(title)
    sys.stdout.write(f"  {border_color}│{C.RESET} {C.BG_BLUE}{C.WHITE}{C.BOLD}{title}{C.RESET}{' ' * max(padding, 0)}{border_color}│{C.RESET}\n")
    sys.stdout.flush()
    
    sys.stdout.write(f"  {border_color}├{'─' * (box_width - 2)}┤{C.RESET}\n")
    sys.stdout.flush()
    
    sys.stdout.write(f"  {border_color}│{C.RESET}  {C.GREEN}{C.BOLD}{command}{C.RESET}\n")
    sys.stdout.flush()
    
    sys.stdout.write(f"  {border_color}╰{'─' * (box_width - 2)}╯{C.RESET}\n")
    sys.stdout.flush()


def get_user_input(prompt_parts: list[str]) -> str:
    if prompt_parts:
        return " ".join(prompt_parts)
    
    pulse_animation(f"{I['sparkle']}  What would you like to do?", pulses=2)
    print(f"  {C.DIM}Describe it in natural language...{C.RESET}")
    print()
    try:
        user_input = input(f"  {C.CYAN}{C.BOLD}❯ {C.RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print(f"\n  {C.DIM}Cancelled.{C.RESET}")
        sys.exit(0)
    
    if not user_input:
        print(f"  {C.RED}{I['cross']} No input provided.{C.RESET}")
        sys.exit(1)
    
    return user_input


def get_user_action() -> str:
    print()
    
    print(f"  {C.DIM}╭────────────────────────────────────────────╮{C.RESET}")
    print(f"  {C.DIM}│{C.RESET}                                            {C.DIM}│{C.RESET}")
    print(f"  {C.DIM}│{C.RESET}  {C.GREEN}{I['play']} {C.BOLD}Execute{C.RESET}   {C.YELLOW}{I['edit']} {C.BOLD}Edit{C.RESET}   {C.RED}{I['cross']} {C.BOLD}Cancel{C.RESET}  {C.DIM}│{C.RESET}")
    print(f"  {C.DIM}│{C.RESET}                                            {C.DIM}│{C.RESET}")
    print(f"  {C.DIM}╰────────────────────────────────────────────╯{C.RESET}")
    
    try:
        action = input(f"\n  {C.CYAN}{C.BOLD}❯ {C.RESET}").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print(f"\n  {C.DIM}Cancelled.{C.RESET}")
        sys.exit(0)
    
    if action == "" or action == "y":
        return "y"
    elif action == "e":
        return "e"
    elif action == "n":
        return "n"
    else:
        return "n"


def edit_command(command: str) -> str:
    print(f"\n  {C.YELLOW}{I['edit']} {C.BOLD}Edit the command:{C.RESET}")
    try:
        edited = input(f"  {C.DIM}$ {C.RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print(f"  {C.DIM}Keeping original.{C.RESET}")
        return command
    
    return edited if edited else command


def execute_command(command: str) -> tuple[int, str]:
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
        )
        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)
        return result.returncode, result.stdout + result.stderr
    except KeyboardInterrupt:
        print(f"\n  {C.RED}{I['cross']} Command interrupted.{C.RESET}")
        return 130, ""
    except Exception as e:
        print(f"  {C.RED}{I['cross']} Error: {e}{C.RESET}")
        return 1, ""


def show_explanation(explanation: str):
    print()
    
    border_color = C.MAGENTA
    box_width = 55
    
    sys.stdout.write(f"  {border_color}╭{'─' * (box_width - 2)}╮{C.RESET}\n")
    sys.stdout.flush()
    
    title = f"  {I['sparkle']}  AI Explanation  "
    padding = box_width - 4 - len(title)
    sys.stdout.write(f"  {border_color}│{C.RESET} {C.BG_MAGENTA}{C.WHITE}{C.BOLD}{title}{C.RESET}{' ' * max(padding, 0)}{border_color}│{C.RESET}\n")
    sys.stdout.flush()
    
    sys.stdout.write(f"  {border_color}├{'─' * (box_width - 2)}┤{C.RESET}\n")
    sys.stdout.flush()
    
    for line in explanation.split("\n"):
        sys.stdout.write(f"  {border_color}│{C.RESET}  {line}\n")
        sys.stdout.flush()
    
    sys.stdout.write(f"  {border_color}╰{'─' * (box_width - 2)}╯{C.RESET}\n")
    sys.stdout.flush()


def show_completion():
    print(f"\n  {C.GREEN}{I['check']} {C.BOLD}Done!{C.RESET}")


def main() -> None:
    args = parse_args()
    
    show_header()
    
    api_key = get_api_key()
    if not api_key:
        print(f"  {C.RED}{I['cross']} {C.BOLD}OPENROUTER_API_KEY not set{C.RESET}")
        print(f"  {C.DIM}Get your key at https://openrouter.ai/keys{C.RESET}\n")
        sys.exit(1)
    
    user_prompt = get_user_input(args.prompt)
    
    try:
        command = generate_command(user_prompt, api_key, model=args.model)
    except Exception as e:
        print(f"  {C.RED}{I['cross']} {e}{C.RESET}")
        sys.exit(1)
    
    if args.yes or args.execute:
        print(f"\n  {C.DIM}$ {C.GREEN}{command}{C.RESET}\n")
        exit_code, output = execute_command(command)
        if output.strip():
            try:
                explanation = explain_result(command, output, api_key, model=args.model)
                show_explanation(explanation)
                show_completion()
            except Exception:
                pass
        sys.exit(exit_code)
    
    while True:
        show_command(command)
        action = get_user_action()
        
        if action == "y":
            print(f"\n  {C.DIM}$ {C.GREEN}{command}{C.RESET}\n")
            exit_code, output = execute_command(command)
            if output.strip():
                print(f"\n  {C.DIM}╭────────────────────────────────────────────╮{C.RESET}")
                print(f"  {C.DIM}│{C.RESET}  {C.CYAN}{I['sparkle']} {C.BOLD}Explain this result?{C.RESET}  {C.DIM}[Y/n]{C.RESET}  {C.DIM}│{C.RESET}")
                print(f"  {C.DIM}╰────────────────────────────────────────────╯{C.RESET}")
                try:
                    choice = input(f"\n  {C.CYAN}{C.BOLD}❯ {C.RESET}").strip().lower()
                except (EOFError, KeyboardInterrupt):
                    choice = ""
                if choice != "n":
                    try:
                        explanation = explain_result(command, output, api_key, model=args.model)
                        show_explanation(explanation)
                        show_completion()
                    except Exception:
                        pass
            sys.exit(exit_code)
        elif action == "e":
            command = edit_command(command)
        else:
            print(f"  {C.DIM}Cancelled.{C.RESET}")
            sys.exit(0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="ai",
        description=f"{I['brain']} AI-powered terminal command generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "prompt",
        nargs="*",
        help="Natural language description of what you want to do",
    )
    parser.add_argument(
        "-y", "--yes",
        action="store_true",
        help="Execute without confirmation",
    )
    parser.add_argument(
        "-e", "--execute",
        action="store_true",
        help="Execute the generated command immediately",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"{I['ai']} ai 0.1.0",
    )
    parser.add_argument(
        "-m", "--model",
        help="Model to use (default: AI_MODEL env var or openai/gpt-4o-mini)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    main()
