import threading

from django.db import transaction
from django.dispatch import Signal, receiver
from django.test import SimpleTestCase, TransactionTestCase

from .models import Entry


class DispatchTests(SimpleTestCase):
    def test_q1_send_waits_for_receiver(self):
        signal = Signal()
        events = ["before send"]

        @receiver(signal)
        def handle(sender, **kwargs):
            events.append("receiver started")
            events.append("receiver finished")
            return "done"

        responses = signal.send(sender=type(self))
        events.append("after send")
        print("Q1:", " -> ".join(events))
        self.assertEqual(responses, [(handle, "done")])
        self.assertEqual(events, [
            "before send", "receiver started", "receiver finished", "after send"
        ])

    def test_q2_receiver_uses_callers_thread(self):
        signal = Signal()

        @receiver(signal)
        def identify_thread(sender, **kwargs):
            return threading.current_thread()

        caller = threading.current_thread()
        [(_, handler_thread)] = signal.send(sender=type(self))
        print(f"Q2: caller={caller.ident}, receiver={handler_thread.ident}")
        self.assertIs(caller, handler_thread)


class ForcedRollback(Exception):
    pass


class TransactionTests(TransactionTestCase):
    # TransactionTestCase lets us observe real autocommit and rollback.
    def sources(self):
        return list(Entry.objects.order_by("pk").values_list("source", flat=True))

    def test_q3_atomic_rolls_back_both_writes(self):
        with self.assertRaises(ForcedRollback):
            with transaction.atomic():
                Entry.objects.create(source="caller")
                self.assertEqual(self.sources(), ["caller", "receiver"])
                print("Q3 inside atomic:", self.sources())
                raise ForcedRollback

        print("Q3 after rollback:", self.sources())
        self.assertEqual(self.sources(), [])

    def test_q3_autocommit_keeps_both_writes(self):
        self.assertTrue(transaction.get_autocommit())
        with self.assertRaises(ForcedRollback):
            Entry.objects.create(source="caller")
            raise ForcedRollback

        print("Q3 after exception in autocommit:", self.sources())
        self.assertEqual(self.sources(), ["caller", "receiver"])
