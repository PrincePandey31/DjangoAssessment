# Django signals and an iterable Rectangle

## Run the seven tests

From the extracted folder containing manage.py, use Python 3.12 and PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py test -v 2
```

On Linux or macOS, replace the interpreter path with .venv/bin/python.
Django creates a temporary SQLite database, applies the migration and removes the database after the tests. No server is required.

The examples use synchronous Python functions and Signal.send(). Django also supports asynchronous receivers and asend(), where thread behavior can differ.

## 1. Does the caller wait?

Yes. In examples/test_signals.py, test_q1_send_waits_for_receiver checks two things. The receiver finishes before the next caller instruction records "after send", and send() returns the receiver's actual result.

```python
responses = signal.send(sender=type(self))
events.append("after send")
self.assertEqual(responses, [(handle, "done")])
self.assertEqual(events, [
    "before send", "receiver started", "receiver finished", "after send"
])
```

## 2. Does the receiver run on the same thread?

Yes for this synchronous call. The receiver returns its thread object. The test compares object identity, so matching thread names alone cannot pass the test.

```python
@receiver(signal)
def identify_thread(sender, **kwargs):
    return threading.current_thread()

caller = threading.current_thread()
[(_, handler_thread)] = signal.send(sender=type(self))
self.assertIs(caller, handler_thread)
```

## 3. Do both writes share a transaction?

Yes when the caller has an active transaction and the receiver uses the same database connection. Sending a signal does not start a transaction. By default Django uses autocommit.

In examples/signals.py, a post_save receiver inserts a second Entry using the database alias supplied by Django. The source check prevents recursive inserts. In the test below, sources() reads the rows in insertion order.

```python
with self.assertRaises(ForcedRollback):
    with transaction.atomic():
        Entry.objects.create(source="caller")
        self.assertEqual(self.sources(), ["caller", "receiver"])
        raise ForcedRollback

self.assertEqual(self.sources(), [])
```

Checking both rows before the exception rules out a receiver that never ran. The control test repeats the exception outside atomic(). Both rows remain because their inserts already committed. TransactionTestCase lets the control run without the enclosing transaction used by Django's TestCase.

## Iterable Rectangle

The implementation is in examples/rectangle.py. Each call to __iter__ starts a new generator. Both dimensions are required integers. Booleans are rejected.

```python
from examples.rectangle import Rectangle

for dimension in Rectangle(10, 5):
    print(dimension)
# {'length': 10}
# {'width': 5}
```

## References

- [Django signal dispatch](https://docs.djangoproject.com/en/5.2/topics/signals/)
- [Transactions and autocommit](https://docs.djangoproject.com/en/5.2/topics/db/transactions/)
