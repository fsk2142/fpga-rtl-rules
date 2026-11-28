"""Launch the same Workbench CLI shipped with the standalone RTL skill."""

from pathlib import Path
import sys


if __name__ == "__main__":
    skill = Path(__file__).resolve().parents[1] / "skills/fpga-rtl-rules"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(skill / "scripts"))
    from fsk_wb import main

    raise SystemExit(main())
