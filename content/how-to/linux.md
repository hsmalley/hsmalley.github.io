---
title: "Linux"
description: "Linux notes from the field: swap accounting, block device care, and day-to-day admin tasks."
date: 2023-03-20
url: "/how-to/Linux/"
tags: ["linux"]
---

> [!info] **March 2023 — kept as originally published.** Versions and commands may be stale; verify before use. Queued for a refresh.

## See Swap Usages

```bash
smem -t -p
```
## Setting Block Devices to Read-Only

```bash
hdparm -r1 /dev/sdX
blockdev --setro /dev/sdX
```
> [!example]
>
> \`\`\`shell\
> sudo hdparm -r0 /dev/sdc
>
> /dev/sdc:\
> setting readonly to 0 (off)\
> readonly      =  1 (on)\
> \`\`\`

## Error Checking

Systemd failed units

```
systemctl --failed --all
```
Error logs

```
journalctl -p 3 -xb
```
Broken symlinks

```
find / -xtype l -print
```
## Files Open

```
lsof -iTCP -n -P -F pcnfT
```
## STRACE

<https://access.redhat.com/solutions/6189481>

```
strace -ftttTvyyo /tmp/rpm-strace.out -s 4096
```
## Memory Usage

```
ps -e -o pid,vsz,comm= | sort -n -k 2 | tail -n 5
ps aux | head -1; ps aux | sort -rnk 4 | head -5
ps aux | awk '{print $6/1024 " MB\t\t" $2 "\t" $11}' | sort -n
```
## Linux Version Checking

```
lsb_release
cat /etc/*release
```
RHEL / CENTOS

```
yum install redhat-lsb-core
```
## KSWAP0 is Eating My CPU

When kswap0 is taking 100% of the CPU and/or you're seeing errors like the following then you're running into a problems that were most likely fixed in a later kernel version.

```
kswapd0: page allocation failure: order:0, mode:0x20
systemd-journal: page allocation failure: order:0, mode:0x20
```
The gist of what is going on is that you're running out of kernel memory and it can not allocate more pages for itself. This is dead giveaway that your vm.min_free_kbytes value is most likely too low. I've seen this happen most often on boxes that have long uptimes and use services in the kernel space eg. NFS backends.

> [!info]
>
> If you look at the error you'll see order:0; that means that the kernel can not allocate more pages for it self. If it were order:1 that would mean that it could not allocate 2 pages, order:4 would be 16 page requests.
>
> The mode parameter is a bit field that specifies the type of memory allocation that was requested. The value 0x20 indicates that the allocation was made from the kernel’s slab cache.
>
> Using a tool like vmstat you can see what the memory limits are and where it's running out of memory. In this case it's most likely expired slabs taking up space that the kernel can't reclaim.

To fix this problem upgrading the kernel is normally the best option as this was a known bug in some kernel versions. However in the event this is not possible for whatever reasons run the following commands as they will expand the kernel memory to 1GB, allow the kernel to reclaim memory, and drop the caches. This should stop kswapd from eating the cpu and should allow the kernel to have access to more memory.

> [!note]
>
> You may need to change 1 to 2 (or 3) on drop caches to make it more aggressive in freeing up memory. In this case using a value of 3 would make sense due to the request coming from the slab cache.\
> See vm.txt for more information

```bash
sysctl vm.min_free_kbytes
sysctl vm.zone_reclaim_mode
sudo sed -i '${s/$/'"\nvm.min_free_kbytes = 1048576"'/}' /etc/sysctl.conf
sudo sed -i '${s/$/'"\nvm.zone_reclaim_mode = 1"'/}' /etc/sysctl.conf
sudo sysctl -p
echo 1 | sudo tee /proc/sys/vm/drop_caches
```
> [!warning]
>
> Normally we want vm.zone_reclaim_mode to be set at 0 (the default) for file servers, like NFS, because caching is more important for them. However in this case I set it to 1 so that I can make sure that it's getting enough memory. You'll need to change this on a case by case basis depending on your systems & data. You should consider changing this back to 0 once the system is stable so that services like NFS can take advantage of caching.

> [!info]
>
> [Linux Kernel Tuning: page allocation failure \| Hernan Vivani's Blog](https://vivani.net/2022/06/14/linux-kernel-tuning-page-allocation-failure/)
>
> [Several "page allocation failure. order:1, mode:0x20" messages are seen on the console after upgrade to Red Hat Enterprise Linux 6.2 - Red Hat Customer Portal](https://access.redhat.com/solutions/90883)
>
> [What do the components in a page allocation failure message mean ? - Red Hat Customer Portal](https://access.redhat.com/solutions/74573)
>
> [kernel.org/doc/Documentation/sysctl/vm.txt](https://www.kernel.org/doc/Documentation/sysctl/vm.txt)
>
> [Chris's Wiki :: blog/linux/DecodingPageAllocFailures (utoronto.ca)](https://utcc.utoronto.ca/~cks/space/blog/linux/DecodingPageAllocFailures)
>
> [Physical Page Allocation (kernel.org)](https://kernel.org/doc/gorman/html/understand/understand009.html)

## DNF / YUM Repo Mirroring, Syncing, Creation

Mirroring, Syncing, and Creating repos

**Yum:**\
sudo yum install yum-utils createrepo

**DNF:**\
sudo dnf install dnf-utils createrepo

To do the initial sync

```
mkdir -p /mnt/your/repo/mirror/here
reposync --repoid=REPOID --arch=x86_64 --plugins --download_path=/mnt/your/repo/mirror/here
```
This will sync whatever repoid (eg epel) you specify, only the x86_64 packages, will allow it to use the yum/dnf plugins, and sync it to your mirror dir. Omitting the repoid flag will sync ALL the repos on the system (/etc/yum.repos.d/)

Once the mirror is created you can sync it, verify it, and delete the old packages

```
reposync --repoid=REPOID -arch=x86_64 --plugins --gpgcheck --delete --download_path=/mnt/your/repo/mirror/here
```
If you need to do a quick sync you can add `--newest-only` and it will just sync the newest packages. Adding the `--download-metadata` flag might be needed for some repos. For example if you want to directly use the repo without running createrepo on it.

If you have a collection of RPMs that need to be put together in a repo, update a repo after running reposync, or fix a local mirror with bad metadata, use the `createrepo` command.

```
createrepo /mnt/your/repo/mirror/here
```
If you have a large repo you will want to setup a cache. This will improve your entire repo creation speed at the cost of some disk space.

```
mkdir -p /mnt/your/repo/mirror/here/.repocache
createrepo --update --deltas --cachedir /mnt/your/repo/mirror/here/.repocache /mnt/your/repo/mirror/here
```
If you're having problems you can use the `--workers` flag to set the number workers. By default it will use as many workers as you have threads. Another way of speeding up the process is to remove the `--deltas` flag to prevent it from generating deltas. It may also be prudent to set nice & ionice levels depending on your system. For non-ssd storage, and/or SAN storage, I typically recommend limiting workers to no more than half of the available threads, nice level of 15, and ionice class of 3. This will make sure the system has plenty of resources to handle large repos without impacting other services. For SSD backed storage, especially local SSDs, ionice typically is not needed unless your storage throughput is limited by something like LUKS.

> [!info]
>
> [Redhat Monitoring and managing system status and performance](https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/8/html-single/monitoring_and_managing_system_status_and_performance/index#doc-wrapper)
>
> PDF - Redhat Monitoring and managing system status and performance.pdf (local copy, not published)

## Security

Harding the boxes

> [!info]
>
> PDF - Redhat Enterprise Linux 8 Security Hardening.pdf (local copy, not published)\
> [\## NIST National Checklist for Red Hat Enterprise Linux 8.x](https://ncp.nist.gov/checklist/909)

## IO

<https://serverfault.com/questions/169676/how-to-check-disk-i-o-utilization-per-process>\#\>

[](https://serverfault.com/posts/588716/timeline)

You can use *pidstat* to print cumulative io statistics per process every 20 seconds with this command:

```
# pidstat -dl 20
```
Each row will have following columns:

- PID - process ID
- kB_rd/s - Number of kilobytes the task has caused to be read from disk per second.
- kB_wr/s - Number of kilobytes the task has caused, or shall cause to be written to disk per second.
- kB_ccwr/s - Number of kilobytes whose writing to disk has been cancelled by the task. This may occur when the task truncates some dirty pagecache. In this case, some IO which another task has been accounted for will not be happening.
- Command - The command name of the task.

[](https://serverfault.com/posts/466342/timeline)

Nothing beats ongoing monitoring, you simply cannot get time-sensitive data back after the event…

There are a couple of things you *might* be able to check to implicate or eliminate however—`/proc` is your friend.

```
sort -n -k 10 /proc/diskstats
sort -n -k 11 /proc/diskstats
```
Fields 10, 11 are accumulated written sectors, and accumulated time (ms) writing. This will show your hot file-system partitions.

```
cut -d" " -f 1,2,42 /proc/[0-9]*/stat | sort -n -k +3
```
Those fields are PID, command and cumulative IO-wait ticks. This will show your hot processes, though only *if they are still running*. (You probably want to ignore your filesystem journalling threads.)

The usefulness of the above depends on uptime, the nature of your long running processes, and how your file systems are used.

Caveats: does not apply to pre-2.6 kernels, check your documentation if unsure.

`$ sudo iotop -ao` \# (-a accumulated; -o show only processes with activity)

sar -d\
iostat -y 5\
ioping

<https://www.opsdash.com/blog/disk-monitoring-linux.html>
