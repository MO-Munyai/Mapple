import sys
import os
import subprocess

from lexer import Lexer
from parser import Parser
from semantic_analyzer import SemanticAnalyzer
from code_generator import CodeGenerator
import process_control

VERSION = "0.1.8"

USAGE = """Usage:
  mppl run <file>.mp [--show-python]   compile and run a program
  mppl pause <file>.mp                 pause a running program
  mppl resume <file>.mp                resume a paused program
  mppl stop <file>.mp                  stop a running program
  mppl --version
  mppl --doctor"""

COMMANDS = ("run", "pause", "resume", "stop")


def compile_file(file_path):
    """Runs the whole pipeline on a Mapple file and returns the generated Python."""
    with open(file_path, 'r') as file:
        source_code = file.read()

    # Lexical Analysis
    tokens = Lexer(source_code).scan_tokens()

    # Parsing (Building the Tree)
    ast = Parser(tokens).parse()

    # Semantic Analysis
    SemanticAnalyzer().analyze(ast)

    # Code Generation
    return CodeGenerator().generate(ast)


def execute(python_code):
    """Runs generated Python in this process. Returns the process exit code."""
    try:
        exec(compile(python_code, "<generated>", "exec"), {"__name__": "__main__"})
    except KeyboardInterrupt:
        print("\n--- [MPPL] Interrupted ---")
        return 130
    except Exception as e:
        print(f"\n--- [MPPL] Execution failed: {type(e).__name__}: {e} ---")
        return 1
    return 0


def cmd_run(file_path, show_python):
    try:
        python_code = compile_file(file_path)
    except Exception as e:
        print(f"\nCOMPILER ERROR: {e}")
        return 1

    if show_python:
        print("\n--- [MPPL] Generated Python Code ---\n")
        print(python_code)
        print("\n--- End of Python Code ---\n")
        return 0

    if process_control.find(file_path):
        print(f"\nERROR: {file_path} is already running. Use 'mppl stop {file_path}' first.")
        return 1

    print(f"\n--- [MPPL] Compiling & Running: {file_path} ---")

    # The program runs in a child process so that pause/resume/stop can reach it
    # from another terminal. The child compiles the file again and executes it.
    child = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--child", file_path])
    process_control.register(file_path, child.pid)
    try:
        try:
            code = child.wait()
        except KeyboardInterrupt:
            # Ctrl+C also reaches the child, which handles it itself. If it is
            # paused (or otherwise stuck) it cannot, so stop waiting for it.
            try:
                code = child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                child.terminate()
                code = child.wait()
    finally:
        process_control.unregister(file_path)

    if code in (process_control.STOPPED_CODE, -process_control.STOPPED_CODE):
        print(f"\n--- [MPPL] Stopped: {file_path} ---")
    return 0 if code == 0 else 1


def cmd_child(file_path):
    """Internal: executed by `run` in the child process."""
    try:
        python_code = compile_file(file_path)
    except Exception as e:
        print(f"\nCOMPILER ERROR: {e}")
        return 1
    return execute(python_code)


def cmd_control(command, file_path):
    entry = process_control.find(file_path)
    if not entry:
        print(f"\nERROR: {file_path} is not running.")
        return 1

    pid = entry["pid"]
    paused = entry["state"] == "paused"

    try:
        if command == "pause":
            if paused:
                print(f"\n{file_path} is already paused.")
                return 1
            process_control.suspend(pid)
            process_control.set_state(file_path, entry, "paused")
            print(f"\n--- [MPPL] Paused: {file_path} ---")
        elif command == "resume":
            if not paused:
                print(f"\n{file_path} is not paused.")
                return 1
            process_control.resume(pid)
            process_control.set_state(file_path, entry, "running")
            print(f"\n--- [MPPL] Resumed: {file_path} ---")
        else:
            process_control.terminate(pid, paused)
            print(f"\n--- [MPPL] Stopping: {file_path} ---")
    except OSError as e:
        print(f"\nERROR: {e}")
        return 1
    return 0


def run_compiler():
    args = sys.argv[1:]

    # Piped or legacy consoles (e.g. cp1252) cannot encode the emoji in --doctor.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if "--version" in args:
        print(f"Mapple Compiler v{VERSION}")
        return 0

    if "--doctor" in args:
        print(f"\n🍎 Mapple Diagnostic Tool (v{VERSION})")
        print("-------------------------------")

        print(f"Python Path:    {sys.executable}")
        print(f"Python Version: {sys.version.split()[0]}")
        print(f"Compiler Dir:   {os.path.dirname(os.path.abspath(__file__))}")
        print(f"Operating Sys:  {sys.platform}")
        print("-------------------------------")
        print("Status: System check complete. If Python is 3.10+, you are good to go!")
        return 0

    if not args:
        print(USAGE)
        print("Hint: Try 'mppl --doctor' to check your setup.")
        return 0

    command = args[0]

    if command == "--child" and len(args) == 2:
        return cmd_child(args[1])

    if command not in COMMANDS:
        print(f"\nERROR: Unknown command '{command}'.")
        if command.endswith(".mp"):
            print(f"Hint: use 'mppl run {command}'.")
        print()
        print(USAGE)
        return 1

    if len(args) < 2 or args[1].startswith("--"):
        print(f"\nERROR: 'mppl {command}' needs a file name, for example 'mppl {command} file_name.mp'.")
        return 1

    file_path = args[1]

    if command == "run":
        return cmd_run(file_path, "--show-python" in args)
    return cmd_control(command, file_path)


if __name__ == "__main__":
    sys.exit(run_compiler())
