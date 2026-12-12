"""Translate standard input to XML on standard output."""

import argparse
import sys

from .parser import ConfigError
from .xml_writer import translate


def main(argv=None):
    """Keep XML on stdout and diagnostics on stderr with nonzero status."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        output = translate(source)
        sys.stdout.buffer.write(output.encode("utf-8"))
        sys.stdout.buffer.flush()
    except (ConfigError, UnicodeError, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except RecursionError:
        print("Error: configuration nesting is too deep", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
