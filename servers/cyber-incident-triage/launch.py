"""Start the server's main.py on Linux, changing nothing else.

main.py imports msvcrt and calls msvcrt.setmode(fd, os.O_BINARY) on stdin
and stdout, which turns off Windows' CRLF translation of the stdio pipes.
Linux has neither msvcrt nor that translation, so the call is a no-op here.
This runs main.py as __main__ with:

- a msvcrt whose setmode does nothing, given only to main.py's own import.
  The standard library and other packages detect Windows by trying to import
  msvcrt (subprocess does), so for every other importer it stays missing and
  it is taken out of sys.modules again once main.py has used it.
- os.O_BINARY = 0, its value on the platforms that define it but do not use
  it; code that ORs it into open flags is unchanged.
"""

import importlib.abc
import importlib.machinery
import os
import runpy
import sys
import types

SERVER_DIR = "/opt/cyber-incident-triage"
MAIN = os.path.join(SERVER_DIR, "main.py")


def _setmode(fd: int, flags: int) -> int:
    sys.modules.pop("msvcrt", None)
    return flags


class _MsvcrtForMain(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path=None, target=None):  # type: ignore[no-untyped-def]
        if name != "msvcrt":
            return None
        frame = sys._getframe(1)
        while frame is not None and frame.f_code.co_filename.startswith("<frozen importlib"):
            frame = frame.f_back
        if frame is None or frame.f_code.co_filename != MAIN:
            return None
        return importlib.machinery.ModuleSpec(name, self)

    def create_module(self, spec):  # type: ignore[no-untyped-def]
        module = types.ModuleType(spec.name)
        module.setmode = _setmode  # type: ignore[attr-defined]
        return module

    def exec_module(self, module):  # type: ignore[no-untyped-def]
        pass


sys.meta_path.insert(0, _MsvcrtForMain())
if not hasattr(os, "O_BINARY"):
    os.O_BINARY = 0  # type: ignore[attr-defined]

sys.path.insert(0, SERVER_DIR)
sys.argv = [MAIN, *sys.argv[1:]]
runpy.run_path(MAIN, run_name="__main__")
