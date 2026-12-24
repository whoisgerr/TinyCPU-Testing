import random
import unittest
from test_cpu import TestCPU

if __name__ == '__main__':
    tests = list(unittest.defaultTestLoader.loadTestsFromTestCase(TestCPU))
    random.Random(33).shuffle(tests)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(tests))
    raise SystemExit(0 if result.wasSuccessful() else 1)
