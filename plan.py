"""Command-line preflight check for two profile inventories."""
import argparse
import csv
from pathlib import Path
import sys

from inventory import amount, capacity, compare, load_rows


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return load_rows(stream)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('--free', required=True, help='free space in decimal GB')
    cli.add_argument('--packages', type=Path, help='optional inventory for comparison')
    cli.add_argument('--reserve', type=int, default=20, help='integer percentage, default: 20')
    args = cli.parse_args(argv)
    try:
        free = amount(args.free)
        source = read(args.source)
        needed = capacity(source, args.reserve)
        changes = compare(source, read(args.packages)) if args.packages else []
    except (ValueError, OSError, csv.Error) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 2
    folders, files, sizes = zip(*source.values())
    print(f'Profiles: {len(source)}   Folders: {sum(folders)}   Files: {sum(files)}')
    print(f'Total: {sum(sizes):.6f} GB   Reserve: {args.reserve}%   Required: {needed:.2f} GB')
    if free < needed:
        print(f'SHORT {needed - free:.2f} GB (free: {free} GB)')
    else:
        print(f'SPACE OK (free: {free} GB, margin: {free - needed:.2f} GB)')
    if args.packages:
        for line in changes:
            print(line)
        print(f'DIFFERENCES: {len(changes)}' if changes else 'COUNTERS MATCH')
    return int(bool(changes) or free < needed)


if __name__ == '__main__':
    sys.exit(main())
