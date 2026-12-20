import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import openpath


class PathTests(unittest.TestCase):
    def test_literal_names_and_file_actions(self):
        with tempfile.TemporaryDirectory(prefix='Open Path ') as tmp:
            folder = Path(tmp) / "quotes ' and \" $HOME $(touch nope); café"
            folder.mkdir()
            file = folder / 'a file.txt'
            file.touch()
            for path in (folder, file):
                items = openpath.results(str(path))['items']
                self.assertEqual(len(items), 2)
                self.assertEqual(json.loads(items[1]['arg']), ['finder', str(path)])
                with patch('openpath.subprocess.run') as run:
                    openpath.open_path(items[1]['arg'])
                    expected = ['/usr/bin/open'] + ([] if path.is_dir() else ['-R']) + [str(path)]
                    run.assert_called_once_with(expected, check=True)
                with patch('openpath.subprocess.run') as run:
                    openpath.open_path(items[0]['arg'])
                    run.assert_called_once_with(['/usr/bin/osascript', 'open-iterm.applescript', str(folder)], check=True)

    def test_escaped_paths(self):
        with tempfile.TemporaryDirectory(prefix='Open Path ') as tmp:
            folder = Path(tmp) / "hello world 'quotes' $HOME; café"
            folder.mkdir()
            escaped = ''.join('\\' + char if char in " \\'\"$;" else char
                              for char in str(folder))
            self.assertEqual(openpath.normalize_path(escaped), str(folder))
            self.assertEqual(openpath.normalize_path(escaped + '/missing'), str(folder))
            with patch('openpath.os.path.expanduser', side_effect=lambda path: path.replace('~/', tmp + '/', 1)):
                child = Path(tmp) / 'hello world'
                child.mkdir()
                self.assertEqual(openpath.normalize_path(r'\~/hello\ world'), str(child))

    def test_existing_backslash_names_take_precedence(self):
        with tempfile.TemporaryDirectory() as tmp:
            literal = Path(tmp) / r'hello\ world'
            literal.mkdir()
            (Path(tmp) / 'hello world').mkdir()
            self.assertEqual(openpath.normalize_path(str(literal)), str(literal))

    def test_home_and_invalid_paths(self):
        self.assertEqual(openpath.normalize_path('~/Library/Application Support'), str(Path.home() / 'Library/Application Support'))
        for query in ('', '/no-such-openpath-folder/file.txt', 'relative/path'):
            self.assertFalse(openpath.results(query)['items'][0]['valid'])

    def test_deleted_path_is_checked_again(self):
        with tempfile.NamedTemporaryFile() as file:
            payload = openpath.results(file.name)['items'][0]['arg']
        with patch('openpath.subprocess.run') as run:
            openpath.open_path(payload)
            run.assert_called_once_with([
                '/usr/bin/osascript', 'open-iterm.applescript',
                str(Path(file.name).parent),
            ], check=True)

    def test_missing_file_opens_existing_parent(self):
        with tempfile.TemporaryDirectory(prefix='Open Path ') as tmp:
            missing = Path(tmp) / 'removed file.png'
            items = openpath.results(str(missing))['items']
            self.assertEqual([item['title'] for item in items],
                             ['Open in iTerm', 'Open in Finder'])
            self.assertEqual(json.loads(items[1]['arg']), ['finder', tmp])
            with patch('openpath.subprocess.run') as run:
                openpath.open_path(items[1]['arg'])
                run.assert_called_once_with(['/usr/bin/open', tmp], check=True)
            self.assertFalse(openpath.results(str(missing / 'file.png'))['items'][0]['valid'])


if __name__ == '__main__':
    unittest.main()
