from __future__ import annotations

import random
import sys
from timeit import Timer
from typing import List, Callable, Dict, Tuple


# -----------------------------
# 1) Алгоритми сортування
# -----------------------------

def insertion_sort(arr: List[int]) -> List[int]:
    """Сортування вставками. Повертає новий відсортований список."""
    a = arr[:]  # працюємо з копією
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def merge_sort(arr: List[int]) -> List[int]:
    """Сортування злиттям. Повертає новий відсортований список."""
    n = len(arr)
    if n <= 1:
        return arr[:]

    mid = n // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    # злиття
    i = j = 0
    merged: List[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def timsort_sorted(arr: List[int]) -> List[int]:
    """Timsort через built-in sorted()."""
    return sorted(arr)


# -----------------------------
# 2) Генератори наборів даних
# -----------------------------

def gen_random(n: int, seed: int = 0) -> List[int]:
    rnd = random.Random(seed)
    return [rnd.randrange(0, 10 * n) for _ in range(n)]


def gen_sorted(n: int) -> List[int]:
    return list(range(n))


def gen_reversed(n: int) -> List[int]:
    return list(range(n, 0, -1))


def gen_nearly_sorted(n: int, swaps: int = 10, seed: int = 0) -> List[int]:
    """Майже відсортований: беремо відсортований і робимо кілька випадкових перестановок."""
    rnd = random.Random(seed)
    a = list(range(n))
    for _ in range(min(swaps, n)):
        i = rnd.randrange(n)
        j = rnd.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a


def gen_few_unique(n: int, unique: int = 10, seed: int = 0) -> List[int]:
    """Багато повторів (малий набір унікальних значень)."""
    rnd = random.Random(seed)
    return [rnd.randrange(unique) for _ in range(n)]


# -----------------------------
# 3) Бенчмарк timeit
# -----------------------------

SortFn = Callable[[List[int]], List[int]]


def bench_one(sort_fn: SortFn, data: List[int], repeats: int) -> float:
    """
    Вимір: беремо один і той самий масив data,
    але всередині кожного виклику сортування функція робить копію (або sorted і так не змінює).
    """
    t = Timer(lambda: sort_fn(data))
    times = t.repeat(repeat=repeats, number=1)
    return min(times)  # стабільніше брати min, ніж average на шумному оточенні


def fmt_seconds(x: float) -> str:
    if x < 1e-3:
        return f"{x*1e6:.1f} µs"
    if x < 1:
        return f"{x*1e3:.2f} ms"
    return f"{x:.3f} s"


def print_table(results: Dict[Tuple[str, int], Dict[str, float]], algos: List[str], cases: List[str], sizes: List[int]) -> None:
    # Заголовки
    for case in cases:
        print("\n" + "=" * 72)
        print(f"CASE: {case}")
        print("=" * 72)
        header = ["n"] + algos
        colw = 16
        print("".join(h.ljust(colw) for h in header))
        print("-" * (colw * len(header)))

        for n in sizes:
            row = [str(n).ljust(colw)]
            times = results[(case, n)]
            for a in algos:
                row.append(fmt_seconds(times[a]).ljust(colw))
            print("".join(row))


def main() -> None:
    # Налаштування (можна змінювати)
    sizes_small_for_insertion = [200, 500, 1000, 2000]
    sizes_big = [10_000, 30_000, 100_000]  # для insertion_sort це може бути дуже повільно
    repeats = 5

    # Алгоритми
    algos: List[Tuple[str, SortFn]] = [
        ("Insertion", insertion_sort),
        ("Merge", merge_sort),
        ("Timsort(sorted)", timsort_sorted),
    ]

    # Набори даних
    cases: List[Tuple[str, Callable[[int], List[int]]]] = [
        ("random", lambda n: gen_random(n, seed=1)),
        ("sorted", gen_sorted),
        ("reversed", gen_reversed),
        ("nearly_sorted", lambda n: gen_nearly_sorted(n, swaps=max(10, n // 1000), seed=1)),
        ("few_unique", lambda n: gen_few_unique(n, unique=20, seed=1)),
    ]

    results: Dict[Tuple[str, int], Dict[str, float]] = {}

    # 1) Малі розміри: всі 3 алгоритми
    for case_name, gen in cases:
        for n in sizes_small_for_insertion:
            data = gen(n)
            results[(case_name, n)] = {}
            for algo_name, fn in algos:
                results[(case_name, n)][algo_name] = bench_one(fn, data, repeats=repeats)

    # 2) Великі розміри: Merge + Timsort (без insertion, щоб не чекати вічність)
    big_algos = [("Merge", merge_sort), ("Timsort(sorted)", timsort_sorted)]
    for case_name, gen in cases:
        for n in sizes_big:
            data = gen(n)
            results[(case_name, n)] = {}
            for algo_name, fn in big_algos:
                results[(case_name, n)][algo_name] = bench_one(fn, data, repeats=repeats)

    # Вивід
    print("\nSMALL SIZES (Insertion + Merge + Timsort)")
    print_table(
        results,
        algos=[a for a, _ in algos],
        cases=[c for c, _ in cases],
        sizes=sizes_small_for_insertion
    )

    print("\n\nBIG SIZES (Merge + Timsort only)")
    print_table(
        results,
        algos=["Merge", "Timsort(sorted)"],
        cases=[c for c, _ in cases],
        sizes=sizes_big
    )

    print("\n\nВИСНОВКИ (коротко):")
    print("- Insertion Sort має O(n^2) у середньому/гіршому випадку → швидко деградує на великих n.")
    print("- Merge Sort має O(n log n) стабільно → добре масштабується, але має накладні витрати на рекурсію/злиття.")
    print("- Timsort (sorted) використовує runs + insertion на малих ділянках + merge-стратегії →")
    print("  дуже швидкий на реальних даних, особливо на 'sorted' / 'nearly_sorted' та з повторями.")
    print("  Тому в Python майже завжди вигідніше використовувати built-in сортування.")


if __name__ == "__main__":
    # Щоб рекурсія merge_sort не впала на дуже великих списках у деяких середовищах
    sys.setrecursionlimit(1_000_000)
    main()
