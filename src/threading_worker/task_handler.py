#src/threading_worker/task_handler.py


from abc import ABC, abstractmethod

class TaskHandler(ABC):
    """
    Defines how a single task is processed by a worker.
    """

    @abstractmethod
    def handle(self, task):
        pass