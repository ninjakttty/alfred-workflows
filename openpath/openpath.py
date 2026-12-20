"""Alfred path choices; paths are data, never shell commands."""

import json
import os
import re
import subprocess
import sys


def normalize_path(query):
    # Preserve literal spaces and quotes in existing filenames.
    path = os.path.expanduser(query)
    if not os.path.exists(path):
        path = os.path.expanduser(query.strip())
    if not os.path.exists(path):
        # Decode pasted shell escapes without evaluating shell expressions.
        path = os.path.expanduser(re.sub(r'\\(.)', r'\1', query.strip()))
    if not os.path.isabs(path):
        raise ValueError('Enter an absolute path or a path beginning with ~/')
    if not os.path.exists(path):
        # A copied file path remains useful after the file has been removed.
        parent = os.path.dirname(os.path.normpath(path))
        if not os.path.isdir(parent):
            raise ValueError('Path and containing folder do not exist')
        path = parent
    return os.path.normpath(path)


def results(query):
    if not query:
        return {'items': [{'title': 'Enter a file or folder path',
                           'subtitle': 'Example: ~/Library/Application Support/Hazel',
                           'valid': False}]}
    try:
        path = normalize_path(query)
    except ValueError as error:
        return {'items': [{'title': str(error), 'subtitle': query, 'valid': False}]}
    return {'items': [
        {'title': 'Open in iTerm',
         'arg': json.dumps(['iterm', path])},
        {'title': 'Open in Finder' if os.path.isdir(path) else 'Reveal in Finder',
         'arg': json.dumps(['finder', path])},
    ]}


def open_path(payload):
    action, query = json.loads(payload)
    path = normalize_path(query)
    if action == 'finder':
        subprocess.run(['/usr/bin/open'] + ([] if os.path.isdir(path) else ['-R'])
                       + [path], check=True)
    elif action == 'iterm':
        folder = path if os.path.isdir(path) else os.path.dirname(path)
        subprocess.run(['/usr/bin/osascript', 'open-iterm.applescript', folder], check=True)
    else:
        raise ValueError('Unknown action: ' + action)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--open':
        try:
            open_path(sys.argv[2])
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            print('Open Path: ' + str(error), file=sys.stderr)
            subprocess.run(['/usr/bin/osascript', '-e',
                            'on run argv\n display alert "Open Path" message (item 1 of argv) as warning\nend run',
                            str(error)], check=True)
            sys.exit(1)
    else:
        print(json.dumps(results(sys.argv[1] if len(sys.argv) > 1 else '')))
