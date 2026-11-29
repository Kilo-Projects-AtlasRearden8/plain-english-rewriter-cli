"""Allow ``python -m plain_english_rewriter``."""

import sys

from .cli import main

sys.exit(main())
