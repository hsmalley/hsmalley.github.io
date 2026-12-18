---
title: "MacOS"
description: "macOS terminal notes, including sudo authentication with Touch ID."
date: 2023-10-07
url: "/how-to/macOS/"
tags: ["macos"]
---

> [!info] **October 2023 — kept as originally published.** Versions and commands may be stale; verify before use. Queued for a refresh.

## Sudo w/ Touch ID

Add the following to `/etc/pam.d/sudo`

```
auth       sufficient     pam_tid.so
```
## Problems with Sed

If you're getting problems using `sed -i` that is because macOS/OSX version of `sed` expects an argument after `-i`, the suffix to use for the backup files. This is not the same with GNU `sed`.

```
sed: 1: "./.DS_Store": invalid command code .
```
So to work around this do `-i ""` or `-i .bak`.

## Tips

Show hidden files - Command + Shift + . (period)
