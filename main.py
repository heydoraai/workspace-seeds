"""Personal ledger CLI — track daily expenses."""

import argparse
import sys
from ledger import Ledger


def main():
    parser = argparse.ArgumentParser(description="Personal Ledger")
    sub = parser.add_subparsers(dest="command")

    add_p = sub.add_parser("add", help="Add a transaction")
    add_p.add_argument("amount", type=float)
    add_p.add_argument("category", type=str)
    add_p.add_argument("-n", "--note", default="")

    sub.add_parser("list", help="List all transactions")

    del_p = sub.add_parser("delete", help="Delete a transaction by ID")
    del_p.add_argument("id", type=int)

    args = parser.parse_args()
    ledger = Ledger()

    if args.command == "add":
        ledger.add(args.amount, args.category, args.note)
        print(f"Added: {args.amount} [{args.category}]")
    elif args.command == "list":
        for t in ledger.all():
            print(f"  #{t['id']}  {t['date']}  {t['amount']:>8.2f}  {t['category']:<12} {t['note']}")
    elif args.command == "delete":
        ledger.delete(args.id)
        print(f"Deleted #{args.id}")
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
