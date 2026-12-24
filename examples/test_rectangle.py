from unittest import TestCase

from .rectangle import Rectangle


class RectangleTests(TestCase):
    def test_order_and_repeat_iteration(self):
        rectangle = Rectangle(10, 5)
        expected = [{"length": 10}, {"width": 5}]
        self.assertEqual(list(rectangle), expected)
        self.assertEqual(list(rectangle), expected)

    def test_both_dimensions_required(self):
        with self.assertRaises(TypeError):
            Rectangle(10)
        with self.assertRaises(TypeError):
            Rectangle(width=5)

    def test_rejects_non_integers(self):
        for dimensions in [("10", 5), (10, 5.0), (True, 5)]:
            with self.subTest(dimensions=dimensions), self.assertRaises(TypeError):
                Rectangle(*dimensions)
