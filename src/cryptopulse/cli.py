import argparse

from cryptopulse.client import CoinGeckoClient
from cryptopulse.pipeline import PricePipeline
from cryptopulse.report import print_summary
from cryptopulse.scheduler import run_forever
from cryptopulse.storage import PriceStorage

DEFAULT_COINS = ["bitcoin", "ethereum", "solana"]
DEFAULT_DB_PATH = "data/cryptopulse.db"


# --------------------------------------------------
# build_parser
# --------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--coins", nargs="+", default=DEFAULT_COINS, help="coin ids to track")
    common.add_argument("--db", default=DEFAULT_DB_PATH, help="path to the SQLite database file")

    parser = argparse.ArgumentParser(prog="cryptopulse")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("run-once", parents=[common], help="fetch prices a single time and store them")

    run_parser = subparsers.add_parser("run", parents=[common], help="fetch prices on a repeating interval")
    run_parser.add_argument("--interval", type=int, default=60, help="seconds between fetches")

    subparsers.add_parser("report", parents=[common], help="print the latest stored prices and their variation")

    return parser


# --------------------------------------------------
# main
# --------------------------------------------------


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    storage = PriceStorage(args.db)
    pipeline = PricePipeline(CoinGeckoClient(), storage)

    if args.command == "run-once":
        pipeline.run(args.coins)
    elif args.command == "run":
        run_forever(pipeline, args.coins, args.interval)
    elif args.command == "report":
        print_summary(storage, args.coins)


if __name__ == "__main__":
    main()
