"""命令入口：python -m reading_list <命令>"""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
