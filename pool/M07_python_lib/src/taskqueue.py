import uuid
import time
from enum import Enum
from typing import Optional
from dataclasses import dataclass, field


class Priority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class Status(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    name: str
    priority: Priority = Priority.MEDIUM
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    status: Status = field(default=Status.PENDING)
    result: Optional[str] = None
    created_at: float = field(default_factory=time.time)


class TaskQueue:
    def __init__(self, max_size: int = 100):
        self._tasks: dict[str, Task] = {}
        self._max_size = max_size

    def add_task(self, name: str, priority: Priority = Priority.MEDIUM) -> Task:
        if len(self._tasks) >= self._max_size:
            raise RuntimeError("Queue is full")
        task = Task(name=name, priority=priority)
        self._tasks[task.id] = task
        return task

    def process(self, handler=None) -> list[Task]:
        pending = [t for t in self._tasks.values() if t.status == Status.PENDING]
        pending.sort(key=lambda t: t.priority.value, reverse=True)
        processed = []
        for task in pending:
            task.status = Status.RUNNING
            try:
                if handler:
                    task.result = handler(task)
                task.status = Status.COMPLETED
            except Exception as e:
                task.status = Status.FAILED
                task.result = str(e)
            processed.append(task)
        return processed

    def get_status(self, task_id: str) -> Optional[Status]:
        task = self._tasks.get(task_id)
        return task.status if task else None

    def get_task(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def remove_completed(self) -> int:
        completed = [tid for tid, t in self._tasks.items() if t.status == Status.COMPLETED]
        for tid in completed:
            del self._tasks[tid]
        return len(completed)

    @property
    def size(self) -> int:
        return len(self._tasks)

    @property
    def pending_count(self) -> int:
        return sum(1 for t in self._tasks.values() if t.status == Status.PENDING)
