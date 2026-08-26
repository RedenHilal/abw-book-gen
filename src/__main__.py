"""Enable running the package as a module: ``python -m abw_book_gen``."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
