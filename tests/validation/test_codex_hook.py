import json
from pathlib import Path
import subprocess
import sys
import unittest

from validation_fixtures import RepoFixture

HOOK = Path(__file__).resolve().parents[2] / 'scripts' / 'validation' / 'codex_hook.py'


class CodexHookTests(RepoFixture):
    def hook(self, event: str, active: object = False, turn: str = 'turn', *, groups: str = 'backend', session: str = 'session', root: Path | None = None) -> dict[str, object]:
        root = root or self.root
        payload = {'cwd': str(root), 'session_id': session, 'turn_id': turn,
                   'hook_event_name': event, 'stop_hook_active': active}
        args = [sys.executable, '-B', str(HOOK)]
        if event == 'Stop':
            args += ['--groups', groups]
        result = subprocess.run(args, input=json.dumps(payload), cwd=root,
                                capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_unchanged_dirty_state_skips_and_new_edit_runs(self) -> None:
        self.config(self.entry('backend', 'check'))
        (self.root / 'dirty').write_text('before', encoding='utf-8')
        self.hook('UserPromptSubmit')
        self.assertEqual(self.hook('Stop'), {})
        self.assertEqual(self.calls(), [])
        self.hook('UserPromptSubmit', turn='next')
        (self.root / 'dirty').write_text('after', encoding='utf-8')
        self.assertEqual(self.hook('Stop', turn='next'), {})
        self.assertEqual(len(self.calls()), 1)

    def test_failure_retry_is_consumed(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.stub.write_text('import sys\nprint("diagnostic", file=sys.stderr)\nsys.exit(1)\n', encoding='utf-8')
        self.hook('UserPromptSubmit')
        (self.root / 'changed').write_text('x', encoding='utf-8')
        first = self.hook('Stop')
        self.assertEqual(first.get('decision'), 'block')
        self.assertIn('check', str(first.get('reason')))
        retry = self.hook('Stop', active=True)
        self.assertIn('check', str(retry.get('systemMessage')))
        self.assertIn('diagnostic', str(retry.get('systemMessage')))
        self.assertNotIn('decision', retry)
        self.assertIn('systemMessage', self.hook('Stop', active=True))

    def test_invalid_stop_payload_does_not_run(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.hook('UserPromptSubmit')
        (self.root / 'changed').write_text('x', encoding='utf-8')
        response = self.hook('Stop', active='false')
        self.assertIn('systemMessage', response)
        self.assertNotIn('decision', response)
        self.assertEqual(self.calls(), [])

    def test_current_changed_scope_and_manual_run(self) -> None:
        self.config(self.entry('lint', 'files', include='include = ["*.txt"]'))
        (self.root / 'prior.txt').write_text('prior', encoding='utf-8')
        self.hook('UserPromptSubmit')
        (self.root / 'new.txt').write_text('new', encoding='utf-8')
        result = subprocess.run([sys.executable, '-B', str(HOOK), '--groups', 'lint'],
            input=json.dumps({'cwd': str(self.root), 'session_id': 'session', 'turn_id': 'turn',
                              'hook_event_name': 'Stop', 'stop_hook_active': False}),
            cwd=self.root, capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(json.loads(result.stdout), {})
        self.assertEqual(set(self.calls()[0][1][4:]), {'prior.txt', 'new.txt'})
        self.hook('UserPromptSubmit', turn='next')
        self.assertEqual(self.hook('Stop', turn='next'), {})
        self.assertEqual(len(self.calls()), 1)
        manual = self.run_cli('--groups', 'lint', '--files', 'changed')
        self.assertEqual(manual.returncode, 0, manual.stderr)
        self.assertEqual(len(self.calls()), 2)

    def test_retry_runs_after_baseline_is_restored(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.stub.write_text('import sys\nfrom pathlib import Path\np=Path(sys.argv[1])\nif (p.parent / "fail").exists(): sys.exit(1)\np.write_text("ran")\n', encoding='utf-8')
        marker = self.root / '.git' / 'fail'
        marker.write_text('x')
        self.hook('UserPromptSubmit')
        changed = self.root / 'change'
        changed.write_text('x', encoding='utf-8')
        self.assertEqual(self.hook('Stop').get('decision'), 'block')
        changed.unlink()
        marker.unlink()
        self.assertEqual(self.hook('Stop', active=True), {})
        self.assertEqual(self.log.read_text(), 'ran')
        self.assertIn('systemMessage', self.hook('Stop', active=True))
        self.assertEqual(self.log.read_text(), 'ran')

    def test_successful_formatter_edits_file(self) -> None:
        self.config(self.entry('format', 'format', include='include = ["*.txt"]'))
        self.stub.write_text('from pathlib import Path\nPath("formatted.txt").write_text("done")\n', encoding='utf-8')
        (self.root / 'formatted.txt').write_text('before', encoding='utf-8')
        self.hook('UserPromptSubmit')
        (self.root / 'formatted.txt').write_text('changed', encoding='utf-8')
        self.assertEqual(self.hook('Stop', groups='format'), {})
        self.assertEqual((self.root / 'formatted.txt').read_text(), 'done')

    def test_turn_isolation(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.hook('UserPromptSubmit', turn='one')
        (self.root / 'change').write_text('x', encoding='utf-8')
        self.assertIn('systemMessage', self.hook('Stop', turn='other'))
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.hook('Stop', turn='one'), {})
        self.assertEqual(len(self.calls()), 1)
        self.assertIn('systemMessage', self.hook('Stop', turn='one'))

    def test_documented_registration_in_copied_repository(self) -> None:
        import os
        import shutil
        source = HOOK.parent
        destination = self.root / 'scripts' / 'validation'
        shutil.copytree(source, destination, ignore=shutil.ignore_patterns('__pycache__'))
        self.config(self.entry('backend', 'check'))
        manual = subprocess.run([sys.executable, '-B', str(destination / 'validate.py'),
                                 '--groups', 'backend'], cwd=self.root / 'nested',
                                capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(manual.returncode, 0, manual.stderr)
        registrations = json.loads((destination / 'hooks.example.json').read_text(encoding='utf-8'))['hooks']
        for event in ('UserPromptSubmit', 'Stop'):
            if event == 'Stop':
                (self.root / 'changed').write_text('x', encoding='utf-8')
            record = registrations[event][0]['hooks'][0]
            command = record['commandWindows' if os.name == 'nt' else 'command']
            shell = ['powershell', '-NoProfile', '-Command', command] if os.name == 'nt' else ['sh', '-c', command]
            payload = {'cwd': str(self.root / 'nested'), 'session_id': 'copy', 'turn_id': 'turn',
                       'hook_event_name': event, 'stop_hook_active': False}
            result = subprocess.run(shell, input=json.dumps(payload), cwd=self.root / 'nested',
                                    capture_output=True, text=True, encoding='utf-8', timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {})
        self.assertEqual(len(self.calls()), 2)
        self.assertEqual([Path(call[0]) for call in self.calls()], [self.root, self.root])

    def test_linked_worktree_and_session_isolation(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.git('add', 'validation.toml', 'stub.py')
        self.git('commit', '-qm', 'initial')
        other = self.root.parent / (self.root.name + ' linked')
        self.addCleanup(lambda: self.git('worktree', 'remove', '--force', str(other)))
        self.git('worktree', 'add', '-qb', 'linked', str(other))
        def invoke(root: Path, event: str, session: str) -> dict[str, object]:
            payload = {'cwd': str(root), 'session_id': session, 'turn_id': 'same',
                       'hook_event_name': event, 'stop_hook_active': False}
            args = [sys.executable, '-B', str(HOOK)] + (['--groups', 'backend'] if event == 'Stop' else [])
            result = subprocess.run(args, input=json.dumps(payload), cwd=root, capture_output=True, text=True, encoding='utf-8', timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertEqual(invoke(self.root, 'UserPromptSubmit', 'a'), {})
        self.assertEqual(invoke(self.root, 'UserPromptSubmit', 'b'), {})
        self.assertEqual(invoke(other, 'UserPromptSubmit', 'a'), {})
        (self.root / 'one').write_text('x', encoding='utf-8')
        (other / 'two').write_text('x', encoding='utf-8')
        self.assertEqual(invoke(other, 'Stop', 'a'), {})
        self.assertEqual(invoke(self.root, 'Stop', 'b'), {})
        self.assertEqual(invoke(self.root, 'Stop', 'a'), {})
        self.assertEqual(len(self.calls()), 3)
        self.assertIn('systemMessage', invoke(other, 'Stop', 'a'))
        for root in (self.root, other):
            path = Path(self.git('rev-parse', '--git-path', 'validation/codex', cwd=root).stdout.strip())
            self.assertTrue((path if path.is_absolute() else root / path).is_dir())

    def test_preexisting_changes_and_ignored_or_state_only_changes(self) -> None:
        self.config(self.entry('backend', 'check'))
        tracked = self.root / 'tracked'
        tracked.write_text('base', encoding='utf-8')
        (self.root / '.gitignore').write_text('ignored\n', encoding='utf-8')
        self.git('add', 'tracked', '.gitignore')
        self.git('commit', '-qm', 'base')
        tracked.write_text('staged', encoding='utf-8')
        self.git('add', 'tracked')
        tracked.write_text('unstaged', encoding='utf-8')
        (self.root / 'untracked').write_text('x', encoding='utf-8')
        self.hook('UserPromptSubmit')
        (self.root / 'ignored').write_text('ignored', encoding='utf-8')
        self.assertEqual(self.hook('Stop'), {})
        self.hook('UserPromptSubmit', turn='ignored')
        (self.root / 'ignored').write_text('changed again', encoding='utf-8')
        self.assertEqual(self.hook('Stop', turn='ignored'), {})
        self.hook('UserPromptSubmit', turn='state')
        self.hook('UserPromptSubmit', turn='other')
        self.assertEqual(self.hook('Stop', turn='state'), {})
        self.assertEqual(self.calls(), [])

    def test_snapshot_detects_git_and_content_changes(self) -> None:
        self.config(self.entry('backend', 'check'))
        tracked = self.root / 'tracked'
        tracked.write_text('base', encoding='utf-8')
        self.git('add', 'tracked')
        self.git('commit', '-qm', 'base')
        tracked.write_text('dirty one', encoding='utf-8')
        untracked = self.root / 'untracked'
        untracked.write_text('one', encoding='utf-8')
        for turn, change in (
            ('head', lambda: self.git('commit', '--allow-empty', '-qm', 'empty')),
            ('stage', lambda: self.git('add', 'tracked')),
            ('tracked', lambda: tracked.write_text('dirty two', encoding='utf-8')),
            ('untracked', lambda: untracked.write_text('two', encoding='utf-8')),
            ('rename', lambda: untracked.rename(self.root / 'renamed')),
            ('remove', lambda: (self.root / 'renamed').unlink()),
        ):
            with self.subTest(change=turn):
                self.assertEqual(self.hook('UserPromptSubmit', turn=turn), {})
                change()
                before = len(self.calls())
                self.assertEqual(self.hook('Stop', turn=turn), {})
                self.assertEqual(len(self.calls()), before + 1)

    def test_snapshot_content_boundaries(self) -> None:
        self.config(self.entry('backend', 'check'))
        a, b = self.root / 'a', self.root / 'b'
        a.write_bytes(b'X')
        b.write_bytes(b'Yb\0Z')
        self.hook('UserPromptSubmit')
        a.write_bytes(b'Xb\0Y')
        b.write_bytes(b'Z')
        self.assertEqual(self.hook('Stop'), {})
        self.assertEqual(len(self.calls()), 1)

    def test_pending_retry_isolated_from_other_turn_and_session(self) -> None:
        self.config(self.entry('backend', 'check'))
        original = self.stub.read_text(encoding='utf-8')
        self.stub.write_text('import sys\nsys.exit(1)\n', encoding='utf-8')
        self.hook('UserPromptSubmit', session='a', turn='one')
        (self.root / 'change').write_text('x', encoding='utf-8')
        self.assertEqual(self.hook('Stop', session='a', turn='one').get('decision'), 'block')
        self.stub.write_text(original, encoding='utf-8')
        self.hook('UserPromptSubmit', session='b', turn='one')
        self.hook('UserPromptSubmit', session='a', turn='two')
        self.assertEqual(self.hook('Stop', session='b', turn='one'), {})
        self.assertEqual(self.hook('Stop', session='a', turn='two'), {})
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.hook('Stop', active=True, session='a', turn='one'), {})
        self.assertEqual(len(self.calls()), 1)

    def test_snapshot_add_and_symlink_retarget(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.hook('UserPromptSubmit', turn='add')
        (self.root / 'added').write_text('x', encoding='utf-8')
        self.assertEqual(self.hook('Stop', turn='add'), {})
        self.assertEqual(len(self.calls()), 1)
        link = self.root / 'link'
        (self.root / 'target1').write_text('1', encoding='utf-8')
        (self.root / 'target2').write_text('2', encoding='utf-8')
        (self.root / 'target3').write_text('3', encoding='utf-8')
        try:
            link.symlink_to('target1')
        except OSError as exc:
            self.skipTest(f'symlinks unavailable: {exc}')
        self.git('add', 'link')
        self.git('commit', '-qm', 'link')
        link.unlink()
        link.symlink_to('target2')
        status_before = self.git('status', '--porcelain', '--', 'link').stdout
        self.hook('UserPromptSubmit', turn='link')
        link.unlink()
        link.symlink_to('target3')
        self.assertEqual(self.git('status', '--porcelain', '--', 'link').stdout, status_before)
        self.assertEqual(self.hook('Stop', turn='link'), {})
        self.assertEqual(len(self.calls()), 2)

    def test_invalid_baseline_and_payload_errors(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.assertIn('systemMessage', self.hook('Stop'))
        result = subprocess.run([sys.executable, '-B', str(HOOK)], input='{', cwd=self.root,
                                capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertIn('systemMessage', json.loads(result.stdout))
        for value in ('{}', '[]'):
            with self.subTest(state=value):
                self.hook('UserPromptSubmit')
                directory = self.root / '.git' / 'validation' / 'codex'
                baseline = next(directory.glob('*.baseline.json'))
                baseline.write_text(value, encoding='utf-8')
                self.assertIn('systemMessage', self.hook('Stop'))
        self.assertEqual(self.calls(), [])

    def test_blocked_state_storage_recovers(self) -> None:
        self.config(self.entry('backend', 'check'))
        directory = self.root / '.git' / 'validation'
        directory.mkdir()
        blocked = directory / 'codex'
        blocked.write_text('blocked', encoding='utf-8')
        self.assertIn('systemMessage', self.hook('UserPromptSubmit'))
        self.assertTrue(blocked.is_file())
        blocked.unlink()
        self.assertEqual(self.hook('UserPromptSubmit'), {})
        state_dir = directory / 'codex'
        baseline = next(state_dir.glob('*.baseline.json'))
        baseline.unlink()
        baseline.mkdir()
        before = set(state_dir.iterdir())
        failed = self.hook('UserPromptSubmit')
        self.assertIn('systemMessage', failed)
        self.assertTrue(baseline.is_dir())
        self.assertEqual(set(state_dir.iterdir()), before)
        baseline.rmdir()
        self.assertEqual(self.hook('UserPromptSubmit'), {})
        self.assertEqual(self.hook('Stop'), {})
        self.assertEqual(self.calls(), [])

    def test_hook_failure_diagnostics_are_valid_and_bounded(self) -> None:
        for label, script in {
            'noisy': 'import sys\nprint("o" * 50000, flush=True)\nprint("e" * 50000, file=sys.stderr, flush=True)\nprint("STDOUT-TAIL", flush=True)\nprint("STDERR-TAIL", file=sys.stderr, flush=True)\nsys.exit(1)\n',
            'binary': 'import os, sys\nos.write(2, b"\\xff\\xfe bad")\nsys.exit(1)\n',
            'silent': 'import sys\nsys.exit(7)\n',
        }.items():
            with self.subTest(label=label):
                self.config(self.entry('backend', 'check'))
                self.stub.write_text(script, encoding='utf-8')
                self.hook('UserPromptSubmit', turn=label)
                (self.root / ('change-' + label)).write_text('x', encoding='utf-8')
                response = self.hook('Stop', turn=label)
                self.assertEqual(response.get('decision'), 'block')
                reason = str(response.get('reason'))
                self.assertIn('backend:check', reason)
                self.assertLess(len(reason), 10000)
                if label == 'noisy':
                    self.assertIn('STDOUT-TAIL', reason)
                    self.assertIn('STDERR-TAIL', reason)
                elif label == 'binary':
                    self.assertIn('bad', reason)
                else:
                    self.assertIn('exit 7', reason)
        self.config(self.entry('backend', 'missing').replace(json.dumps(sys.executable), json.dumps(str(self.root / 'missing-executable'))))
        self.hook('UserPromptSubmit', turn='launch')
        (self.root / 'launch-change').write_text('x', encoding='utf-8')
        response = self.hook('Stop', turn='launch')
        self.assertEqual(response.get('decision'), 'block')
        reason = str(response.get('reason'))
        self.assertIn('backend:missing', reason)
        self.assertTrue('missing-executable' in reason or 'WinError 2' in reason, reason)
        self.assertLess(len(reason), 10000)

    def test_retry_attempt_count_and_fresh_unchanged_turn(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.stub.write_text('import sys\nfrom pathlib import Path\np=Path(sys.argv[1])\np.write_text(p.read_text() + "x" if p.exists() else "x")\nsys.exit(1)\n', encoding='utf-8')
        self.hook('UserPromptSubmit')
        (self.root / 'change').write_text('x', encoding='utf-8')
        first = self.hook('Stop')
        self.assertIn('retry', str(first.get('reason')).lower())
        self.assertIn('report', str(first.get('reason')).lower())
        duplicate = self.hook('Stop')
        self.assertNotIn('decision', duplicate)
        self.assertEqual(self.log.read_text(encoding='utf-8'), 'x')
        retry = self.hook('Stop', active=True)
        self.assertIn('report', str(retry.get('systemMessage')).lower())
        self.hook('Stop')
        self.hook('Stop', active=True)
        self.hook('UserPromptSubmit', turn='fresh')
        self.assertEqual(self.hook('Stop', turn='fresh'), {})
        self.assertEqual(self.log.read_text(encoding='utf-8'), 'xx')

    def test_git_failure_and_missing_boolean(self) -> None:
        self.config(self.entry('backend', 'check'))
        self.hook('UserPromptSubmit')
        payload = {'cwd': str(self.root), 'session_id': 'session', 'turn_id': 'turn', 'hook_event_name': 'Stop'}
        result = subprocess.run([sys.executable, '-B', str(HOOK), '--groups', 'backend'],
                                input=json.dumps(payload), cwd=self.root, capture_output=True,
                                text=True, encoding='utf-8', timeout=30)
        self.assertIn('systemMessage', json.loads(result.stdout))
        (self.root / '.git' / 'index').write_bytes(b'invalid index')
        self.assertIn('systemMessage', self.hook('Stop'))
        self.assertEqual(self.calls(), [])

    def test_snapshot_runs_selected_groups_in_order(self) -> None:
        def marked(phase: str, name: str) -> str:
            return self.entry(phase, name).replace('"space arg"', json.dumps(name))
        self.config(marked('backend', 'second') + marked('format', 'first') + marked('e2e', 'sentinel'))
        for turn, change in [('add', b'one'), ('modify', b'two')]:
            with self.subTest(turn=turn):
                self.hook('UserPromptSubmit', turn=turn)
                (self.root / 'change').write_bytes(change)
                payload = {'cwd': str(self.root), 'session_id': 'session', 'turn_id': turn,
                           'hook_event_name': 'Stop', 'stop_hook_active': False}
                result = subprocess.run([sys.executable, '-B', str(HOOK), '--groups', 'backend', 'format'],
                                        input=json.dumps(payload), cwd=self.root, capture_output=True,
                                        text=True, encoding='utf-8', timeout=30)
                self.assertEqual(json.loads(result.stdout), {})
        self.assertEqual([call[1][0] for call in self.calls()], ['first', 'second', 'first', 'second'])
