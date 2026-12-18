---
title: "Apple Filing Protocol (AFP)"
date: 2023-04-22
url: "/how-to/AFP/"
description: "Runs on port 548"
tags: ["afp"]
---

> [!warning] **April 2023 — this information is out of date; for historical purposes only.** Commands and versions may no longer work as shown; verify against current documentation. Queued for a refresh.

Runs on port 548

Use netatalk to get the latest (final) spec of AFP running on your systems. Uses krb5 if you have it setup. Man pages tell you want to do.

The short version is this: Install netatalk & avahi, open the ports on your FW, edit your `/etc/netatalk/afp.conf` file to add your shares. (Re)Start the netatalk service. Enjoy your shares and time machine. I tested this under Rocky 8 (CentOS 7 has since gone EOL). YMMV

```
;  
; Netatalk 3.x configuration file  
;  

[Global]  
; enable spotlight
spotlight = yes
; play nice with samba
ea = samba  

; If you want to share your home(s)
;[Homes]  
;basedir regex = /home  

; enable timemachine for backups
[timemachine]  
path = /hot-tub/timemachine/
time machine = yes  
vol size limit = 250000
; this limits it to 250GB

;[AllTheFiles]  
;path = /I/EAT/YOUR/FREE/SPACE  

[MyVol1]  
path = /I/Like/Cheese

[MyVolumename2]  
path = /Data/Path/Here
```
