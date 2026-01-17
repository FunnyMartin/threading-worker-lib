# src/threading_worker/worker_pool.py

import threading
import time
from queue import Queue

from .signals import JOB_SENTINEL
from .task_handler import TaskHandler


class WorkerPool:
    """
    Generic thread-based worker pool for parallel task processing.

    The WorkerPool manages a fixed number of worker threads that consume tasks
    from a shared queue and process them using a provided TaskHandler.

    The pool is domain-agnostic and can be reused for networking, background jobs,
    batch processing, or any task-based workload.
    """

    def __init__(self, handler: TaskHandler, max_workers: int, queue_size: int = 0):
        """
        Initialize the worker pool.

        :param handler: TaskHandler implementation that processes individual tasks
        :param max_workers: Number of worker threads to spawn
        :param queue_size: Optional maximum size of the task queue (0 = unlimited)
        """
        self.handler = handler
        self.task_queue = Queue(maxsize=queue_size)

        self.max_workers = max_workers
        self.workers: list[threading.Thread] = []

        self.active_workers = 0
        self.active_lock = threading.Lock()

    def submit(self, task):
        """
        Submit a task to be processed by the worker pool.

        This method blocks if the queue is full.

        :param task: Arbitrary task object understood by the TaskHandler
        """
        self.task_queue.put(task)

    def _worker_loop(self, wid: int):
        """
        Internal worker loop executed by each thread.

        Workers continuously pull tasks from the queue and delegate processing
        to the TaskHandler. Shutdown is triggered via a sentinel object.
        """
        while True:
            task = self.task_queue.get()

            if task is JOB_SENTINEL:
                self.task_queue.task_done()
                break

            with self.active_lock:
                self.active_workers += 1

            try:
                self.handler.handle(task)
            finally:
                with self.active_lock:
                    self.active_workers -= 1
                self.task_queue.task_done()

    def start(self):
        """
        Start the worker pool.

        Spawns worker threads and begins task processing.
        """
        for i in range(self.max_workers):
            t = threading.Thread(
                target=self._worker_loop,
                args=(i + 1,),
                daemon=False
            )
            t.start()
            self.workers.append(t)

    def wait_until_done(self, poll_interval: float = 0.1):
        """
        Block until all submitted tasks are processed.

        The method waits until the task queue is empty and no workers
        are actively processing tasks.

        :param poll_interval: Time in seconds between state checks
        """
        while True:
            time.sleep(poll_interval)
            with self.active_lock:
                active = self.active_workers
            if self.task_queue.empty() and active == 0:
                break

    def shutdown(self):
        """
        Gracefully shut down the worker pool.

        Signals all workers to terminate and waits for them to finish.
        """
        for _ in self.workers:
            self.task_queue.put(JOB_SENTINEL)

        for t in self.workers:
            t.join()
