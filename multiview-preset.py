"""multiview-preset.py - run multiview as its own app, for a one-click launcher (Linux).

Started through a symlink to python3 named after the preset:

    ln -s /usr/bin/python3 <MULTIVIEW_DIR>/<PRESET_ID>
    <MULTIVIEW_DIR>/<PRESET_ID> <MULTIVIEW_DIR>/multiview-preset.py FEED1 FEED2 ...

and the same command as Exec= in ~/.local/share/applications/<PRESET_ID>.desktop.
See docs/preset-launcher.md.

What the symlink is for:
  * System monitors (COSMIC's, among others) give a process the name of the
    .desktop file whose Exec= program matches the process's argv[0], or the
    exe. Every Python process of this preset - this one, multiview.py, and
    multiview.py again inside the sandbox (via MULTIVIEW_PYTHON) - starts
    through <PRESET_ID>, so they are listed as the preset, not as "Python".
    multiview's other processes (bwrap, Qt WebEngine) are their children.
  * The window's app_id is set to <PRESET_ID> (MULTIVIEW_APP_ID), so the dock
    shows the open window under the preset's icon.

Ending this process (End / Quit in a system monitor, or the dock) closes the
whole viewer: SIGTERM is passed to multiview's process group, escalating to
SIGKILL after 5 s, and if this process is killed outright the viewer gets
SIGTERM through PR_SET_PDEATHSIG. When the viewer exits, so does this.
"""
import ctypes
import os
import re
import signal
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PR_SET_PDEATHSIG = 1


def _launcher():
    """(python to run multiview with, app_id) from how this script was started."""
    exe = os.path.abspath(sys.orig_argv[0]) if sys.orig_argv else sys.executable
    name = os.path.basename(exe)
    if re.fullmatch(r"python[0-9.]*", name) or not re.fullmatch(r"[A-Za-z0-9._-]{1,100}", name):
        # started as plain python3: works, but shows up as Python, not as a preset
        return sys.executable, "multiview"
    return exe, name


def _die_with_us():
    ctypes.CDLL(None, use_errno=True).prctl(PR_SET_PDEATHSIG, signal.SIGTERM, 0, 0, 0)


def main():
    if not sys.platform.startswith("linux"):
        sys.exit("multiview-preset.py is for Linux; run multiview.py directly instead")
    feeds = sys.argv[1:]
    if not feeds:
        sys.exit(__doc__)
    python, app_id = _launcher()
    env = dict(os.environ, MULTIVIEW_PYTHON=python, MULTIVIEW_APP_ID=app_id)
    viewer = subprocess.Popen(
        [python, os.path.join(HERE, "multiview.py"), *feeds],
        cwd=HERE, env=env,
        start_new_session=True,          # own process group, so it can be stopped as a unit
        preexec_fn=_die_with_us,
    )

    def signal_group(sig):
        try:
            os.killpg(viewer.pid, sig)
        except ProcessLookupError:
            pass

    def stop(_signum, _frame):
        # Ask the viewer to close; force it after 5 s. viewer.wait() below
        # returns as soon as it has exited, and then this exits too.
        signal_group(signal.SIGTERM)
        signal.alarm(5)

    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, stop)
    signal.signal(signal.SIGALRM, lambda *_: signal_group(signal.SIGKILL))

    code = viewer.wait()
    sys.exit(0 if code < 0 else code)    # ended by a signal we passed on: a normal quit


if __name__ == "__main__":
    main()
