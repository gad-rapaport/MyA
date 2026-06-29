# osint — holehe

[holehe](https://github.com/megadose/holehe) checks whether an email address is
registered on 120+ websites (Twitter, Instagram, Spotify, etc.) using forgot-password
and registration endpoints, **without alerting the target**. It is an email-based OSINT
reconnaissance tool.

> Use only against accounts/addresses you own or are authorized to investigate.

## Why it was installed from PyPI instead of git-cloned

This folder was set up inside a Claude Code cloud session whose network policy blocks
`git clone` from `github.com`. PyPI is allowed, so holehe was installed from its published
package (`pip install holehe`) — same tool, same version, just a different delivery channel.
The Python virtualenv (`venv/`) is git-ignored; recreate it anywhere with `setup.sh`.

## Setup

```bash
./setup.sh
```

This creates a local `venv/` and installs holehe (v1.61).

## Usage

```bash
# via the wrapper
./run.sh target@example.com

# only show sites where the email is registered
./run.sh target@example.com --only-used

# write results to a CSV
./run.sh target@example.com -C

# or call the binary directly
./venv/bin/holehe --help
```

## Common options

| Flag | Meaning |
|------|---------|
| `--only-used` | Show only sites where the email is in use |
| `-C`, `--csv` | Save results to a CSV file |
| `-T N`, `--timeout N` | Per-request timeout in seconds (default 10) |
| `--no-color` | Plain (uncolored) output |
| `-NP` | Skip password-recovery checks |
