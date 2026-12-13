# Начало сгенерированного фрагмента (OpenAI Codex).

import json
import unittest
from fractions import Fraction
from pathlib import Path
from random import Random
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory

from bch import build_bch, read_bch, remainder_matrix, spectrum
from bch_decoder import BCHDecoder
from binary_poly import multiply, remainder, vector
from channel import random_errors
from field import Field, field_from_config
from lfsr import connection_attempts
from linear import decode, encode, parity_check_matrix, syndrome_columns, xor_bits, xor_selected
from linear_files import read_code
from linear_stats import prange_bound, rate_results, simulate_linear


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


class LinearTests(unittest.TestCase):
    def test_simulation_matches_regular_encoder_and_decoder(self):
        generator, leaders = read_code(EXAMPLES / "linear_6_3_code.json")
        columns = syndrome_columns(parity_check_matrix(generator))
        p = Fraction(1, 10)
        rng = Random(2)
        errors = 0
        for _ in range(1000):
            word = encode(f"{rng.getrandbits(3):03b}", generator)
            received = xor_bits(word, random_errors(6, p, rng))
            errors += decode(received, columns, leaders)[2] != word
        self.assertEqual(simulate_linear(generator, leaders, 1000, p, 2), errors)
        self.assertEqual(prange_bound(10, 4, 2), (16, Fraction(15, 2), 160, 1200))
        self.assertEqual(prange_bound(2, 1, 0), (2, 1, 4, 2))
        self.assertEqual(rate_results(2, p, 2), [(1, p)])


class FieldAndBCHTests(unittest.TestCase):
    def test_field_arithmetic_and_invalid_polynomials(self):
        for m in range(3, 11):
            field = field_from_config(m)
            for value in range(field.size):
                root = field.sqrt(value)
                self.assertEqual(field.mul(root, root), value)
                for other in (1, 2, field.n):
                    product = remainder(multiply(value, other), field.primitive)
                    self.assertEqual(field.mul(value, other), product)
                    self.assertEqual(field.div(product, other), value)
        for polynomial, message in [(3, "степень"), (17, "приводим над"), (31, "непримитивен")]:
            with self.assertRaisesRegex(ValueError, message):
                Field(4, polynomial)

    def test_control_spectra(self):
        for m, t, k, distance in ((4, 2, 7, 5), (5, 2, 21, 5), (5, 3, 16, 7), (5, 4, 11, 11)):
            code, _ = build_bch(field_from_config(m), t)
            counts = spectrum(code)
            self.assertEqual(code.k, k)
            self.assertEqual(sum(counts), 2**k)
            self.assertEqual(next(i for i in range(1, code.n + 1) if counts[i]), distance)
            if m == 4:
                self.assertEqual(code.g, 465)
                self.assertEqual(counts, [1, 0, 0, 0, 0, 18, 30, 15, 15, 30, 18, 0, 0, 0, 0, 1])

    def test_all_error_masks_for_small_bch(self):
        code = read_bch(EXAMPLES / "bch15_code.json")
        decoder = BCHDecoder(code)
        word = code.encode(37)
        columns = syndrome_columns(remainder_matrix(code))
        for mask in range(1 << code.n):
            received = word ^ mask
            solution, _ = decoder.decode(received)
            expected_success = mask.bit_count() <= code.t
            self.assertEqual(solution is not None and solution[0] == word, expected_success)
            if solution is not None:
                self.assertLessEqual(solution[1].bit_count(), code.t)
                self.assertEqual(remainder(solution[0], code.g), 0)
            self.assertEqual(xor_selected(received, columns), int(vector(remainder(received, code.g), code.r), 2))

    def test_shortest_register(self):
        field = field_from_config(4)
        for sequence, expected in [([1, 0, 1, 1, 0, 1], (2, ([1, 1], False))),
                                   ([0, 1], (2, ([0, 0], True))), ([0, 0], (0, ([], False)))]:
            self.assertEqual(list(connection_attempts(field, sequence, len(sequence)))[-1], expected)


class CLITests(unittest.TestCase):
    def cli(self, *args, status=0):
        result = run([executable, "-B", ROOT / "main.py", *map(str, args)], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout + result.stderr

    def test_bch_text_files(self):
        output = ROOT / "output"
        output.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=output, prefix="test-") as directory:
            code_path = EXAMPLES / "bch15_code.json"
            sent, received, restored = (Path(directory) / name for name in ("sent.txt", "received.json", "restored.txt"))
            for data in ((EXAMPLES / "text_utf8.txt").read_bytes(), b""):
                sent.write_bytes(data)
                self.cli("bch-send", code_path, sent, received, "--p", "1/100", "--seed", 2)
                self.cli("bch-decode", code_path, received, restored)
                self.assertEqual(restored.read_bytes(), data)
            sent.write_bytes(b"\xff")
            self.assertIn("UTF-8", self.cli("bch-send", code_path, sent, received, status=2))
            code = read_bch(code_path)
            # Два верных кодовых слова несут битовую строку 11111111 с дополнением.
            words = [vector(code.encode(block), code.n) for block in (127, 1)]
            received.write_text(json.dumps({"byte_count": 1, "received": words}), encoding="utf-8")
            self.assertIn("некорректный UTF-8", self.cli("bch-decode", code_path, received, restored))
            self.assertEqual(restored.read_bytes(), b"\xff")
            received.write_text('{"byte_count": 1, "received": []}', encoding="utf-8")
            self.assertIn("Число блоков", self.cli("bch-decode", code_path, received, restored, status=2))

    def test_manual_modes(self):
        code = EXAMPLES / "bch15_code.json"
        self.assertIn("Позиции ошибок: [1, 10]", self.cli("bch-decode", code, "--syndrome", EXAMPLES / "bch15_syndromes.txt"))
        self.assertIn("Позиции ошибок: []", self.cli("bch-decode", code, "--syndrome", EXAMPLES / "bch15_zero_syndromes.txt"))
        self.assertIn("L=2: система совместна", self.cli("bch-lfsr", "--field", EXAMPLES / "field4.json", "--lfsr", EXAMPLES / "lfsr_sequence.txt"))
        self.assertIn("непримитивен", self.cli("field", "--m", 4, "--config", EXAMPLES / "invalid_field_config.json", status=2))
        self.assertIn("деление на нуль", self.cli("field-calc", "a^3", "0", "--field", EXAMPLES / "field4.json"))
        self.assertIn("Ошибки таблицы синдромов", self.cli("bch-simulate", EXAMPLES / "bch31_code.json", "--simulate", 128))

# Конец сгенерированного фрагмента (OpenAI Codex).
