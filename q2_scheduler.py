from collections import defaultdict
from heapq import heappush
from heapq import heappop, heappush


def initialize_tasks(tasks):
    remaining = {}
    dependents = defaultdict(list)
    ready = []

    for task_id, duration, priority, deps in tasks:
        remaining[task_id] = len(deps)

        for dependency_id in deps:
            dependents[dependency_id].append(task_id)

        if not deps:
            heappush(ready, (-priority, task_id, duration))

    return remaining, dependents, ready

def schedule_tasks(W, tasks):
    remaining, dependents, ready = initialize_tasks(tasks)
    task_details = {
        task_id: (priority, duration)
        for task_id, duration, priority, _ in tasks
    }

    free_workers = list(range(W))
    running = []
    schedule = []
    time = 0

    while ready or running:
        while ready and free_workers:
            _, task_id, duration = heappop(ready)
            worker = heappop(free_workers)

            schedule.append((task_id, time, worker))
            heappush(running, (time + duration, worker, task_id))

        time = running[0][0]

        while running and running[0][0] == time:
            _, worker, finished_task = heappop(running)
            heappush(free_workers, worker)

            for task_id in dependents[finished_task]:
                remaining[task_id] -= 1
                if remaining[task_id] == 0:
                    priority, duration = task_details[task_id]
                    heappush(ready, (-priority, task_id, duration))

    schedule.sort(key=lambda entry: (entry[1], entry[0]))
    return time, schedule

if __name__ == "__main__":
    tasks = [
        (1, 3, 5, []),
        (2, 2, 1, [1]),
        (3, 4, 9, [1]),
    ]
    remaining, dependents, ready = initialize_tasks(tasks)

    assert remaining == {1: 0, 2: 1, 3: 1}
    assert dependents[1] == [2, 3]
    assert ready == [(-5, 1, 3)]
    print("Scheduler setup checks passed.")

    example = [
        (1, 3, 5, []),
        (2, 2, 1, []),
        (3, 4, 9, [1]),
        (4, 1, 1, [1, 2]),
    ]

    assert schedule_tasks(2, example) == (
        7,
        [(1, 0, 0), (2, 0, 1), (3, 3, 0), (4, 3, 1)],
    )

    simultaneous = [
        (1, 2, 5, []),
        (2, 2, 5, []),
        (3, 1, 1, [1]),
        (4, 1, 9, [2]),
    ]

    assert schedule_tasks(2, simultaneous) == (
        3,
        [(1, 0, 0), (2, 0, 1), (3, 2, 1), (4, 2, 0)],
    )

    print("Scheduler checks passed.")