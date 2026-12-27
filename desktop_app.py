"""Standalone desktop launcher for the Fake Job Post Detector."""

from pathlib import Path
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser


BASE_DIR = Path(__file__).resolve().parent
HOST = "127.0.0.1"


def find_available_port(preferred: int = 8000) -> int:
    """Return `preferred` if free on localhost, otherwise an OS-assigned free port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sock.connect_ex((HOST, preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((HOST, 0))
        return int(sock.getsockname()[1])


def wait_for_health(url: str, timeout: float = 20.0) -> bool:
    """Poll the FastAPI /health endpoint until it responds 200 or timeout expires."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.35)
    return False


def find_app_browser() -> str | None:
    """Locate Microsoft Edge or Google Chrome for standalone --app window mode."""
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if path and Path(path).exists():
            return str(path)
    return None


def main() -> int:
    port = find_available_port(8000)
    url = f"http://{HOST}:{port}"

    server_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", HOST, "--port", str(port)],
        cwd=str(BASE_DIR),
    )

    try:
        if not wait_for_health(url):
            print("Server failed to start within timeout.", file=sys.stderr)
            return 1

        browser = find_app_browser()
        if browser:
            profile_dir = BASE_DIR / ".app_profile"
            app_proc = subprocess.Popen(
                [
                    browser,
                    f"--app={url}",
                    f"--user-data-dir={profile_dir}",
                    "--window-size=1220,860",
                ]
            )
            app_proc.wait()
        else:
            webbrowser.open(url)
            print(f"App running at {url}. Press Ctrl+C to stop.")
            server_proc.wait()
    except KeyboardInterrupt:
        pass
    finally:
        if server_proc.poll() is None:
            server_proc.terminate()
            try:
                server_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server_proc.kill()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
