# threading-worker-lib

**Author:** Martin Šilar  
**School:** SPŠE Ječná  
**Type:** Reusable concurrency library  
**Language:** Python  

---

## Overview

`threading-worker-lib` is a **generic thread-based worker pool library** designed for reuse across multiple projects.

The library provides:

- reusable worker pool abstraction
- thread-safe task queue handling
- graceful startup and shutdown
- clear separation between task execution and threading logic

The library is intentionally **domain-agnostic** and contains:

- no business logic
- no networking code
- no persistence logic

It focuses purely on **concurrency infrastructure**.

---

## Code Reuse Origin

This library is a **generalized reuse** of multithreading and worker coordination logic
originally implemented in the following project:

- Original repository:  
  [Webcrawler (origin source)](https://github.com/FunnyMartin/webcrawler)

### Reused concepts and code

The following concepts were extracted and generalized:

- worker thread lifecycle management
- shared task queue pattern
- active worker tracking
- sentinel-based graceful shutdown

### Refactoring performed

The original crawler-specific implementation was:

- decoupled from crawling logic
- stripped of HTTP, parsing, and domain code
- generalized to arbitrary task processing
- split into clean interfaces

This provides **explicit and verifiable code reuse**.

---

## Project Structure

``` text
threading-worker-lib/
├── README.md
└── src/
    └── threading_worker/
        ├── __init__.py
        ├── worker_pool.py
        ├── task_handler.py
        └── signals.py
```

---

## Core Concepts

### WorkerPool

`WorkerPool` manages a fixed number of worker threads that process tasks
from a shared queue.

It is responsible for:

- starting worker threads
- dispatching tasks
- tracking active workers
- graceful shutdown

### TaskHandler

Task execution is delegated to a `TaskHandler` implementation.

This keeps threading infrastructure independent from business logic.

---

## Basic Usage

### 1. Implement a TaskHandler

```python
from threading_worker.task_handler import TaskHandler

class PrintTaskHandler(TaskHandler):
    def handle(self, task):
        print(task)
```

---

### 2. Create and start a worker pool

```python
from threading_worker.worker_pool import WorkerPool

handler = PrintTaskHandler()
pool = WorkerPool(handler, max_workers=4)

pool.start()
```

---

### 3. Submit tasks

```python
for i in range(10):
    pool.submit(f"Task {i}")
```

---

### 4. Wait for completion and shut down

```python
pool.wait_until_done()
pool.shutdown()
```

---

## Design Goals

- reusable concurrency infrastructure
- clear lifecycle management
- predictable shutdown behavior
- minimal API surface
- easy integration into existing projects

---

## Intended Usage

This library is suitable for:

- background workers
- network servers
- batch processing
- job queues
- educational projects

It is **not** tied to any specific application.

---

## License

MIT License © 2026 Martin Šilar
