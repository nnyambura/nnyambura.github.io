---
title: Cap
date: '2026-09-05'
summary: Tracing an IDOR to exposed packet captures, reused credentials, and Python
  capabilities for root access.
tags:
- Network security
- Web security
- Linux
platform: Hack The Box
os: Linux
status: retired
published: true
eligibility_source: https://labs.hackthebox.com/achievement/machine/2120988/351
---

------------------------------------------------------------------------

In this write-up, I demonstrate how I pawned the CAP machine on Hack The Box

![Screenshot 1](images/image-01.png)

<https://app.hackthebox.com/machines/Cap?tab=machine_walkthroughs>

## Enumeration

### Nmap

![Screenshot 2](images/image-02.png)

Open ports: 21, 22 & 80.

### FTP

Checked if it allows anonymous login but the login failed, which means the anonymous login was disabled.

### HTTP

From the nmap scan above, the result show there’s a Python-based server gunicorn running on port 80. Browsing the page showed the following:

![Screenshot 3](images/image-03.png)

The pages shows a security dashboard. Browsing through the dashboard tabs, I found that the page is running some system commands such as netstat and ipconfig verified through /ip & /netstat.

## Insecure Direct Object Reference

IDOR is a web-application vulnerability that allows one access data belonging to others users on the application without approval.

Upon browsing to the Security Snapshot, the URL changes to <http://10.129.108.235/data/1>. Changing the id to different numbers such as 0 allows us to view captures by other users in the application.

![Screenshot 4](images/image-04.png)

------------------------------------------------------------------------

## Foothold

After downloading .pcap from user of id 0, I opened wireshark for inspection and came across a user *nathan,* with their password: *Buck3tH4TF0RM3!*

The credentials gave access to the FTP service.

![Screenshot 5](images/image-05.png)

Here, we get a user.txt file which contains the user flag.

### **Password Reuse**

The same credentials gave access to ssh.

![Screenshot 6](images/image-06.png)

------------------------------------------------------------------------

## Privilege Escalation

Transfered the linpeas.sh script, ran it on the target and revealed something interesting. Under capabilities, we find that /usr/bin/python3.8 binary has some capabilities set which could allow any user to set their id. In this case, I changed the id to 0 which is root’s and boom, I got root access.

![Screenshot 7](images/image-07.png)

For the privilege escalation, I used a one-liner from GTFO bins:

``` bash
python -c 'import os; os.setuid(0); os.execl("/bin/sh", "sh")'
```

![Screenshot 8](images/image-08.png)

This could also have been done by invoking the python shell and setting the user id to 0.

``` bash
python #invokes the python shell
import os
os.setuid(0)
os.system("sh")
```

Tagged in <a href="https://medium.com/tag/htb" class="p-tag">Htb</a>, <a href="https://medium.com/tag/ctf" class="p-tag">Ctf</a>, <a href="https://medium.com/tag/cybersecurity" class="p-tag">Cybersecurity</a>

By <a href="https://medium.com/@cyb3rk1ngg" class="p-author h-card">knjoroge</a> on [September 5, 2026](https://medium.com/p/52c3464c63ad).

<a href="https://medium.com/@cyb3rk1ngg/cap-htb-52c3464c63ad" class="p-canonical">Canonical link</a>

Exported from [Medium](https://medium.com) on November 26, 2026.
