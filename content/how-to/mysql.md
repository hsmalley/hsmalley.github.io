---
title: "How to MYSQL"
date: 2023-03-20
url: "/how-to/MySQL/"
description: "Lets do horrible things..."
tags: ["mariadb", "mysql"]
---

> [!warning] **March 2023 — this information is out of date; for historical purposes only.** Commands and versions may no longer work as shown; verify against current documentation. Queued for a refresh.

## Dump Database to a File

To backup, transfer, etc a database you will need to create a dump. You can dump all the databases or just a single data base. The difference is specifying a database name or the --all-databases flag.

> [!example]
>
> `mysqldump -u USER -p DatabaseNameHere > DatabaseNameHere-YYYY-MM-DD.sql`

> [!example]
>
> `mysqldump -u USER -p --all-databases | zstd >all-databases-YYYY-MM-DD.sql.zst`

You can also do the same over SSH. You can dump all or just a single database just like above. This is really handy for when you need to transfer a database to another server

> [!example]
>
> `mysqldump -u USER -p DATABASE | ssh USER@HOSTNAME mysql -u USER`

## Restoring a Database

> [!tip]
>
> You should do the above to dump the database first, just in case.\
> Unless you're REALLY sure of your backups…

To restore a database you're going to the same process in reverse. So let's take a compressed dump and put it back into mysql

> [!example]
>
> `mysql -u USER -p DatabaseNameHere < zstd DatabaseNameHere-YYYY-MM-DD.sql.zst`

> [!example]
>
> `zstd DatabaseNameHere-YYYY-MM-DD.sql.zst | ssh USER@HOSTNAME "mysql -u USER -p DatabaseNameHere"`

You can mix & match as needed. Just make sure you're backups are good otherwise someone's gonna get hurt real bad…

## Creating Databases

Let's say you need to create a database and user to connect to the database, you also need that user to be able to connect from the localhost and other systems.

First things first, create a password hash for the user. You can generate it a number of ways, the easiest for this example would be using mysql it self. You can also use python if needed/wanted. Another good resource for generating stuff is [RFC Tools](https://www.rfctools.com/)

> [!example]
>
> ```bash
> mysql -NBe "select password('PasswordHere')"
> ```
>
> [!example]
>
> ```bash
> python3 -c 'from hashlib import sha1; print("*" + sha1(sha1(b"PasswordHere").digest()).hexdigest().upper())'
> ```

Once you have the password hash for the user you want to create, use the following example to create your database

> [!example]
>
> ```sql
> CREATE DATABASE DatabaseNameHere;
> GRANT ALL PRIVILEGES ON DatabaseNameHere.* to 'UserNameHere'@'%' IDENTIFIED BY PASSWORD '*920018161824B14A1067A69626595E68CB8284CB';
> GRANT ALL PRIVILEGES ON DatabaseNameHere.* to 'UserNameHere'@'localhost' IDENTIFIED BY
> PASSWORD '*920018161824B14A1067A69626595E68CB8284CB';
> ```
