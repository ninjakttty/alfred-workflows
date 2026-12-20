#!/usr/bin/python3
"""Run Homebrew independently of the inline panel; stdout is an Alfred action."""
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


def directory():
    root = Path(os.environ.get('alfred_workflow_cache', str(Path.home() / 'Library/Caches/net.ninjakitty.brewup')))
    root.mkdir(parents=True, exist_ok=True)
    return root


def save(root, state):
    temporary = root / 'state.tmp'
    temporary.write_text(json.dumps(state))
    temporary.replace(root / 'state.json')


def acquire(root):
    lock = (root / 'run.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        return None
    return lock


def worker(root, descriptor, brew):
    # Keep the inherited lock for the entire job, including between commands.
    with os.fdopen(descriptor, 'a'), (root / 'output.log').open('a', buffering=1) as output:
        state = {'running': True, 'step': 0, 'title': 'Starting…'}
        try:
            environment = dict(os.environ, PATH=f'{Path(brew).parent}:/usr/bin:/bin:/usr/sbin:/sbin', HOMEBREW_NO_COLOR='1')
            for index, command in enumerate(('update', 'upgrade', 'cleanup')):
                state.update(step=index, title=f'Running brew {command}…')
                save(root, state)
                output.write(f'\n$ brew {command}\n')
                result = subprocess.run([brew, command], stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, env=environment)
                if result.returncode:
                    state.update(running=False, title=f'brew {command} failed (exit {result.returncode})', error=True)
                    break
            else:
                state.update(running=False, step=3, title='Homebrew is up to date', error=False)
        except Exception as error:
            output.write(f'\n{type(error).__name__}: {error}\n')
            state.update(running=False, title=str(error), error=True)
        save(root, state)


def start(root):
    lock = acquire(root)
    if lock is None:
        return
    with lock:
        brew = next((str(path) for path in (Path('/opt/homebrew/bin/brew'), Path('/usr/local/bin/brew')) if os.access(path, os.X_OK)), None) or shutil.which('brew')
        if not brew:
            save(root, {'running': False, 'step': 0, 'title': 'Homebrew was not found', 'error': True})
            (root / 'output.log').write_text('Install Homebrew, then reopen brewup. Checked /opt/homebrew/bin, /usr/local/bin and PATH.\n')
            return
        (root / 'output.log').write_text('')
        save(root, {'running': True, 'step': 0, 'title': 'Starting Homebrew…'})
        try:
            with (root / 'output.log').open('a') as diagnostics:
                subprocess.Popen([sys.executable, str(Path(__file__).resolve()), 'worker', str(lock.fileno()), brew], pass_fds=(lock.fileno(),), start_new_session=True, stdin=subprocess.DEVNULL, stdout=diagnostics, stderr=diagnostics)
        except Exception as error:
            save(root, {'running': False, 'step': 0, 'title': f'Unable to start: {error}', 'error': True})


def poll(root):
    state = json.loads((root / 'state.json').read_text()) if (root / 'state.json').exists() else {}
    lock = acquire(root)
    running = lock is None
    if lock:
        lock.close()
    if state.get('running') and not running:
        state.update(running=False, error=True, title='The Homebrew process stopped unexpectedly. See the log.')
        save(root, state)
    log = ''
    if (root / 'output.log').exists():
        with (root / 'output.log').open('rb') as source:
            source.seek(0, 2)
            source.seek(max(0, source.tell() - 48000))
            log = source.read().decode('utf-8', errors='replace')
        log = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', log).replace('\r', '\n')
    return {'update': {'ids': {
        'status': {'text': state.get('title', 'Ready to update Homebrew'), 'colour': 'systemRedColor' if state.get('error') else 'labelColor'},
        'progress': {'progress': state.get('step', 0) / 3},
        'run': {'enabled': not running, 'text': 'Running…' if running else 'Run'},
        'output': {'text': log or 'brew update && brew upgrade && brew cleanup\n\nPress Run to start.'},
    }}}


def main():
    root = directory()
    mode = sys.argv[1] if len(sys.argv) > 1 else 'poll'
    if mode == 'worker':
        worker(root, int(sys.argv[2]), sys.argv[3])
        return
    try:
        if mode == 'start':
            start(root)
        print(json.dumps(poll(root)))
    except Exception as error:
        print(json.dumps({'update': {'ids': {'status': {'text': f'{type(error).__name__}: {error}', 'colour': 'systemRedColor'}}}}))
        print(f'{type(error).__name__}: {error}', file=sys.stderr)


if __name__ == '__main__':
    main()
