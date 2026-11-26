
def priority_preemptive(processes):

    remaining = {
        p.pid: p.burst_time
        for p in processes
    }

    first_start = {}
    completion_times = {}

    current_time = 0
    completed = 0
    total = len(processes)

    while completed < total:

        available = [
            p for p in processes
            if p.arrival_time <= current_time
            and remaining[p.pid] > 0
        ]

        if not available:
            current_time = min(
                p.arrival_time
                for p in processes
                if remaining[p.pid] > 0
            )
            continue

        p = min(
            available,
            key=lambda p: (
                p.priority,
                p.arrival_time,
                int(p.pid[1:])
            )
        )

        first_start.setdefault(p.pid, current_time)

        # run the selected process for 1 time unit
        remaining[p.pid] -= 1
        current_time += 1

        # Check whether the process has finished
        if remaining[p.pid] == 0:
            completion_times[p.pid] = current_time
            completed += 1

    results = []

    for p in processes:

        completion = completion_times[p.pid]

        turnaround = completion - p.arrival_time
        waiting = turnaround - p.burst_time

        results.append({
            "PID": p.name,
            "Start": first_start[p.pid],
            "Completion": completion,
            "Waiting": waiting,
            "Turnaround": turnaround
        })

    return results
