---
title: "Windows"
date: 2023-03-20
url: "/how-to/Windows/"
tags: ["chocolatey", "powershell", "windows", "winget"]
---

## Setup Script

Here's a really good looking [setup script](https://gist.github.com/mikepruett3/7ca6518051383ee14f9cf8ae63ba18a7) that's actively maintained

```powershell
PowerShell -NoProfile -ExecutionPolicy Bypass -Command "iex ((New-Object System.Net.WebClient).DownloadString('https://gist.githubusercontent.com/mikepruett3/7ca6518051383ee14f9cf8ae63ba18a7/raw/shell-setup.ps1'))"
```
\[\[shell-setup.ps1\]\]
