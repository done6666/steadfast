import unittest
from datetime import date

from plantlog import log

TODAY = date(2026, 3, 10)


class LogTests(unittest.TestCase):
    def test_due_lists_the_most_overdue_first(self):
        plants = {}
        log.add(plants, "Fern", 3, date(2026, 3, 6))
        log.add(plants, "Cactus", 30, date(2026, 3, 1))
        log.add(plants, "Monstera", 7, date(2026, 3, 3))
        self.assertEqual(log.due(plants, TODAY), [("Fern", 1), ("Monstera", 0)])

    def test_watering_resets_the_count(self):
        plants = {}
        log.add(plants, "Fern", 3, date(2026, 3, 1))
        log.water(plants, "Fern", TODAY, TODAY)
        self.assertEqual(log.due(plants, TODAY), [])

    def test_a_future_date_is_refused(self):
        plants = {}
        log.add(plants, "Fern", 3, TODAY)
        with self.assertRaises(log.LogError):
            log.water(plants, "Fern", date(2026, 3, 11), TODAY)


if __name__ == "__main__":
    unittest.main()
