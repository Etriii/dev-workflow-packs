"""Native terminal checkbox selection; selection and rendering have no file effects."""

from contextlib import contextmanager
import os
import shutil
import sys


class Checkboxes:
    def __init__(self, count: int):
        self.count = count
        self.focus = 0
        self.selected = set()

    def key(self, key: str):
        if key in ("ESC", "CTRL_C"):
            return "cancel"
        if key == "ENTER":
            return "accept"
        if key == "UP":
            self.focus = (self.focus - 1) % (self.count + 1)
        elif key == "DOWN":
            self.focus = (self.focus + 1) % (self.count + 1)
        elif key == "SPACE":
            if self.focus == 0:
                self.selected = set() if len(self.selected) == self.count else set(range(self.count))
            else:
                index = self.focus - 1
                self.selected.symmetric_difference_update({index})
        return None

    def lines(self, labels):
        all_mark = "x" if self.count and len(self.selected) == self.count else "~" if self.selected else " "
        rows = [f"[{all_mark}] Select all", *[f"[{'x' if index in self.selected else ' '}] {label}" for index, label in enumerate(labels)]]
        return [("> " if index == self.focus else "  ") + row for index, row in enumerate(rows)]


@contextmanager
def terminal_keys():
    if os.name == "nt":
        import ctypes
        import msvcrt
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)
        previous = ctypes.c_ulong()
        enabled = bool(kernel.GetConsoleMode(handle, ctypes.byref(previous)))
        if enabled:
            kernel.SetConsoleMode(handle, previous.value | 0x0004)

        def read_key():
            char = msvcrt.getwch()
            if char in ("\x00", "\xe0"):
                return {"H": "UP", "P": "DOWN"}.get(msvcrt.getwch(), "OTHER")
            return {"\r": "ENTER", " ": "SPACE", "\x1b": "ESC", "\x03": "CTRL_C"}.get(char, "OTHER")
        try:
            yield read_key
        finally:
            if enabled:
                kernel.SetConsoleMode(handle, previous.value)
    else:
        import select
        import termios
        import tty
        descriptor = sys.stdin.fileno()
        previous = termios.tcgetattr(descriptor)

        def read_key():
            char = os.read(descriptor, 1)
            if char == b"\x1b":
                tail = b""
                while len(tail) < 2 and select.select([descriptor], [], [], 0.04)[0]:
                    tail += os.read(descriptor, 1)
                return {b"[A": "UP", b"[B": "DOWN"}.get(tail, "ESC")
            return {b"\r": "ENTER", b"\n": "ENTER", b" ": "SPACE", b"\x03": "CTRL_C"}.get(char, "OTHER")
        try:
            tty.setraw(descriptor)
            yield read_key
        finally:
            termios.tcsetattr(descriptor, termios.TCSADRAIN, previous)


def choose(labels, *, read_key=None, output=None):
    output = output or sys.stdout
    if not labels:
        return []
    if read_key is None:
        with terminal_keys() as native:
            return choose(labels, read_key=native, output=output)
    model = Checkboxes(len(labels))
    columns = max(12, shutil.get_terminal_size(fallback=(100, 24)).columns - 1)
    output.write("Up/Down: move | Space: toggle | Enter: approve selected updates | Esc/Ctrl+C: cancel\n")
    first = True
    try:
        while True:
            if not first:
                output.write(f"\x1b[{len(labels) + 1}A")
            lines = [line if len(line) <= columns else line[:columns - 3] + "..." for line in model.lines(labels)]
            output.write("".join("\r\x1b[2K" + line + "\n" for line in lines))
            output.flush()
            first = False
            outcome = model.key(read_key())
            if outcome == "cancel":
                return None
            if outcome == "accept":
                return sorted(model.selected)
    except KeyboardInterrupt:
        return None
