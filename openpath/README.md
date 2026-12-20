# Open Path

Type `openpath ` followed by a file or folder path, then choose **Open in iTerm** or **Open in Finder**.

Paths can contain spaces without escaping or quotes, for example:

```text
openpath ~/Library/Application Support/Hazel
```

Shell-style backslash escapes are also accepted, for example `openpath \~/temp/hello\ world/gohere`. Existing literal paths take precedence over decoding escapes.

For files, iTerm opens the containing folder in a new tab and Finder reveals the file. For folders, both open that folder. iTerm creates a window if needed. If a file is missing but its containing folder exists, both choices open that folder. If neither exists, Alfred shows a non-actionable error.

Use absolute paths or `~/` paths. Paths are treated literally; shell commands, variables and wildcards are not evaluated. This workflow accepts typed or pasted paths only.

Requires Alfred with Powerpack and iTerm2. macOS may request permission for Alfred to control iTerm.

Author: Yuri Parsons • https://www.ninjakitty.net
