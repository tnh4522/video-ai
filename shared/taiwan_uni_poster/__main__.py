"""CLI entrypoint for `python -m shared.taiwan_uni_poster <scaffold|render|qualify>`."""

from __future__ import annotations

import sys


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(
            "Usage:\n"
            "  python -m shared.taiwan_uni_poster scaffold --university <UNI> --program <PROG> --term <TERM>\n"
            "  python -m shared.taiwan_uni_poster render   --project <PROJECT_DIR> [--aspect auto|4:5|1:1|9:16]\n"
            "  python -m shared.taiwan_uni_poster qualify  --project <PROJECT_DIR>\n"
        )
        return

    cmd = sys.argv.pop(1)
    if cmd == "scaffold":
        from shared.taiwan_uni_poster.scaffold import main as fn
    elif cmd == "render":
        from shared.taiwan_uni_poster.render import main as fn
    elif cmd == "qualify":
        from shared.taiwan_uni_poster.qualify import main as fn
    else:
        raise SystemExit(f"Unknown subcommand: {cmd!r}")
    fn()


if __name__ == "__main__":
    main()
