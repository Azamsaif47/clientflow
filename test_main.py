import unittest
from main import validate_lines


class ValidationTests(unittest.TestCase):
    def test_required_fields(self):
        result = list(validate_lines(['{"id": 0}', '{}', '[]'], ['id']))
        self.assertEqual([r['valid'] for r in result], [True, False, False])
        self.assertEqual(result[-1]['line'], 3)

    def test_strict_json(self):
        result = list(validate_lines(['', '{oops}', 'NaN', 'Infinity', 'null']))
        self.assertEqual([r['valid'] for r in result], [False, False, False, False, True])

    def test_empty_stream(self):
        self.assertEqual(list(validate_lines([])), [])
