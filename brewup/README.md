# Brewup

[Install](brewup.alfredworkflow). Requires Alfred 6 with Powerpack, Homebrew, and `/usr/bin/python3` (Apple Command Line Tools).

Type `brewup` and press Return. Click **Run**, or press **⌘Return**, to run:

```sh
brew update && brew upgrade && brew cleanup
```

Progress and command output appear inside Alfred. Commands stop on the first failure, showing the exit code and preserving output. Only one job runs at a time. Dismissing Alfred leaves the job running; reopen `brewup` to see its current state. The progress bar counts completed commands, rather than estimating download progress.

Homebrew is found at `/opt/homebrew/bin/brew`, `/usr/local/bin/brew`, or on Alfred's PATH. Commands run without interactive input. If an upgrade requires a password or other interaction, its error appears in the log; perform that upgrade in your terminal.

Full output is retained as `output.log` in Alfred's workflow cache, alongside `state.json`. Starting a new job replaces the previous output.

![Brewup](screenshots/preview.png)

Verification: Automated tests cover command order, failure handling, duplicate locking, and interrupted job detection. Alfred UI schema checks and plist validation pass. The installed workflow opens in Alfred, runs Homebrew, displays live output, and disables Run while a job is active. The current Homebrew upgrade is still running; a complete successful update/upgrade/cleanup cycle has not been verified.
