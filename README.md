# Django Assessment – Signals and Custom Python Classes

## Overview

This project demonstrates the execution behavior of Django signals and the implementation of an iterable custom Python class.

The solutions are implemented within a complete Django project, using automated tests to demonstrate and verify each answer.

## Technologies Used

- Python 3.12
- Django 5.2
- SQLite
- Django ORM
- Django Signals
- Python Threading
- Django Test Framework

## Project Structure

```text
DjangoAssessment/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── urls.py
├── examples/
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py
│   ├── signals.py
│   ├── rectangle.py
│   ├── test_signals.py
│   └── test_rectangle.py
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

# Topic 1 – Django Signals

## Question 1 – Are Django signals executed synchronously or asynchronously by default?

### Answer

Django signals execute synchronously when using the standard `Signal.send()` method with synchronous receivers.

The caller waits for the receiver to complete its execution before continuing to the next statement.

### Implementation

```python
from django.dispatch import Signal, receiver

signal = Signal()
events = ["before send"]

@receiver(signal)
def handle(sender, **kwargs):
    events.append("receiver started")
    events.append("receiver finished")
    return "done"

responses = signal.send(sender=type(self))
events.append("after send")

self.assertEqual(responses, [(handle, "done")])

self.assertEqual(events, [
    "before send",
    "receiver started",
    "receiver finished",
    "after send"
])
```

### Output

```text
before send -> receiver started -> receiver finished -> after send
```

### Explanation

The receiver completes its execution before the caller records the "after send" event. The test also verifies that the receiver's return value is available immediately after `send()` returns.

This demonstrates synchronous execution.

Django also supports asynchronous receivers and asynchronous dispatch through `asend()`.

### Source Code

[View Implementation](examples/test_signals.py)

---

## Question 2 – Do Django signals run in the same thread as the caller?

### Answer

Yes. A synchronous Django signal receiver runs in the same thread as the caller when dispatched using `Signal.send()`.

### Implementation

```python
import threading
from django.dispatch import Signal, receiver

signal = Signal()

@receiver(signal)
def identify_thread(sender, **kwargs):
    return threading.current_thread()

caller = threading.current_thread()

[(_, handler_thread)] = signal.send(sender=type(self))

self.assertIs(caller, handler_thread)
```

### Sample Output

```text
Caller Thread ID   : 8704
Receiver Thread ID : 8704
```

### Explanation

The caller and receiver return the same thread ID.

The implementation also compares their actual thread objects using `assertIs()`, confirming that both execute within the same thread.

Thread IDs may vary between executions.

### Source Code

[View Implementation](examples/test_signals.py)

---

## Question 3 – Do Django signals run in the same database transaction as the caller?

### Answer

Yes, provided the caller has an active database transaction and the synchronous receiver uses the same database connection.

Django signals do not automatically create a new transaction.

By default, Django operates in autocommit mode, where each database operation is committed independently unless an explicit transaction is active.

### Database Model

```python
from django.db import models

class Entry(models.Model):
    source = models.CharField(max_length=20)
```

### Signal Receiver

```python
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Entry

@receiver(post_save, sender=Entry)
def record_receiver_write(
    sender, instance, created, using, **kwargs
):
    if created and instance.source == "caller":
        Entry.objects.using(using).create(
            source="receiver"
        )
```

### Case 1 – Execution Inside a Transaction

```python
with self.assertRaises(ForcedRollback):
    with transaction.atomic():
        Entry.objects.create(source="caller")

        self.assertEqual(
            self.sources(),
            ["caller", "receiver"]
        )

        raise ForcedRollback

self.assertEqual(self.sources(), [])
```

### Output

```text
Inside transaction: ['caller', 'receiver']
After rollback: []
```

### Explanation

The caller creates a database record, which triggers the `post_save` signal. The receiver creates another record.

An exception is intentionally raised to trigger a rollback.

Both records disappear after the rollback, demonstrating that the caller and receiver participated in the same transaction.

### Case 2 – Execution Without an Explicit Transaction

```python
self.assertTrue(transaction.get_autocommit())

with self.assertRaises(ForcedRollback):
    Entry.objects.create(source="caller")
    raise ForcedRollback

self.assertEqual(
    self.sources(),
    ["caller", "receiver"]
)
```

### Output

```text
After exception in autocommit: ['caller', 'receiver']
```

Both records remain because their database operations were already committed.

### Comparison

| Behavior | transaction.atomic() | Autocommit |
|---|---|---|
| Caller creates a record | Yes | Yes |
| Receiver creates a record | Yes | Yes |
| Exception raised | Yes | Yes |
| Caller record rolled back | Yes | No |
| Receiver record rolled back | Yes | No |

The implementation uses `TransactionTestCase` to verify actual database transaction behavior.

### Source Code

- [Database Model](examples/models.py)
- [Signal Receiver](examples/signals.py)
- [Transaction Tests](examples/test_signals.py)

---

# Topic 2 – Custom Classes in Python

## Rectangle Class

### Requirements

- Accept length and width as integer arguments.
- Allow iteration over a Rectangle instance.
- Return length first as a dictionary.
- Return width second as a dictionary.

### Implementation

```python
from collections.abc import Iterator

class Rectangle:

    def __init__(self, length: int, width: int):
        if type(length) is not int or type(width) is not int:
            raise TypeError(
                "length and width must be integers"
            )

        self.length = length
        self.width = width

    def __iter__(self) -> Iterator[dict[str, int]]:
        yield {"length": self.length}
        yield {"width": self.width}
```

### Example Usage

```python
from examples.rectangle import Rectangle

rectangle = Rectangle(10, 5)

for dimension in rectangle:
    print(dimension)
```

### Output

```python
{'length': 10}
{'width': 5}
```

### Explanation

The `__init__()` method initializes and validates the dimensions.

The `__iter__()` method makes the Rectangle instance iterable.

The `yield` keyword returns each dictionary individually while maintaining the required order.

### Complexity

| Operation | Complexity |
|---|---|
| Initialization | O(1) |
| Iteration | O(1) |
| Auxiliary Space | O(1) |

### Source Code

- [Rectangle Implementation](examples/rectangle.py)
- [Rectangle Tests](examples/test_rectangle.py)

---

# Automated Testing

The project includes seven automated tests covering all assessment requirements.

| Test Case | Status |
|---|---|
| Synchronous signal execution | ✅ Passed |
| Same-thread execution | ✅ Passed |
| Transaction rollback | ✅ Passed |
| Autocommit behavior | ✅ Passed |
| Rectangle iteration and ordering | ✅ Passed |
| Required constructor arguments | ✅ Passed |
| Integer type validation | ✅ Passed |

## Run Signal Tests

```bash
python manage.py test examples.test_signals -v 2
```

## Run Rectangle Tests

```bash
python manage.py test examples.test_rectangle -v 2
```

## Run All Tests

```bash
python manage.py test -v 2
```

## Test Results

```text
Found 7 test(s).
System check identified no issues (0 silenced).

Ran 7 tests in 0.016s

OK
```

**Total Tests:** 7  
**Passed:** 7  
**Failed:** 0  
**Tested Django Version:** 5.2.20

---

# References

- [Django Signals Documentation](https://docs.djangoproject.com/en/5.2/topics/signals/)
- [Django Database Transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/)
- [Django Testing Framework](https://docs.djangoproject.com/en/5.2/topics/testing/)
- [Python Iterator Protocol](https://docs.python.org/3/library/stdtypes.html#iterator-types)

---

# Author

**Prince Pandey**

B.Tech – Computer Science and Engineering (Artificial Intelligence)  
Medi-Caps University, Indore

- [GitHub](https://github.com/PrincePandey31)
- [LinkedIn](https://www.linkedin.com/in/prince-pandey-a14b27291)
