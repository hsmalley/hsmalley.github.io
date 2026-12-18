---
title: "SVN"
date: 2023-03-20
url: "/how-to/SVN/"
description: "Apache Subversion"
tags: ["svn"]
---

> [!info] **March 2023 — kept as originally published.** Versions and commands may be stale; verify before use. Queued for a refresh.

> [!info]
>
> Make sure your EDITORs are setup, if in doubt
>
> ```bash
> export EDITOR=vim; export SVN_EDITOR=vim
> ```
## Common SVN Commands

### Checking out a Repo

> [!example]
>
> ```bash
> svn co https://sams-fantasic-hams.io/repos/scripts
> ```
This will checkout the scripts directory the repos.

### Checking the Status

> [!example]
>
> ```bash
> svn info
> svn status
> svn log
> svn log --diff
> ```
With the above commands it will assume your current working directory as the path. You can use a file path such as `~/svn/scripts` you can also a URI like `file:///home/user/svn/scripts/file_or_dir_here` or `https://sams-fantasic-hams.io/repos/scripts/file_or_dir_here`

When using `svn log` commands you should pipe it into `less` or `head` otherwise there will be a lot of information in your terminal

### Committing Changes

> [!example]
>
> ```bash
> svn commit -m "Commit Message Here"
> ```
### Adding a New File

> [!example]
>
> ```bash
> svn add NewFileHere
> ```
### Creating a New Directory

> [!example]
>
> ```bash
> svn mkdir NewDirHere
> ```
### Removing a Data

> [!example]
>
> ```bash
> svn rm DataToRemoveHere
> ```
### Reverting Changes

> [!example]
>
> ```bash
> svn merge -r current_version:previous_version
> ```
There is a shortcut to just revert the latest change `svn merge -c -REV .` or if you need to do multiple commits add them with a comma `svn merge -c -REV,-REV .`

Once you do that, you will then need to commit the changes. `svn commit -m "Reverted to REV"`

### Accept Server Cert

```bash
svn --trust-server-cert 
svn --trust-server-cert --non-interactive
```
