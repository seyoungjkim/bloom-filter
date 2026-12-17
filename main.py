import random
import string
import os
import time
from datetime import datetime
from typing import Iterator

from bloom_filter import BloomFilter


def dedupe_with_bloom_filter(path: str, capacity: int, false_positive_rate: float = 0.0001) -> Iterator[str]:
    bf = BloomFilter(capacity, false_positive_rate)
    with open(path) as f:
        for line in f:
            item = line.rstrip("\n")
            if not bf.contains(item):
                yield item
            bf.add(item)


def dedupe_with_set(path: str) -> Iterator[str]:
    seen: set[str] = set()
    with open(path) as f:
        for line in f:
            item = line.rstrip("\n")
            if item not in seen:
                seen.add(item)
                yield item


def generate_file(path: str, num_unique: int, num_lines: int) -> None:
    words = [
        "".join(random.choices(string.ascii_letters, k=random.randint(4, 500)))
        for _ in range(num_unique)
    ]
    with open(path, "w") as f:
        for _ in range(num_lines):
            f.write(random.choice(words) + "\n")


def benchmark(label: str, gen_fn, log, output_path: str) -> int:
    start = time.perf_counter()
    count = 0
    with open(output_path, "w") as out:
        for item in gen_fn():
            out.write(item + "\n")
            count += 1
    elapsed = time.perf_counter() - start
    tee(f"{label}: {count} unique items in {elapsed:.4f}s", log)
    return count


def tee(msg: str, log) -> None:
    print(msg)
    log.write(msg + "\n")


if __name__ == "__main__":
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    RUN_DIR = f"test_runs/{timestamp}"
    os.makedirs(RUN_DIR)
    DATA_FILE = f"{RUN_DIR}/data.txt"
    LOG_FILE = f"{RUN_DIR}/results.txt"
    NUM_UNIQUE = 500_000
    NUM_LINES = 1_000_000
    FALSE_POSITIVE_RATES = [0.1, 0.01, 0.0001]

    with open(LOG_FILE, "w") as log:
        tee(f"Generating {NUM_LINES:,} lines with {NUM_UNIQUE:,} unique items...", log)
        generate_file(DATA_FILE, NUM_UNIQUE, NUM_LINES)
        tee("Done.\n", log)

        set_count = benchmark("Set (ground truth)", lambda: dedupe_with_set(DATA_FILE), log, f"{RUN_DIR}/deduped_set.txt")
        tee("", log)

        for fpr in FALSE_POSITIVE_RATES:
            fpr_label = f"{fpr:.2%}".replace(".", "_")
            bf_count = benchmark(
                f"Bloom filter (fpr={fpr:.2%})",
                lambda fpr=fpr: dedupe_with_bloom_filter(DATA_FILE, capacity=NUM_LINES, false_positive_rate=fpr),
                log,
                f"{RUN_DIR}/deduped_bloom_{fpr_label}.txt",
            )
            false_negatives = set_count - bf_count
            tee(f"  → missed {false_negatives} items ({false_negatives / set_count:.4%} false negatives)\n", log)

    print(f"\nResults saved to {LOG_FILE}")
