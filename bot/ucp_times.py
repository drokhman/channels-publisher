"""Время выхода постов УЦП на день: 5–6 постов, между соседними 60–90 минут, минуты случайные.

Запуск: python3 bot/ucp_times.py 2026-10-27 [5|6] [ЧЧММ — не раньше этого времени, для текущего дня]  → печатает ЧЧММ через пробел.
Время дня (ЧЧ:ММ) никогда не повторяется: все занятые слоты — в scheduled-ucp/used-times.txt.
Первый пост — 08:00–09:00 по Москве (если этот час занят — ближайшее свободное время позже), последний — не позже 18:45.
"""
import pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
USED = ROOT / "scheduled-ucp" / "used-times.txt"
day = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else random.choice([5, 6])
used = set(USED.read_text().split()) if USED.exists() else set()
lo = int(sys.argv[3][:2]) * 60 + int(sys.argv[3][2:]) if len(sys.argv) > 3 else 8 * 60


def hhmm(x):
    return f"{x // 60:02d}{x % 60:02d}"


def build(ts, shift=0):
    """Подбор с возвратом: свободных минут мало, случайный перебор их не находит."""
    if len(ts) == n:
        return ts
    rng = range(ts[-1] + 60, ts[-1] + 91) if ts else range(lo + shift, lo + shift + 61)
    opts = [x for x in rng if x <= 18 * 60 + 45 and hhmm(x) not in used and x % 60 not in {t % 60 for t in ts}]
    random.shuffle(opts)
    for x in opts:
        res = build(ts + [x], shift)
        if res:
            return res
    return None


ts = None
for shift in range(0, 181, 15):  # часы 08:00–08:59 с 28.12.2026 заняты целиком — сдвигаем начало дня
    ts = build([], shift)
    if ts:
        break
if not ts:
    sys.exit("не нашёл свободных слотов")
hm = [hhmm(x) for x in ts]
USED.write_text("\n".join(sorted(used | set(hm))) + "\n")
print(" ".join(hm))
