import unittest
from src.fusionmind.model import simulate

class SimulatorTests(unittest.TestCase):
    def test_reproducible(self):
        self.assertTrue(simulate(70).equals(simulate(70)))

    def test_bounds(self):
        frame = simulate(100, disturbance=True)
        self.assertTrue(frame["response"].between(0, 100).all())
        self.assertTrue(frame["command"].between(0, 100).all())

    def test_disturbance_changes_curve(self):
        a, b = simulate(70, False), simulate(70, True)
        self.assertFalse(a["response"].equals(b["response"]))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate(101)
        with self.assertRaises(ValueError):
            simulate(50, steps=0)

if __name__ == "__main__":
    unittest.main()
