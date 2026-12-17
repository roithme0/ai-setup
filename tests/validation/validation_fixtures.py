import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile
import unittest


def installed_command(name: str) -> Path:
    suffix = '.exe' if os.name == 'nt' else ''
    return Path(sysconfig.get_path('scripts')) / f'{name}{suffix}'


class RepoFixture(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix='validation fixture ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True, timeout=30)
        self.git('config', 'user.email', 'fixture@example.com')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'core.autocrlf', 'false')
        (self.root / 'nested').mkdir()
        self.log = self.root / '.git' / 'calls.jsonl'
        self.stub = self.root / 'stub.py'
        self.stub.write_text('import json, os, sys\nwith open(sys.argv[1], "a", encoding="utf-8") as f: f.write(json.dumps([os.getcwd(), sys.argv[2:]]) + "\\n")\n', encoding='utf-8')

    def config(self, content: str) -> None:
        (self.root / 'validation.toml').write_text(content, encoding='utf-8')

    def entry(self, phase: str, name: str, cwd: str = '.', include: str = '') -> str:
        return (f'[[phases.{phase}]]\nname = {json.dumps(name)}\n'
                f'executable = {json.dumps(sys.executable)}\n'
                f'args = ["-B", {json.dumps(str(self.stub))}, {json.dumps(str(self.log))}, "space arg", "", "λ", "&"]\n'
                f'cwd = {json.dumps(cwd)}\n{include}\n')

    def run_cli(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run([installed_command('ai-setup-validate'), *args], cwd=cwd or self.root, capture_output=True, text=True, encoding='utf-8', timeout=30)

    def calls(self) -> list[list[object]]:
        return [json.loads(line) for line in self.log.read_text(encoding='utf-8').splitlines()] if self.log.exists() else []

    def git(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(['git', *args], cwd=cwd or self.root, check=True, capture_output=True, text=True, encoding='utf-8', timeout=30)
