import subprocess
import sys
import unittest


class CliTests(unittest.TestCase):
    def run_cli(self, args, data=b'', module='siren_check', env=None):
        return subprocess.run([sys.executable, '-B', '-m', module] + args,
                              input=data, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=env)

    def expect(self, args, data, stdout, code, stderr=b'', module='siren_check', env=None):
        result = self.run_cli(args, data, module, env)
        self.assertEqual((result.stdout, result.stderr, result.returncode),
                         (stdout, stderr, code))

    def test_stdin_dash_matches_file(self):
        file_result = self.run_cli(['samples/clean-siren.txt'])
        stdin_result = self.run_cli(['-'], b'422260208\n')
        self.assertEqual((stdin_result.stdout, stdin_result.stderr, stdin_result.returncode),
                         (file_result.stdout, file_result.stderr, file_result.returncode))
        self.assertEqual((file_result.stdout, file_result.stderr, file_result.returncode),
                         (b'siren-check 422260208\n', b'', 0))

    def test_usage_columns_20_and_80(self):
        for columns in ('20', '80'):
            self.expect([], b'', b'', 2, b'usage: siren-check <file>\n', env={'COLUMNS': columns})


def input_test(data, output, code):
    def test(self):
        self.expect(['-'], data, output, code)
    return test


def argument_test(args, output, code, stderr=b'', module='siren_check'):
    def test(self):
        self.expect(args, b'', output, code, stderr, module)
    return test


def sample_test(path, contents, output, code):
    def test(self):
        with open(path, 'rb') as sample:
            self.assertEqual(sample.read(), contents)
        self.expect([path], b'', output, code)
    return test


inputs = {
    'published_siren_pass': (b'422260208\n', b'siren-check 422260208\n', 0),
    'published_siret_pass': (b'42226020800026\n', b'siren-check 42226020800026\n', 0),
    'published_siren_without_lf': (b'422260208', b'siren-check 422260208\n', 0),
    'published_siret_without_lf': (b'42226020800026', b'siren-check 42226020800026\n', 0),
    'zeros_9_pass': (b'000000000', b'siren-check 000000000\n', 0),
    'zeros_14_pass': (b'00000000000000', b'siren-check 00000000000000\n', 0),
    '000000019_pass': (b'000000019', b'siren-check 000000019\n', 0),
    '000000018_bad_check': (b'000000018', b'error bad-check\n', 1),
    '422260209_bad_check': (b'422260209', b'error bad-check\n', 1),
    '432260208_remainder_1': (b'432260208', b'error bad-check\n', 1),
    '422200208_drops_the_twelve': (b'422200208', b'error bad-check\n', 1),
    '422250208_uses_digit_sum_of_ten': (b'422250208', b'error bad-check\n', 1),
    '590000000_product_10': (b'590000000', b'siren-check 590000000\n', 0),
    '070060000_product_12': (b'070060000', b'siren-check 070060000\n', 0),
    '010000009_product_18': (b'010000009', b'siren-check 010000009\n', 0),
}
for name, data in {
    'space': b'42226020 ', 'dot': b'42226020.', 'hyphen': b'42226020-',
    'letter': b'42226020A', 'fullwidth_digit': bytes([0xef, 0xbc, 0x91]),
    'crlf': b'422260208' + bytes([13, 10]), 'nul': bytes([0]),
    'embedded_lf': b'4222\n60208', 'second_lf': b'422260208\n\n',
    'does_not_echo': b'42226020Q',
}.items():
    inputs['bad_char_' + name] = (data, b'error bad-char\n', 1)
for name, data in {
    'empty_bad_length': b'', 'lone_lf_bad_length': b'\n',
    'nic_00026_bad_length': b'00026', 'length_8_bad_length': b'0' * 8,
    'length_10_bad_length': b'0' * 10, 'length_13_bad_length': b'0' * 13,
    'length_15_bad_length': b'0' * 15, '64_digits_bad_length': b'0' * 64,
}.items():
    inputs[name] = (data, b'error bad-length\n', 1)
inputs['64_letters_bad_char'] = (b'A' * 64, b'error bad-char\n', 1)
inputs['65_digits_too_large'] = (b'0' * 65, b'error too-large\n', 1)
inputs['65_letters_too_large'] = (b'A' * 65, b'error too-large\n', 1)
for name, case in inputs.items():
    setattr(CliTests, 'test_' + name, input_test(*case))

for name, args in {
    'missing_unreadable': ['missing-file'], 'directory_unreadable': ['samples'],
}.items():
    setattr(CliTests, 'test_' + name, argument_test(args, b'error unreadable\n', 1))
for name, args in {
    'no_args': [], 'two_args': ['a', 'b'], 'h': ['-h'], 'help': ['--help'],
    'other_dash': ['-other'], 'newline_stays_one_line': ['-bad\nargument'],
}.items():
    setattr(CliTests, 'test_usage_' + name,
            argument_test(args, b'', 2, b'usage: siren-check <file>\n'))
for name, module in [('siren_check', 'siren_check'), ('siren_check_cli', 'siren_check.cli')]:
    setattr(CliTests, 'test_module_' + name,
            argument_test(['samples/clean-siren.txt'], b'siren-check 422260208\n', 0, module=module))
for name, path, contents, output, code in [
    ('clean_siren', 'samples/clean-siren.txt', b'422260208\n', b'siren-check 422260208\n', 0),
    ('clean_siret', 'samples/clean-siret.txt', b'42226020800026\n', b'siren-check 42226020800026\n', 0),
    ('bad_check', 'samples/bad-check.txt', b'422260209\n', b'error bad-check\n', 1),
]:
    setattr(CliTests, 'test_sample_' + name, sample_test(path, contents, output, code))
