# utils/safe_import.py — load pandas only when a page really needs it.
#
# On some Windows PCs, Smart App Control / Application Control blocks pandas'
# compiled files ("DLL load failed ... An Application Control policy has
# blocked this file"). A failed import leaves half-loaded pandas modules
# behind, which then break later imports with "partially initialized module".
# This helper tries once, cleans up on failure, and remembers the result.

import sys

_result = None   # (module or None, error text or None)


def import_pandas():
    global _result
    if _result is None:
        try:
            import pandas
            _result = (pandas, None)
        except Exception as error:          # ImportError, AttributeError, OSError...
            for name in [m for m in sys.modules if m == "pandas" or m.startswith("pandas.")]:
                del sys.modules[name]
            _result = (None, f"{type(error).__name__}: {error}")
    return _result


PANDAS_BLOCKED_HELP = (
    "This tab needs the **pandas** library, which Windows blocked on this PC "
    "(Smart App Control / Application Control). The live tab works without it. "
    "To use this tab, turn off Smart App Control in Windows Security → App & browser "
    "control, or run the dashboard on another PC."
)