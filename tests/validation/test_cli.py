import json
import os
import shutil
from pathlib import Path
import sys
import tempfile
import unittest

from validation_fixtures import RepoFixture


class ValidationCLI(RepoFixture):
    def test_root_cwd_listing_and_order(self) -> None:
        self.config(self.entry('backend', 'second', 'nested') + self.entry('format', 'first') + self.entry('backend', 'third'))
        listing = self.run_cli('--list', cwd=self.root / 'nested')
        self.assertEqual(listing.stdout.splitlines(), ['format:first', 'backend:second', 'backend:third'])
        self.assertEqual(self.calls(), [])
        result = self.run_cli('--groups', 'backend:second', 'format', 'backend:second', cwd=self.root / 'nested')
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.calls()
        self.assertEqual([Path(c[0]) for c in calls], [self.root, self.root / 'nested'])
        self.assertEqual(calls[0][1], ['space arg', '', 'λ', '&'])

    def test_invalid_config_and_selectors_are_atomic(self) -> None:
        valid = self.entry('backend', 'good')
        self.config(valid)
        for args in [(), ('--groups',), ('--groups', 'backend', 'unknown'), ('--groups', 'lint'), ('--groups', 'backend:missing'), ('--groups', 'backend', 'backend:missing'), ('--list', '--groups', 'backend'), ('--list', '--files', 'tracked')]:
            with self.subTest(args=args):
                self.assertNotEqual(self.run_cli(*args).returncode, 0)
                self.assertEqual(self.calls(), [])

    def test_scope_required_before_execution_and_empty_selection(self) -> None:
        self.config(self.entry('format', 'whole') + self.entry('lint', 'files', include='include = ["*.never"]'))
        self.assertNotEqual(self.run_cli('--groups', 'format', 'lint').returncode, 0)
        self.assertEqual(self.calls(), [])
        result = self.run_cli('--groups', 'lint', '--files', 'tracked')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_root_and_nested_invocations(self) -> None:
        self.config(self.entry('backend', 'root') + self.entry('backend', 'nested', 'nested'))
        for cwd in (self.root, self.root / 'nested'):
            with self.subTest(cwd=cwd):
                result = self.run_cli('--groups', 'backend', cwd=cwd)
                self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([Path(c[0]) for c in self.calls()], [self.root, self.root / 'nested'] * 2)

    def test_rejects_bad_config_before_running(self) -> None:
        valid = self.entry('backend', 'good')
        bad_records = {
            'unsupported phase': '[[phases.unknown]]\nname="x"',
            'empty phase': '[phases]\nlint=[]',
            'missing key': '[[phases.lint]]\nname="x"',
            'invalid name type': self.entry('lint', 'x').replace('name = "x"', 'name = 1'),
            'invalid executable type': self.entry('lint', 'x').replace(json.dumps(sys.executable), '1'),
            'invalid argument element': self.entry('lint', 'x').replace('"space arg"', '4'),
            'invalid cwd type': self.entry('lint', 'x').replace('cwd = "."', 'cwd = 4'),
            'invalid include type': self.entry('lint', 'x', include='include = "*"'),
            'extra key': self.entry('lint', 'x') + 'extra = 1\n',
            'duplicate': self.entry('backend', 'good'),
            'empty name': self.entry('lint', ''),
            'whitespace name': self.entry('lint', 'bad name'),
            'colon name': self.entry('lint', 'bad:name'),
            'empty executable': self.entry('lint', 'x').replace(json.dumps(sys.executable), '""'),
            'wrong args': self.entry('lint', 'x').replace('args = [', 'args = 4 # ['),
            'empty include': self.entry('lint', 'x', include='include = []'),
            'absolute cwd': self.entry('lint', 'x', str(self.root)),
            'escaping cwd': self.entry('lint', 'x', '..'),
        }
        for phase in ('contract', 'backend', 'frontend', 'e2e'):
            bad_records['include ' + phase] = self.entry(phase, 'x', include='include = ["*"]')
        for label, bad in bad_records.items():
            with self.subTest(label=label):
                self.config(bad + '\n' + valid if label == 'empty phase' else valid + bad)
                result = self.run_cli('--groups', 'backend:good')
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('validation:', result.stderr)
                expected = {'unsupported phase': 'unsupported phases', 'empty phase': 'nonempty command array', 'missing key': 'invalid command keys', 'duplicate': 'invalid or duplicate name', 'empty include': 'invalid include', 'escaping cwd': 'invalid cwd'}
                if label in expected:
                    self.assertIn(expected[label], result.stderr)
                self.assertEqual(self.calls(), [])
        for content in ('', 'bad = [', '[phases]\nbackend="bad"'):
            with self.subTest(content=content):
                self.config(content)
                result = self.run_cli('--groups', 'backend')
                self.assertNotEqual(result.returncode, 0)
                if content == 'bad = [':
                    self.assertIn('Invalid value', result.stderr)
                self.assertEqual(self.calls(), [])
        (self.root / 'validation.toml').unlink()
        result = self.run_cli('--groups', 'backend')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('validation.toml', result.stderr)
        self.assertEqual(self.calls(), [])
        with tempfile.TemporaryDirectory(prefix='outside fixture ') as outside:
            result = self.run_cli('--groups', 'backend', cwd=Path(outside))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('git rev-parse', result.stderr)
            self.assertEqual(self.calls(), [])
        try:
            (self.root / 'escape').symlink_to(self.root.parent, target_is_directory=True)
        except OSError:
            pass
        else:
            self.config(valid + self.entry('lint', 'escape', 'escape'))
            self.assertNotEqual(self.run_cli('--groups', 'backend').returncode, 0)
            self.assertEqual(self.calls(), [])

    def test_all_phases_order_and_executable_resolution(self) -> None:
        phases = ('format', 'lint', 'contract', 'backend', 'frontend', 'e2e')
        selectors = [phase + ':' + phase for phase in reversed(phases)] + ['lint', 'format:format']
        records = [self.entry(phase, phase).replace('"space arg"', json.dumps(phase)) for phase in reversed(phases)]
        self.config(''.join(records) + self.entry('backend', 'omitted'))
        result = self.run_cli('--groups', *selectors)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([c[1][0] for c in self.calls()], list(phases))
        self.log.unlink()
        exe_name = 'fixture-python.exe' if os.name == 'nt' else 'fixture-python'
        if os.name == 'nt':
            shutil.copy2(Path(sys.base_prefix) / Path(sys.executable).name, self.root / 'nested' / exe_name)
        else:
            wrapper = self.root / 'nested' / exe_name
            wrapper.write_text('#!/bin/sh\nexec python3 "$@"\n', encoding='utf-8')
            wrapper.chmod(0o755)
        record = self.entry('backend', 'relative', 'nested').replace(json.dumps(sys.executable), json.dumps('./' + exe_name))
        self.config(record + self.entry('backend', 'bare').replace(json.dumps(sys.executable), json.dumps('python' if os.name == 'nt' else 'python3')))
        result = self.run_cli('--groups', 'backend', cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([Path(call[0]) for call in self.calls()], [self.root / 'nested', self.root])

    def test_failure_stops_and_output_is_visible(self) -> None:
        for launch in (False, True):
            with self.subTest(launch=launch):
                failure = self.root / 'failure.py'
                failure.write_text('import sys\nprint("visible stdout")\nprint("visible stderr", file=sys.stderr)\nsys.exit(7)\n', encoding='utf-8')
                first = self.entry('format', 'failure').replace(json.dumps(str(self.stub)), json.dumps(str(failure)))
                if launch:
                    first = first.replace(json.dumps(sys.executable), '"no-such-validation-executable-12345"')
                self.config(first + self.entry('backend', 'later'))
                result = self.run_cli('--groups', 'format', 'backend')
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('format:failure', result.stderr)
                self.assertEqual(self.calls(), [])
                if not launch:
                    self.assertEqual(result.stdout.count('visible stdout'), 1)
                    self.assertIn('visible stderr', result.stderr)

    def test_whole_command_with_explicit_scope(self) -> None:
        self.config(self.entry('backend', 'whole'))
        result = self.run_cli('--groups', 'backend', '--files', 'tracked')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls()[0][1], ['space arg', '', '\u03bb', '&'])


if __name__ == '__main__':
    unittest.main()
