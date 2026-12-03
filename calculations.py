"""
defne - calculations.py
Brain OS - CPU Scheduling Calculations & Display Module
"""

from collections import deque


def calculate_turnaround_time(completion_time, arrival_time):
    # Geri dönüş süresini (turnaround) hesaplayan fonksiyon.
    return completion_time - arrival_time


def calculate_waiting_time(turnaround_time, burst_time):
    # Bekleme süresini hesaplar.
    return turnaround_time - burst_time


def average_waiting_time(results):
    if not results:
        return 0
    return sum(r["Waiting"] for r in results) / len(results)


def average_turnaround_time(results):
    if not results:
        return 0
    return sum(r["Turnaround"] for r in results) / len(results)


def cpu_utilization(processes, results):
    if not results:
        return 0
    total_burst = sum(p.burst_time for p in processes)
    max_completion = max(r["Completion"] for r in results)
    if max_completion == 0:
        return 0
    return (total_burst / max_completion) * 100


def throughput(processes, results):
    if not results:
        return 0
    max_completion = max(r["Completion"] for r in results)
    if max_completion == 0:
        return 0
    return len(processes) / max_completion


# ----------------------------------------------------------------------
# Timeline (Gantt) yardımcıları
# Preemptive algoritmalarda bir process kesilip sonra devam edebildiği için
# results içindeki tek "Start/Completion" yeterli değil. Bu fonksiyonlar
# CPU'nun gerçek çalışma dilimlerini [(isim, başlangıç, bitiş), ...] olarak üretir.
# ----------------------------------------------------------------------

def _pid_key(pid):
    # "T3" / "P3" -> 3. Sayıya çevrilemezse metin olarak karşılaştırılır.
    try:
        return (0, int(pid[1:]))
    except (ValueError, TypeError, IndexError):
        return (1, str(pid))


def _merge_slices(slices):
    # Arka arkaya gelen aynı process dilimlerini tek blokta birleştirir.
    merged = []
    for name, start, end in slices:
        if merged and merged[-1][0] == name and merged[-1][2] == start:
            merged[-1] = (name, merged[-1][1], end)
        else:
            merged.append((name, start, end))
    return merged


def priority_preemptive_timeline(processes):
    """Preemptive Priority için çalışma dilimleri (priority_preemptive.py ile aynı kurallar)."""
    remaining = {p.pid: p.burst_time for p in processes}
    slices = []
    current_time = 0
    completed = 0
    total = len(processes)

    while completed < total:
        available = [
            p for p in processes
            if p.arrival_time <= current_time and remaining[p.pid] > 0
        ]

        if not available:
            current_time = min(
                p.arrival_time for p in processes if remaining[p.pid] > 0
            )
            continue

        p = min(
            available,
            key=lambda p: (p.priority, p.arrival_time, _pid_key(p.pid))
        )

        slices.append((p.name, current_time, current_time + 1))
        remaining[p.pid] -= 1
        current_time += 1

        if remaining[p.pid] == 0:
            completed += 1

    return _merge_slices(slices)


def round_robin_timeline(processes, quantum):
    """Round Robin için çalışma dilimleri (round_robin.py ile aynı kuyruk kuralları)."""
    ordered = sorted(processes, key=lambda p: p.arrival_time)
    remaining = {p.pid: p.burst_time for p in ordered}
    ready = deque()
    slices = []
    current_time = 0
    next_index = 0

    while next_index < len(ordered) or ready:
        if not ready:
            current_time = max(current_time, ordered[next_index].arrival_time)
            while (
                next_index < len(ordered)
                and ordered[next_index].arrival_time <= current_time
            ):
                ready.append(ordered[next_index])
                next_index += 1

        p = ready.popleft()
        run_time = min(quantum, remaining[p.pid])
        slices.append((p.name, current_time, current_time + run_time))
        current_time += run_time
        remaining[p.pid] -= run_time

        while (
            next_index < len(ordered)
            and ordered[next_index].arrival_time <= current_time
        ):
            ready.append(ordered[next_index])
            next_index += 1

        if remaining[p.pid] > 0:
            ready.append(p)

    return _merge_slices(slices)


def timeline_from_results(results):
    # Non-preemptive algoritmalar (FCFS, SJF, Priority) için: Start'a göre sıralı tek blok.
    return [
        (r["PID"], r.get("Start", 0), r.get("Completion", 0))
        for r in sorted(results, key=lambda r: r.get("Start", 0))
    ]


def display_gantt_chart(results, timeline=None):
    print("\nGantt Chart Execution Order:")

    if timeline is None:
        timeline = timeline_from_results(results)

    chart = "|"
    prev_end = 0
    for name, start, end in timeline:
        if start > prev_end:
            chart += f" IDLE ({prev_end}-{start}) |"
        chart += f" {name} ({start}-{end}) |"
        prev_end = end
    print(chart)


def display_results(results, processes=None, timeline=None):
    if not results:
        print("No results to display.")
        return

    print("\n" + "=" * 65)
    print("                      SCHEDULING RESULTS")
    print("=" * 65)
    print(
        f"{'PID':<10}{'Start':<10}{'Completion':<15}"
        f"{'Waiting':<12}{'Turnaround':<12}"
    )
    print("-" * 65)

    for r in results:
        print(
            f"{r['PID']:<10}{r.get('Start', 0):<10}{r['Completion']:<15}"
            f"{r['Waiting']:<12}{r['Turnaround']:<12}"
        )

    print("-" * 65)
    print(f"Average Waiting Time:    {average_waiting_time(results):.2f}")
    print(f"Average Turnaround Time: {average_turnaround_time(results):.2f}")

    if processes:
        print(f"CPU Utilization:         {cpu_utilization(processes, results):.2f}%")
        print(f"Throughput:              {throughput(processes, results):.2f} processes/unit time")
        display_gantt_chart(results, timeline)

    print("=" * 65)


def compare_all_algorithms(results_dict, processes):
    """
    Tüm algoritmaların performansını tek bir tabloda karşılaştırır.
    """
    print("\n" + "=" * 60)
    print("           ALGORITHM PERFORMANCE COMPARISON")
    print("=" * 60)
    print(f"{'Algorithm':<20}{'Avg Waiting':<18}{'Avg Turnaround':<18}")
    print("-" * 60)

    best_algo = None
    min_avg_wait = float('inf')

    for algo_name, res in results_dict.items():
        avg_wait = average_waiting_time(res)
        avg_turn = average_turnaround_time(res)
        print(f"{algo_name:<20}{avg_wait:<18.2f}{avg_turn:<18.2f}")

        if avg_wait < min_avg_wait:
            min_avg_wait = avg_wait
            best_algo = algo_name

    print("-" * 60)
    print(f" Best Algorithm (Lowest Waiting Time): {best_algo}")
    print("=" * 60)


def safe_int_input(prompt):
    """
    Kullanıcı yanlışlıkla harf veya geçersiz değer girerse programın
    çökmesini önleyen güvenli girdi alma fonksiyonu.
    """
    while True:
        try:
            val = int(input(prompt))
            if val < 0:
                print("Lütfen negatif olmayan bir sayı girin!")
                continue
            return val
        except ValueError:
            print("Geçersiz girdi! Lütfen sadece tam sayı girin.")