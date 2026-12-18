---
title: "VIM (and VI)"
description: "VIM and vi quick reference: the essential quit, write, and force-quit commands."
date: 2023-03-20
url: "/how-to/VIM/"
tags: ["vim"]
---

> [!example]
>
> `:q` - Quit\
> `:q!` - Force Quit, DO NOT SAVE\
> `:wq` - Write (Save) Changes & Quit\
> `:wq!` - Write Changes & Force Quit

> [!example]
>
> `:set paste`

> [!example]
>
> `:%s/STRING_OR_REGEX/REPLACE_WITH/g` \> `:%s/BADSTRING/GOODSTRING/g` \> `:%s/192\.168\.100\.100/10.100.100.100/g`

> [!example]
>
> `:%s/\s\+$//`

> [!example]
>
> `qq`
