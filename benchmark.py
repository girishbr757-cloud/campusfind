import random
import time

from dsa import (
    CampusFindEngine,
    ClaimRecord,
    ItemRecord,
    bubble_sort,
    insertion_sort,
    linear_search,
    suggest_matches,
)


SAMPLE_NAMES = [
    "Black Wallet",
    "Hydro Flask Water Bottle",
    "TI-84 Plus Calculator",
    "AirPods Pro",
    "Student ID Card",
    "Blue Umbrella",
    "USB-C Laptop Charger",
    "Silver Keychain",
    "Navy Backpack",
    "Data Structures Textbook",
    "Red Zip Hoodie",
    "Kindle Paperwhite",
]

SAMPLE_CATEGORIES = [
    "Electronics",
    "Wallets & IDs",
    "Bottles & Gear",
    "Keys",
    "Bags & Backpacks",
    "Books & Notes",
    "Accessories",
    "Clothing",
]

SAMPLE_LOCATIONS = [
    "Main Library",
    "Engineering Hall",
    "Student Union",
    "Campus Gym",
    "Science Building",
    "Cafeteria",
    "North Dorm",
    "Arts Center",
]


class BenchmarkRow:
    def __init__(self, operation, size, time_ms, comparisons, time_complexity, space_complexity):
        self.operation = operation
        self.size = size
        self.time_ms = round(time_ms, 4)
        self.comparisons = comparisons
        self.time_complexity = time_complexity
        self.space_complexity = space_complexity


def build_synthetic_dataset(size, seed_value=42):
    rng = random.Random(seed_value + size)
    items = []
    for i in range(1, size + 1):
        name = SAMPLE_NAMES[rng.randrange(len(SAMPLE_NAMES))] + " #" + str((i % 15) + 1)
        category = SAMPLE_CATEGORIES[rng.randrange(len(SAMPLE_CATEGORIES))]
        location = SAMPLE_LOCATIONS[rng.randrange(len(SAMPLE_LOCATIONS))]
        day = rng.randint(1, 28)
        month = rng.randint(10, 12)
        day_str = ("0" + str(day)) if day < 10 else str(day)
        item_date = "2026-" + str(month) + "-" + day_str
        item_type = "lost" if (i % 3 == 0) else "found"
        items.append(
            ItemRecord(
                i,
                name,
                category,
                "Synthetic item record",
                location,
                item_date,
                item_type,
                "open",
            )
        )
    rng.shuffle(items)
    return items


def benchmark_size(size):
    items = build_synthetic_dataset(size)
    engine = CampusFindEngine()
    for rec in items:
        engine.add_record(rec)
    rows = []

    target_item = items[size // 2]
    miss_query = "NonExistentItemXYZ"

    repeats = 10
    start = time.perf_counter()
    last_cmp = 0
    for _ in range(repeats):
        res_hit = linear_search(engine.records, target_item.name, field="name")
        last_cmp = res_hit.comparisons
    elapsed = ((time.perf_counter() - start) * 1000.0) / repeats
    rows.append(
        BenchmarkRow(
            "Linear Search (Name Hit)",
            size,
            elapsed,
            last_cmp,
            "Best O(1), Avg O(n), Worst O(n)",
            "O(1) aux",
        )
    )

    start = time.perf_counter()
    for _ in range(repeats):
        res_miss = linear_search(engine.records, miss_query, field="all")
        last_cmp = res_miss.comparisons
    elapsed = ((time.perf_counter() - start) * 1000.0) / repeats
    rows.append(
        BenchmarkRow(
            "Linear Search (Miss)",
            size,
            elapsed,
            last_cmp,
            "Best O(n), Avg O(n), Worst O(n)",
            "O(1) aux",
        )
    )

    hash_repeats = 100
    start = time.perf_counter()
    for _ in range(hash_repeats):
        _, last_cmp = engine.get_by_id(target_item.id)
    elapsed = ((time.perf_counter() - start) * 1000.0) / hash_repeats
    rows.append(
        BenchmarkRow(
            "Hash Table Lookup (ID)",
            size,
            elapsed,
            last_cmp,
            "Avg O(1), Worst O(n)",
            "O(n)",
        )
    )

    start = time.perf_counter()
    for _ in range(hash_repeats):
        _, last_cmp = engine.get_by_normalized_name(target_item.name)
    elapsed = ((time.perf_counter() - start) * 1000.0) / hash_repeats
    rows.append(
        BenchmarkRow(
            "Hash Table Lookup (Name)",
            size,
            elapsed,
            last_cmp,
            "Avg O(1), Worst O(n)",
            "O(n)",
        )
    )

    sort_repeats = 3 if size >= 500 else 5
    start = time.perf_counter()
    for _ in range(sort_repeats):
        b_name = bubble_sort(items, field="name")
    elapsed = ((time.perf_counter() - start) * 1000.0) / sort_repeats
    rows.append(
        BenchmarkRow(
            "Bubble Sort (Name)",
            size,
            elapsed,
            b_name.comparisons,
            "Best O(n), Avg O(n^2), Worst O(n^2)",
            "O(1) aux",
        )
    )

    start = time.perf_counter()
    for _ in range(sort_repeats):
        i_name = insertion_sort(items, field="name")
    elapsed = ((time.perf_counter() - start) * 1000.0) / sort_repeats
    rows.append(
        BenchmarkRow(
            "Insertion Sort (Name)",
            size,
            elapsed,
            i_name.comparisons,
            "Best O(n), Avg O(n^2), Worst O(n^2)",
            "O(1) aux",
        )
    )

    start = time.perf_counter()
    for _ in range(sort_repeats):
        b_date = bubble_sort(items, field="date")
    elapsed = ((time.perf_counter() - start) * 1000.0) / sort_repeats
    rows.append(
        BenchmarkRow(
            "Bubble Sort (Date)",
            size,
            elapsed,
            b_date.comparisons,
            "Best O(n), Avg O(n^2), Worst O(n^2)",
            "O(1) aux",
        )
    )

    start = time.perf_counter()
    for _ in range(sort_repeats):
        i_date = insertion_sort(items, field="date")
    elapsed = ((time.perf_counter() - start) * 1000.0) / sort_repeats
    rows.append(
        BenchmarkRow(
            "Insertion Sort (Date)",
            size,
            elapsed,
            i_date.comparisons,
            "Best O(n), Avg O(n^2), Worst O(n^2)",
            "O(1) aux",
        )
    )

    lost_sample = None
    for rec in items:
        if rec.type == "lost":
            lost_sample = rec
            break
    if lost_sample is not None:
        start = time.perf_counter()
        for _ in range(repeats):
            _, last_cmp, _ = suggest_matches(lost_sample, engine.category_index)
        elapsed = ((time.perf_counter() - start) * 1000.0) / repeats
        rows.append(
            BenchmarkRow(
                "Category Index Match",
                size,
                elapsed,
                last_cmp,
                "Avg O(1 + k^2), Worst O(n^2)",
                "O(n)",
            )
        )

    stack_ops = size
    start = time.perf_counter()
    for idx in range(stack_ops):
        engine.undo_stack.push(items[idx])
    for _ in range(stack_ops):
        engine.undo_stack.pop()
    elapsed = ((time.perf_counter() - start) * 1000.0) / (stack_ops * 2)
    rows.append(
        BenchmarkRow(
            "Undo Stack Push/Pop (per op)",
            size,
            elapsed,
            0,
            "O(1) per push/pop",
            "O(n)",
        )
    )

    start = time.perf_counter()
    for idx in range(stack_ops):
        engine.claim_queue.enqueue(
            ClaimRecord(idx + 1, items[idx].id, "User", "u@campus.edu", "Proof", "pending", "2026-12-27")
        )
    for _ in range(stack_ops):
        engine.claim_queue.dequeue()
    elapsed = ((time.perf_counter() - start) * 1000.0) / (stack_ops * 2)
    rows.append(
        BenchmarkRow(
            "Claim Queue Enqueue/Dequeue (per op)",
            size,
            elapsed,
            0,
            "O(1) per op",
            "O(n)",
        )
    )

    return rows


def run_all_benchmarks(sizes=None):
    target_sizes = sizes if sizes is not None else [50, 100, 500]
    all_rows = []
    for sz in target_sizes:
        size_rows = benchmark_size(sz)
        for row in size_rows:
            all_rows.append(row)
    return all_rows


if __name__ == "__main__":
    results = run_all_benchmarks([50, 100, 500])
    print("Operation | N | Time (ms) | Comparisons | Time Complexity | Space")
    print("-" * 92)
    for row in results:
        print(
            row.operation
            + " | "
            + str(row.size)
            + " | "
            + str(row.time_ms)
            + " | "
            + str(row.comparisons)
            + " | "
            + row.time_complexity
            + " | "
            + row.space_complexity
        )
