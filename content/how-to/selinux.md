---
title: "SELINUX"
description: "SELinux notes — explicitly a work in progress: packages and getting started with policy management."
date: 2023-09-29
url: "/how-to/SELINUX/"
description: "[!danger]
WORK IN PROGRESS"
tags: ["linux", "security", "selinux"]
---

> [!info] **September 2023 — kept as originally published.** Versions and commands may be stale; verify before use. Queued for a refresh.

> [!danger]\
> WORK IN PROGRESS

```
sudo yum install policycoreutils-python-utils
```
```
sudo grep audit.log /var/log/messages | audit2why
sudo grep audit.log /var/log/messages | audit2allow --module-package=auditdlocal
sudo semodule --install auditdlocal.pp
```
```
sudo ausearch --raw | audit2why
sudo ausearch --raw | audit2allow --module-package=auditdlocal
sudo semodule --install auditdlocal.pp
```
```
auditdlocal.pp
    <binary>
```
```
auditdlocal.te
    module auditdlocal 1.0;

    require {
        type var_log_t;
        type auditd_t;
        class file { create open read setattr };
    };

    allow auditd_t var_log_t:file { create open read setattr };
```
```
sudo checkmodule -M -m -o auditdlocal.mod auditdlocal.te
sudo semodule_package -o auditdlocal.pp -m auditdlocal.mod
sudo semodule --install auditdlocal.pp
```
