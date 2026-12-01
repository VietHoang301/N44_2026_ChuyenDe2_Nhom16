"""Integration tests for actual demo calculation and HTTP response handling."""
import unittest
from unittest.mock import MagicMock
from urllib.parse import urlencode
from web_demo import render, Handler

class DemoTests(unittest.TestCase):
    def test_all_problems_and_variants(self):
        for problem in ('Benchmark', 'TSP', 'WSN'):
            for method in ('GA', 'AGA', 'AGA-R'):
                with self.subTest(problem=problem, method=method):
                    query = {k: [str(v)] for k, v in dict(problem=problem, method=method, n=8, P=8, G=3, rounds=4, seed=7).items()}
                    html = render(query)
                    self.assertIn(f'{problem} · {method}', html)
                    self.assertEqual(html.count('data:image/png;base64,'), 2)
                    self.assertIn('seed=7', html)

    def test_invalid_configuration(self):
        with self.assertRaises(ValueError):
            render({'problem': ['invalid']})

    def test_handler_responses(self):
        # Exercise HTTP handler directly, without binding a port in sandbox.
        for path, status in [('/?problem=TSP&n=8&P=8&G=3', 200), ('/?method=bad', 400), ('/missing', 404)]:
            handler = MagicMock()
            handler.path = path
            Handler.do_GET(handler)
            if status == 200:
                handler.send_response.assert_called_once_with(200)
                self.assertIn(b'GA Optimization Studio', handler.wfile.write.call_args.args[0])
            else:
                self.assertEqual(handler.send_error.call_args.args[0], status)

if __name__ == '__main__':
    unittest.main()
