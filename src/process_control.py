import hashlib
import json
import os
import signal
import time

# One small JSON record per running program, so that `pause`, `resume` and `stop`
# (separate terminal invocations) can find the process that `run` started.
RUN_DIR = os.path.join(os.path.expanduser("~"), ".mapple", "runs")

# Exit code a process ends with when it is killed by `stop` (see terminate()).
STOPPED_CODE = signal.SIGTERM.value

if os.name == "nt":
    import ctypes
    from ctypes import wintypes

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _ntdll = ctypes.WinDLL("ntdll")

    _PROCESS_SUSPEND_RESUME = 0x0800
    _PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    _STILL_ACTIVE = 259

    _kernel32.OpenProcess.restype = wintypes.HANDLE
    _kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    _kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _ntdll.NtSuspendProcess.argtypes = [wintypes.HANDLE]
    _ntdll.NtResumeProcess.argtypes = [wintypes.HANDLE]


def _entry_path(file_path):
    key = hashlib.sha1(os.path.abspath(file_path).encode("utf-8")).hexdigest()[:16]
    return os.path.join(RUN_DIR, f"{key}.json")


# --- Registry ---

def register(file_path, pid):
    os.makedirs(RUN_DIR, exist_ok=True)
    entry = {
        "file": os.path.abspath(file_path),
        "pid": pid,
        "state": "running",
        "started": time.time(),
    }
    with open(_entry_path(file_path), "w") as f:
        json.dump(entry, f)


def unregister(file_path):
    try:
        os.remove(_entry_path(file_path))
    except FileNotFoundError:
        pass


def find(file_path):
    """Returns the live entry for file_path, or None. Stale entries are removed."""
    try:
        with open(_entry_path(file_path)) as f:
            entry = json.load(f)
    except (FileNotFoundError, ValueError):
        return None
    if not is_alive(entry["pid"]):
        unregister(file_path)
        return None
    return entry


def set_state(file_path, entry, state):
    entry["state"] = state
    with open(_entry_path(file_path), "w") as f:
        json.dump(entry, f)


# --- Process control ---

def is_alive(pid):
    if os.name == "nt":
        handle = _kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        try:
            code = wintypes.DWORD()
            if not _kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            return code.value == _STILL_ACTIVE
        finally:
            _kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _nt_call(fn, pid):
    handle = _kernel32.OpenProcess(_PROCESS_SUSPEND_RESUME, False, pid)
    if not handle:
        raise OSError(f"Could not open process {pid}.")
    try:
        if fn(handle) != 0:
            raise OSError(f"Could not change the state of process {pid}.")
    finally:
        _kernel32.CloseHandle(handle)


def suspend(pid):
    if os.name == "nt":
        _nt_call(_ntdll.NtSuspendProcess, pid)
    else:
        os.kill(pid, signal.SIGSTOP)


def resume(pid):
    if os.name == "nt":
        _nt_call(_ntdll.NtResumeProcess, pid)
    else:
        os.kill(pid, signal.SIGCONT)


def terminate(pid, paused=False):
    # On Windows os.kill() terminates the process with exit code STOPPED_CODE.
    os.kill(pid, signal.SIGTERM)
    if paused and os.name != "nt":
        # A stopped process only sees SIGTERM once it is continued.
        os.kill(pid, signal.SIGCONT)
