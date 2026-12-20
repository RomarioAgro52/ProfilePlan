"""Read and compare summary inventories without touching the actual profiles."""
import csv
from decimal import Decimal, ROUND_CEILING
import re


FIELDS = ('folders', 'files', 'gb')


def amount(text):
    """Plain decimal GB, with a dot or comma. Scientific notation is excluded."""
    if not re.fullmatch(r'[0-9]{1,12}([.,][0-9]{1,6})?', text):
        raise ValueError(f'invalid size: {text!r}')
    return Decimal(text.replace(',', '.'))


def load_rows(stream):
    reader = csv.reader(stream, delimiter=';', strict=True)
    if next(reader, []) != ['id', *FIELDS]:
        raise ValueError('expected id;folders;files;gb')
    result = {}
    for row in reader:
        if not row:
            continue
        if len(row) != 4:
            raise ValueError(f'line {reader.line_num}: expected four fields')
        key, dirs, files, gb = (s.strip() for s in row)
        if not key or not key.isprintable() or key in result:
            raise ValueError(f'line {reader.line_num}: missing or duplicate id')
        if not all(re.fullmatch('[0-9]+', x) for x in (dirs, files)):
            raise ValueError(f'line {reader.line_num}: invalid counters')
        result[key] = (int(dirs), int(files), amount(gb))
    if not result:
        raise ValueError('empty inventory')
    return result


def capacity(items, reserve):
    if not 0 <= reserve <= 100:
        raise ValueError('reserve must be in 0..100')
    total = sum(v[2] for v in items.values())
    return (total * (100 + reserve) / 100).quantize(Decimal('0.01'), rounding=ROUND_CEILING)


def compare(source, packages):
    changes = []
    for key in sorted(source.keys() | packages.keys()):
        if key not in packages:
            changes.append(f'{key}: missing')
        elif key not in source:
            changes.append(f'{key}: extra')
        else:
            for field, a, b in zip(FIELDS, source[key], packages[key]):
                if a != b:
                    changes.append(f'{key}: {field} {a} -> {b}')
    return changes
