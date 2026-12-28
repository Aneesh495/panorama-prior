import argparse
import json

from .geo import Point, evaluate


def main(argv=None):
    parser = argparse.ArgumentParser(prog="panorama")
    sub = parser.add_subparsers(dest="task", required=True)
    check = sub.add_parser("score", help="evaluate an offline guess")
    check.add_argument("guess", nargs=2, type=float, metavar=("LAT", "LON"))
    check.add_argument("truth", nargs=2, type=float, metavar=("LAT", "LON"))
    args = parser.parse_args(argv)
    try:
        result = evaluate(Point(*args.guess), Point(*args.truth))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
