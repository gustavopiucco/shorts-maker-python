import sys

from .config import build_config, parse_args
from .logging_config import setup_logging
from .pipeline import run_pipeline


def main() -> int:
    args = parse_args()
    setup_logging(args.verbose)
    config = build_config(args)
    return run_pipeline(config)


if __name__ == "__main__":
    sys.exit(main())
