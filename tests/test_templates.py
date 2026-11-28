from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TemplateRulesTests(unittest.TestCase):
    def test_custom_type_module_signals_belong_to_registers(self):
        checked = 0
        for path in (ROOT / 'assets/templates').glob('*'):
            section = None
            for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
                title = re.match(r'//    ([A-Za-z ]+?)\s+//$', line)
                if title:
                    section = title[1]
                if re.match(r'\s*\w+_t\s+\w+\s*;', line):
                    checked += 1
                    self.assertEqual(section, 'Registers', str(path) + ':' + str(number))
        self.assertGreater(checked, 0)

    def test_strict_nettype_templates_use_explicit_input_net_kinds(self):
        for path in (ROOT / 'assets/templates').glob('*'):
            text = path.read_text(encoding='utf-8')
            self.assertIn('`default_nettype none', text)
            for line in text.splitlines():
                if re.match(r'\s*input\b', line):
                    self.assertRegex(line, r'^\s*input\s+(?:wire|tri|var)\b', str(path))


if __name__ == '__main__':
    unittest.main()
