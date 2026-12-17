from pathlib import Path
import json
import os
import subprocess
import sys
import unittest

from validation_fixtures import RepoFixture


class GitSelection(RepoFixture):
    def write(self, name: str, text: str = 'content') -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def selected(self, scope: str, include: str = '**', cwd: str = '.') -> set[str]:
        self.config(self.entry('lint', 'files', cwd, f'include = ["{include}"]'))
        result = self.run_cli('--groups', 'lint', '--files', scope, cwd=self.root / 'nested')
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.calls()
        args = calls[-1][1][4:] if calls else []
        self.assertEqual(len(args), len(set(args)))
        return set(args)

    def test_changed_union(self) -> None:
        for name in ['both.txt', 'rename.txt', 'delete.txt', 'missing.txt', 'source.txt', 'unstaged.txt']:
            self.write(name)
        self.write('source.txt', 'distinct copy content\n' * 20)
        self.write('rename.txt', 'distinct rename content\n' * 20)
        self.git('add', '.')
        self.git('commit', '-qm', 'base')
        self.write('unstaged.txt', 'unstaged only')
        self.write('both.txt', 'staged')
        self.git('add', 'both.txt')
        self.write('both.txt', 'unstaged')
        self.git('mv', 'rename.txt', 'renamed λ.txt')
        self.git('rm', 'delete.txt')
        (self.root / 'missing.txt').unlink()
        self.write('added.txt')
        self.write('copy.txt', (self.root / 'source.txt').read_text(encoding='utf-8'))
        self.write('source.txt', 'modified source')
        self.git('add', 'source.txt')
        self.git('config', 'diff.renames', 'copies')
        self.git('config', 'core.quotePath', 'false')
        self.git('add', 'added.txt', 'copy.txt')
        statuses = self.git('diff', '--cached', '--name-status', '-C', '--find-copies-harder').stdout
        self.assertIn('C100\tsource.txt\tcopy.txt', statuses)
        self.assertIn('R100\trename.txt\trenamed \u03bb.txt', statuses)
        self.write('untracked space.txt')
        self.write('.gitignore', 'ignored.txt\n')
        self.write('ignored.txt')
        self.assertEqual(self.selected('changed', '*.txt'), {'both.txt', 'renamed λ.txt', 'added.txt', 'copy.txt', 'source.txt', 'unstaged.txt', 'untracked space.txt'})

    def test_tracked_index(self) -> None:
        self.write('clean λ.txt')
        self.write('missing.txt')
        self.write('removed.txt')
        self.git('add', '.')
        self.git('commit', '-qm', 'base')
        self.write('.gitignore', 'ignored.txt\n')
        self.write('ignored.txt')
        self.git('add', '-f', 'ignored.txt')
        self.write('added space.txt')
        self.git('add', 'added space.txt')
        self.write('untracked.txt')
        self.git('rm', '--cached', 'removed.txt')
        (self.root / 'missing.txt').unlink()
        self.assertEqual(self.selected('tracked', '*.txt'), {'clean λ.txt', 'ignored.txt', 'added space.txt'})

    def test_gitlink_excluded(self) -> None:
        self.write('regular.txt')
        self.git('add', 'regular.txt')
        self.git('commit', '-qm', 'base')
        commit = self.git('rev-parse', 'HEAD').stdout.strip()
        self.git('update-index', '--add', '--cacheinfo', f'160000,{commit},link.txt')
        self.write('link.txt')
        self.git('update-index', '--add', '--cacheinfo', f'160000,{commit},module')
        (self.root / 'module').mkdir()
        self.assertEqual(self.selected('tracked', '*.txt'), {'regular.txt'})
        self.log.unlink()
        self.write('regular.txt', 'changed')
        self.assertEqual(self.selected('changed', '*.txt'), {'regular.txt'})

    def test_patterns_are_repo_relative(self) -> None:
        for name in ['bracket/[ab].py', 'bracket/a.py', 'bracket/b.py', 'src/star1.txt', 'src/deep/star2.txt', 'src/a.py', 'src/x/a.py', 'src/x/y/a.py', 'src/-opt.py', 'src/q1.py', 'src/q12.py', 'src/Q2.py', 'src/b.py']:
            self.write(name)
        self.git('add', '.')
        self.git('commit', '-qm', 'base')
        self.config(self.entry('lint', 'files', 'src', 'include = ["bracket/[ab].py", "src/star*.txt", "src/**/a.py", "src/-opt.py", "src/q?.py"]'))
        result = self.run_cli('--groups', 'lint', '--files', 'tracked')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls()[0][1][:4], ['space arg', '', '\u03bb', '&'])
        args = self.calls()[0][1][4:]
        self.assertEqual({arg.replace(os.sep, '/') for arg in args}, {'../bracket/[ab].py', 'star1.txt', 'a.py', 'x/a.py', 'x/y/a.py', './-opt.py', 'q1.py'})

    @unittest.skipIf(os.name == 'nt', 'newline filenames are unavailable on Windows')
    def test_changed_newline_filename(self) -> None:
        self.write('line\nbreak.txt')
        self.assertEqual(self.selected('changed', '*.txt'), {'line\nbreak.txt'})

    def test_conflict_blocks_all_commands(self) -> None:
        self.write('conflict.txt', 'base')
        self.git('add', 'conflict.txt')
        self.git('commit', '-qm', 'base')
        base = self.git('rev-parse', 'HEAD').stdout.strip()
        self.write('conflict.txt', 'one')
        self.git('commit', '-qam', 'one')
        one = self.git('rev-parse', 'HEAD').stdout.strip()
        self.git('checkout', '-qb', 'other', base)
        self.write('conflict.txt', 'two')
        self.git('commit', '-qam', 'two')
        merge = subprocess.run(['git', 'merge', one], cwd=self.root, capture_output=True, timeout=30)
        self.assertNotEqual(merge.returncode, 0)
        self.assertTrue(self.git('ls-files', '-u').stdout.strip())
        self.config(self.entry('format', 'whole') + self.entry('lint', 'files', include='include = ["**"]'))
        for scope in ('changed', 'tracked'):
            with self.subTest(scope=scope):
                result = self.run_cli('--groups', 'format', 'lint', '--files', scope)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(result.stderr.strip())
                self.assertEqual(self.calls(), [])

    def test_git_failure_blocks_all_commands(self) -> None:
        self.write('file.txt')
        self.git('add', 'file.txt')
        self.git('commit', '-qm', 'base')
        self.config(self.entry('format', 'whole') + self.entry('lint', 'files', include='include = ["**"]'))
        (self.root / '.git' / 'index').write_bytes(b'invalid index')
        for scope in ('changed', 'tracked'):
            with self.subTest(scope=scope):
                result = self.run_cli('--groups', 'format', 'lint', '--files', scope)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(result.stderr.strip())
                self.assertEqual(self.calls(), [])

    def test_symlinks_are_excluded(self) -> None:
        self.write('dir/child.txt')
        self.write('target.txt')
        self.write('target-dir/child.txt')
        self.git('add', '.')
        self.git('commit', '-qm', 'base')
        (self.root / 'dir' / 'child.txt').unlink()
        (self.root / 'dir').rmdir()
        try:
            (self.root / 'dir').symlink_to(self.root / 'target-dir', target_is_directory=True)
            (self.root / 'link.txt').symlink_to(self.root / 'target.txt')
        except OSError as exc:
            self.skipTest(f'symlink creation unavailable: {exc}')
        self.git('add', 'link.txt')
        for scope in ('tracked', 'changed'):
            with self.subTest(scope=scope):
                if self.log.exists():
                    self.log.unlink()
                selected = self.selected(scope, '**')
                self.assertNotIn('link.txt', selected)
                self.assertNotIn('dir/child.txt', selected)

    def test_formatter_snapshot_and_failure(self) -> None:
        self.write('original.txt', 'before')
        self.git('add', 'original.txt')
        self.git('commit', '-qm', 'base')
        self.stub.write_text("from pathlib import Path\nassert Path('original.txt').read_text() == 'after'\n" + self.stub.read_text(encoding='utf-8'), encoding='utf-8')
        script = self.root / 'formatter.py'
        script.write_text("from pathlib import Path\nimport sys\nPath('original.txt').write_text('after')\nPath('new.txt').write_text('new')\nsys.exit(int(sys.argv[1]))\n", encoding='utf-8')
        for status in (0, 1):
            with self.subTest(status=status):
                if self.log.exists():
                    self.log.unlink()
                fmt = (f'[[phases.format]]\nname="edit"\nexecutable={json.dumps(sys.executable)}\n'
                       f'args=[{json.dumps(str(script))}, "{status}"]\ncwd="."\ninclude=["*.txt"]\n')
                self.config(fmt + self.entry('lint', 'check', include='include = ["*.txt"]'))
                if (self.root / 'new.txt').exists():
                    (self.root / 'new.txt').unlink()
                self.write('original.txt', 'dirty before')
                result = self.run_cli('--groups', 'format', 'lint', '--files', 'changed')
                self.assertEqual(result.returncode == 0, status == 0, result.stderr)
                self.assertEqual((self.root / 'original.txt').read_text(), 'after')
                if status:
                    self.assertEqual(self.calls(), [])
                else:
                    self.assertEqual(self.calls()[0][1][4:], ['original.txt'])


if __name__ == '__main__':
    unittest.main()
