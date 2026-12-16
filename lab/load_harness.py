"""Bounded concurrent SQLite workload with duplicate delivery."""
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
from time import perf_counter
from math import ceil
from .ledger import Ledger


def run(count=100, workers=4):
    if type(count) is not int or type(workers) is not int or not 1 <= count <= 10000 or not 1 <= workers <= 16:
        raise ValueError('workload outside bounds')
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'ledger.db'
        seed = Ledger(path)
        seed.close()
        def batch(index):
            ledger = Ledger(path)
            results = []
            try:
                for i in range(index, count * 2, workers):
                    start = perf_counter()
                    accepted = ledger.transfer(str(i % count), 'source', 'target', 1)
                    results.append((accepted, (perf_counter()-start)*1000))
                return results
            finally:
                ledger.close()
        start = perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = [r for batch_result in pool.map(batch, range(workers)) for r in batch_result]
        elapsed = perf_counter()-start
        ledger = Ledger(path)
        try:
            balances = [ledger.balance(a) for a in ('source', 'target')]
            rows = ledger.db.execute('SELECT COUNT(*) FROM entries').fetchone()[0]
        finally:
            ledger.close()
        accepted = sum(a for a, _ in results)
        if (accepted, balances, rows) != (count, [-count, count], count*2):
            raise AssertionError('ledger invariant violated')
        times = sorted(t for _, t in results)
        return dict(accepted=accepted, duplicates=len(results)-accepted, balances=balances, entries=rows, operations_per_second=len(results)/elapsed, **{f'p{p}_ms': times[ceil(len(times)*p/100)-1] for p in (50,95,99)})

def main(argv=None):
    import argparse
    import json
    import platform
    import sqlite3
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=100)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args(argv)
    try:
        result = run(args.count, args.workers)
    except ValueError as exc:
        parser.error(str(exc))
    result.update(count=args.count, workers=args.workers,
                  python=platform.python_version(), sqlite=sqlite3.sqlite_version,
                  platform=platform.platform())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
