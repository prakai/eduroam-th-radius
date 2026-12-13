#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check.py -- ตรวจระบบ eduroam IdP ก่อนเปิดใช้งานจริง และตรวจซ้ำเมื่อมีปัญหา

สิ่งที่สคริปต์นี้แทน
    รายการตรวจท้ายบทที่ 2 ของคู่มือ ซึ่งเดิมเป็นข้อความให้คนไล่เอง
    และคำสั่งทดสอบกระจัดกระจายหลายคำสั่ง

ผลลัพธ์
    รายงานบนหน้าจอ และไฟล์รายงานหนึ่งไฟล์ที่ **ส่งต่อให้ผู้ดูแลได้ทันที**
    ไฟล์รายงานมีสองส่วน คือส่วนที่คนอ่าน และส่วนที่เครื่องอ่านรูป คีย์=ค่า
    **ไม่มีค่าความลับใดอยู่ในรายงาน** ความลับถูกแทนด้วยลายนิ้วมือสั้น ๆ
    ซึ่งใช้เทียบได้ว่าตรงกับที่ผู้ดูแลออกให้หรือไม่ โดยไม่เปิดเผยค่าจริง

รหัสรายการตรวจ
    conf.*  คอนฟิก
    cert.*  ใบรับรอง
    sec.*   ความปลอดภัยก่อนเปิดใช้งาน
    nro.*   การเชื่อมต่อกับ eduroam-TH NRO
    idp.*   การยืนยันตัวตนจริงด้วย EAP
    tmpl.*  รุ่นของชุดคอนฟิก

    รหัสเหล่านี้ตั้งใจให้ใช้คำศัพท์ชุดเดียวกับ IdP Probe ของ eduroam-mon
    เพื่อให้ผู้ดูแลอ่านผลจากในสถาบันและจากศูนย์กลางด้วยคำเดียวกัน

วิธีใช้
    python3 check.py                        ตรวจเฉพาะในเครื่อง ไม่แตะเครือข่าย
    python3 check.py --network              ตรวจการติดต่อ NRO ด้วย
    python3 check.py --user u@realm         ทดสอบ EAP ด้วยบัญชีจริง
                                            (รหัสผ่านถามตอนรัน หรือตั้ง
                                             ตัวแปรสภาพแวดล้อม EDUROAM_TEST_PASSWORD)
    python3 check.py --local-secret SECRET  secret ของ client ที่ใช้ยิงทดสอบ
    python3 check.py --confdir DIR          ไดเร็กทอรี่คอนฟิก
    python3 check.py --report PATH          ที่เก็บไฟล์รายงาน
"""

import getpass
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time

PASS, FAIL, WARN, SKIP = "PASS", "FAIL", "WARN", "SKIP"
LABEL = {PASS: "ผ่าน", FAIL: "ไม่ผ่าน", WARN: "ข้อสังเกต", SKIP: "ข้ามไป"}

NRO1_IP = "202.28.112.6"
NRO2_IP = "202.28.197.6"

# nro2 ยังไม่เปิดให้บริการจนถึงวัน cut-off ระหว่างนี้การติดต่อไม่ได้
# จึงเป็นข้อสังเกต ไม่ใช่ความผิดพลาด
# **เมื่อ cut-off เสร็จแล้ว ให้เปลี่ยนค่านี้เป็น False เพื่อให้รายงานเป็นไม่ผ่าน**
NRO2_IN_GRACE = True

results = []


def add(cid, status, msg, detail=""):
    results.append({"id": cid, "status": status, "msg": msg, "detail": detail})


def fingerprint(value):
    """ลายนิ้วมือสั้นของความลับ ใช้เทียบว่าตรงกันหรือไม่โดยไม่เปิดเผยค่า"""
    if not value:
        return "-"
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:8]


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def active_lines(text):
    """คืนบรรทัดที่ไม่ใช่คอมเมนต์ทั้งบรรทัด พร้อมเลขบรรทัด"""
    out = []
    for n, line in enumerate(text.split("\n"), 1):
        if line.strip().startswith("#") or not line.strip():
            continue
        out.append((n, line))
    return out


def no_comment(text):
    return "\n".join(l for _, l in active_lines(text))


def value_of(text, key):
    """ดึงค่าของคีย์แรกที่เจอในบรรทัดที่ไม่ใช่คอมเมนต์"""
    pat = re.compile(r"^[ \t]*%s[ \t]*=[ \t]*(.+?)[ \t]*(?:#.*)?$" % re.escape(key))
    for _, line in active_lines(text):
        m = pat.match(line)
        if m:
            return m.group(1).strip().strip('"').strip("'")
    return None


def run(cmd, env=None, timeout=60, stdin_data=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           env=env, input=stdin_data)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, "ไม่พบคำสั่ง %s" % cmd[0]
    except subprocess.TimeoutExpired:
        return 124, "คำสั่ง %s ใช้เวลานานเกินกำหนด" % cmd[0]


# ------------------------------------------------------------------ tmpl

def check_template(cd, info):
    ver = read(os.path.join(cd, "VERSION"))
    if not ver:
        add("tmpl.version", WARN,
            "ไม่พบไฟล์ VERSION จึงบอกไม่ได้ว่าใช้ชุดคอนฟิกรุ่นใด",
            "ถ้าขอความช่วยเหลือ ผู้ดูแลจะไม่รู้ว่าเทียบกับรุ่นไหน")
        return
    for line in ver.split("\n"):
        if "=" in line:
            k, v = line.split("=", 1)
            info["template." + k.strip().replace("TEMPLATE_", "").lower()] = v.strip()
    add("tmpl.version", PASS,
        "ชุดคอนฟิกรุ่น %s" % info.get("template.version", "ไม่ทราบ"))


# ------------------------------------------------------------------ conf

def freeradius_binary():
    for name in ("freeradius", "radiusd"):
        if shutil.which(name):
            return name
    return None


def check_syntax(cd, info):
    binary = freeradius_binary()
    if not binary:
        add("conf.syntax", SKIP, "ไม่พบคำสั่ง freeradius ในเครื่องนี้")
        return
    rc, out = run([binary, "-XC", "-d", cd], timeout=180)
    m = re.search(r"FreeRADIUS Version ([0-9.]+)", out)
    if m:
        info["freeradius.version"] = m.group(1)
    if "Configuration appears to be OK" in out:
        add("conf.syntax", PASS, "freeradius -XC ผ่าน")
    else:
        tail = [l for l in out.split("\n") if l.strip()][-6:]
        add("conf.syntax", FAIL, "freeradius -XC ไม่ผ่าน",
            "\n".join(tail))


def detect_realm(cd, site):
    if site.get("REALM"):
        return site["REALM"]
    proxy = read(os.path.join(cd, "proxy-eduroam.conf"))
    if proxy:
        for _, line in active_lines(proxy):
            m = re.match(r"^realm\s+([a-z0-9][a-z0-9.-]*)\s*\{", line)
            if m and not m.group(1).startswith("~"):
                return m.group(1)
    return None


def check_realm_consistency(cd, realm, info):
    if not realm:
        add("conf.realm.consistent", SKIP,
            "หา realm ของสถาบันไม่ได้ จึงตรวจความสอดคล้องไม่ได้")
        return
    esc = realm.replace(".", "\\.")
    info["site.realm"] = realm

    expect = [
        ("proxy-eduroam.conf", "realm %s {" % realm, "บล็อก realm ของสถาบัน"),
        ("proxy-eduroam.conf", "realm ~.%s {" % realm, "บล็อก realm ของ sub-realm"),
        (os.path.join("sites-available", "eduroam"),
         '&Realm == "%s"' % realm, "เงื่อนไข realm ใน authorize"),
        (os.path.join("sites-available", "eduroam"),
         "/\\.%s$/" % esc, "regex ของ sub-realm"),
        ("eduroam-realm-checks.conf", "%s$/i" % esc,
         "regex กั้นชุดกรองโดเมน"),
    ]
    missing = []
    for fname, needle, what in expect:
        text = read(os.path.join(cd, fname))
        if text is None:
            missing.append("%s (ไม่พบไฟล์ %s)" % (what, fname))
        elif needle not in no_comment(text):
            missing.append("%s ในไฟล์ %s" % (what, fname))

    if missing:
        add("conf.realm.consistent", FAIL,
            "realm %s ยังไม่ครบทุกจุดที่ต้องตรงกัน ขาด %d จุด"
            % (realm, len(missing)),
            "\n".join("  - " + m for m in missing))
    else:
        add("conf.realm.consistent", PASS,
            "realm %s ตรงกันครบทั้ง 5 จุดในไฟล์คอนฟิก" % realm)

    # emailAddress ในไฟล์ใบรับรอง
    bad = []
    for f in ("ca.cnf", "server.cnf", "client.cnf"):
        text = read(os.path.join(cd, "certs", f))
        if text is None:
            continue
        found = False
        for line in text.split("\n"):
            if re.match(r"^emailAddress\s*=", line.strip()):
                val = line.split("=", 1)[1].strip()
                if val.endswith("@" + realm):
                    found = True
        if not found:
            bad.append(f)
    if bad:
        add("conf.realm.certs", WARN,
            "emailAddress ในไฟล์ใบรับรองยังไม่ลงท้ายด้วย @%s" % realm,
            "ไฟล์ " + ", ".join(bad))
    else:
        add("conf.realm.certs", PASS,
            "emailAddress ในไฟล์ใบรับรองลงท้ายด้วย @%s" % realm)


def check_operator_name(cd, realm):
    site = read(os.path.join(cd, "sites-available", "eduroam"))
    if site is None:
        add("conf.operator_name", SKIP, "ไม่พบ sites-available/eduroam")
        return
    found = None
    for _, line in active_lines(site):
        m = re.search(r'Operator-Name\s*:=\s*"([^"]*)"', line)
        if m:
            found = m.group(1)
    if found is None:
        add("conf.operator_name", FAIL,
            "ไม่พบการตั้ง Operator-Name ในส่วน pre-proxy",
            "NRO ใช้ค่านี้ระบุว่าคำขอมาจากสถาบันใด")
    elif realm and found == "1" + realm:
        add("conf.operator_name", PASS, "Operator-Name เป็น %s" % found)
    else:
        add("conf.operator_name", FAIL,
            "Operator-Name เป็น %s ซึ่งควรเป็น 1%s" % (found, realm or "<realm>"),
            "ต้องเป็นเลข 1 ติดกับ realm โดยไม่มีจุดหรือเว้นวรรคคั่น")


def check_nro_pool(cd):
    proxy = read(os.path.join(cd, "proxy-eduroam.conf"))
    site = read(os.path.join(cd, "sites-available", "eduroam"))
    clients = read(os.path.join(cd, "clients-eduroam.conf"))
    if proxy is None:
        add("conf.nro.pool", SKIP, "ไม่พบ proxy-eduroam.conf")
        return
    body = no_comment(proxy)

    homes = re.findall(r"home_server\s+(eduroam-th-[12])\s*\{", body)
    pool = re.search(r"home_server_pool\s+eduroam-th\s*\{(.*?)\n\}", body, re.S)
    members = re.findall(r"home_server\s*=\s*(\S+)", pool.group(1)) if pool else []
    ptype = value_of(pool.group(1), "type") if pool else None

    problems = []
    for name in ("eduroam-th-1", "eduroam-th-2"):
        if name not in homes:
            problems.append("ไม่ได้นิยาม home_server %s" % name)
        if name not in members:
            problems.append("%s ไม่ได้อยู่ใน pool eduroam-th" % name)
    if clients:
        cbody = no_comment(clients)
        for name in ("eduroam-th-1", "eduroam-th-2"):
            if ("client %s {" % name) not in cbody:
                problems.append("ไม่ได้ลงทะเบียน client %s" % name)

    if problems:
        add("conf.nro.both", FAIL,
            "ยังไม่ได้ตั้ง nro1 และ nro2 ให้ครบทั้งคู่",
            "\n".join("  - " + p for p in problems)
            + "\n  ถ้าตั้งไว้เครื่องเดียว ผู้ใช้ของสถาบันที่โรมมิ่งอยู่ที่อื่น"
              "\n  จะใช้งานไม่ได้เป็นบางครั้ง ซึ่งหาสาเหตุยาก")
    else:
        add("conf.nro.both", PASS, "ตั้ง nro1 และ nro2 ครบทั้งคู่")

    if ptype == "keyed-balance":
        add("conf.nro.pool", PASS, "pool eduroam-th เป็นชนิด keyed-balance")
    elif ptype == "load-balance":
        add("conf.nro.pool", FAIL,
            "pool eduroam-th เป็นชนิด load-balance",
            "load-balance กระจายทีละแพ็กเกต ทำให้แพ็กเกตของการสนทนา EAP\n"
            "ชุดเดียวกันไปคนละเครื่อง แล้วการยืนยันตัวตนล้มเหลวแบบสุ่ม\n"
            "ให้เปลี่ยนเป็น keyed-balance")
    elif ptype:
        add("conf.nro.pool", WARN,
            "pool eduroam-th เป็นชนิด %s ซึ่งไม่ใช่ keyed-balance" % ptype)
    else:
        add("conf.nro.pool", FAIL, "ไม่พบชนิดของ pool eduroam-th")

    if site and "Load-Balance-Key" in no_comment(site):
        add("conf.nro.balance_key", PASS,
            "ตั้ง Load-Balance-Key ในส่วน pre-proxy แล้ว")
    elif ptype == "keyed-balance":
        add("conf.nro.balance_key", FAIL,
            "pool เป็น keyed-balance แต่ไม่ได้ตั้ง Load-Balance-Key",
            "ถ้าไม่มีค่านี้ keyed-balance จะทำงานเหมือน load-balance\n"
            "แล้ว EAP จะล้มเหลวแบบสุ่ม")
    else:
        add("conf.nro.balance_key", SKIP, "pool ไม่ใช่ keyed-balance")


def check_nro_secret(cd, info):
    secs = []
    for fname in ("proxy-eduroam.conf", "clients-eduroam.conf"):
        text = read(os.path.join(cd, fname))
        if text is None:
            continue
        body = no_comment(text)
        for block in re.finditer(r"(?:home_server|client)\s+eduroam-th-[12]\s*\{(.*?)\n\}",
                                 body, re.S):
            v = value_of(block.group(1), "secret")
            if v:
                secs.append(v)
    if not secs:
        add("conf.secret.nro", SKIP, "ไม่พบ secret ของ NRO ในคอนฟิก")
        return
    info["nro.secret.fingerprint"] = fingerprint(secs[0])
    info["nro.secret.length"] = str(len(secs[0]))
    if "XXXXXXXXXXXXXXXX" in secs:
        add("conf.secret.nro", FAIL,
            "secret ของ NRO ยังเป็นค่าตัวอย่าง XXXXXXXXXXXXXXXX")
    elif len(set(secs)) != 1:
        add("conf.secret.nro", FAIL,
            "secret ของ NRO ไม่ตรงกันทั้ง %d จุด" % len(secs),
            "nro1 และ nro2 ต้องใช้ค่าเดียวกัน และ proxy-eduroam.conf\n"
            "ต้องตรงกับ clients-eduroam.conf")
    elif len(secs) < 4:
        add("conf.secret.nro", WARN,
            "พบ secret ของ NRO เพียง %d จุด ซึ่งควรมี 4 จุด" % len(secs))
    elif len(secs[0]) < 12:
        add("conf.secret.nro", WARN,
            "secret ของ NRO ยาว %d ตัวอักษร ซึ่งสั้นเกินไป" % len(secs[0]))
    else:
        add("conf.secret.nro", PASS,
            "secret ของ NRO ตรงกันทั้ง 4 จุด ลายนิ้วมือ %s"
            % info["nro.secret.fingerprint"])


def check_family(cd, info):
    site = read(os.path.join(cd, "sites-available", "eduroam"))
    proxy = read(os.path.join(cd, "proxy-eduroam.conf"))
    if site is None or proxy is None:
        add("conf.family", SKIP, "ไม่พบไฟล์ที่ต้องใช้ตรวจตระกูลที่อยู่")
        return
    sbody = no_comment(site)
    v4 = "ipv4addr" in sbody
    v6 = "ipv6addr" in sbody
    if v4 and v6:
        add("conf.family", WARN,
            "บล็อก listen เปิดทั้ง IPv4 และ IPv6",
            "ถ้าอยู่ในบล็อก listen เดียวกัน freeradius จะใช้เพียงค่าแรก\n"
            "และเงียบ ๆ ไม่ฟังอีกตระกูลหนึ่ง ตรวจว่าแยกเป็นสองบล็อกแล้วจริง")
        fam = "ทั้งสองตระกูล"
    elif v6:
        fam = "ipv6"
    elif v4:
        fam = "ipv4"
    else:
        add("conf.family", FAIL, "ไม่พบที่อยู่ที่จะให้ฟังในบล็อก listen")
        return
    info["site.address_family"] = fam

    pbody = no_comment(proxy)
    nro_v4 = NRO1_IP in pbody
    nro_v6 = "2001:3c8:e100:1024::6" in pbody
    if fam == "ipv4" and nro_v4 and not nro_v6:
        add("conf.family", PASS, "ใช้ IPv4 สอดคล้องกันทั้ง listen และ NRO")
    elif fam == "ipv6" and nro_v6 and not nro_v4:
        add("conf.family", PASS, "ใช้ IPv6 สอดคล้องกันทั้ง listen และ NRO")
    elif fam == "ทั้งสองตระกูล":
        pass
    else:
        add("conf.family", FAIL,
            "ตระกูลที่อยู่ไม่สอดคล้องกัน listen ใช้ %s แต่ NRO ตั้งเป็น %s"
            % (fam, "IPv4" if nro_v4 else "IPv6"),
            "คำขอจะออกไปไม่ถึง NRO หรือ NRO จะตอบกลับมาไม่ถึงเครื่องนี้")


# ------------------------------------------------------------------ cert

def check_certs(cd, info):
    certs = os.path.join(cd, "certs")
    server = os.path.join(certs, "server.pem")
    ca = os.path.join(certs, "ca.pem")
    if not os.path.exists(server):
        add("cert.present", FAIL,
            "ไม่พบ certs/server.pem จึงยังยืนยันตัวตนด้วย EAP ไม่ได้",
            "สร้างตามคู่มือในไดเร็กทอรี่ certs")
        return
    add("cert.present", PASS, "พบ certs/server.pem")

    # วันหมดอายุ
    rc, out = run(["openssl", "x509", "-in", server, "-noout",
                   "-enddate", "-subject", "-issuer"])
    if rc != 0:
        add("cert.expiry", WARN, "อ่านใบรับรองไม่ได้", out.strip()[:300])
    else:
        m = re.search(r"notAfter=(.+)", out)
        subj = re.search(r"subject=(.+)", out)
        issuer = re.search(r"issuer=(.+)", out)
        if subj:
            info["cert.subject"] = subj.group(1).strip()
        if issuer:
            info["cert.issuer"] = issuer.group(1).strip()
        if m:
            info["cert.notafter"] = m.group(1).strip()
            rc2, out2 = run(["openssl", "x509", "-in", server, "-noout",
                             "-checkend", "0"])
            if rc2 != 0:
                add("cert.expiry", FAIL,
                    "ใบรับรองหมดอายุแล้ว (%s)" % m.group(1).strip(),
                    "ผู้ใช้ทั้ง realm จะเชื่อมต่อไม่ได้")
            else:
                rc3, _ = run(["openssl", "x509", "-in", server, "-noout",
                              "-checkend", str(60 * 86400)])
                if rc3 != 0:
                    add("cert.expiry", WARN,
                        "ใบรับรองจะหมดอายุภายใน 60 วัน (%s)" % m.group(1).strip())
                else:
                    add("cert.expiry", PASS,
                        "ใบรับรองยังไม่หมดอายุ (ถึง %s)" % m.group(1).strip())

    # ผู้ออกใบรับรองตรงกับ ca.pem
    if os.path.exists(ca):
        rc, out = run(["openssl", "verify", "-CAfile", ca, server])
        if rc == 0:
            add("cert.chain", PASS, "ใบรับรองเซิร์ฟเวอร์ออกโดย ca.pem")
        else:
            add("cert.chain", FAIL,
                "ใบรับรองเซิร์ฟเวอร์ไม่ได้ออกโดย ca.pem ที่ตั้งไว้",
                out.strip()[:300] +
                "\nอุปกรณ์ผู้ใช้ที่ติดตั้ง CA นี้ไว้จะไม่ยอมรับเซิร์ฟเวอร์")
    else:
        add("cert.chain", WARN, "ไม่พบ certs/ca.pem")

    # รหัสผ่านกุญแจตรงกับกุญแจจริง
    eap = read(os.path.join(cd, "mods-available", "eap-eduroam"))
    pw = value_of(eap, "private_key_password") if eap else None
    if not pw:
        add("cert.key.password", SKIP,
            "ไม่พบ private_key_password ใน mods-available/eap-eduroam")
    elif pw.startswith("CHANGE-ME"):
        add("cert.key.password", FAIL,
            "private_key_password ยังเป็นค่าตัวอย่าง")
    else:
        env = dict(os.environ)
        env["EDUROAM_KEYPW"] = pw
        rc, out = run(["openssl", "pkey", "-in", server,
                       "-passin", "env:EDUROAM_KEYPW", "-noout"], env=env)
        info["cert.key.password.fingerprint"] = fingerprint(pw)
        if rc == 0:
            add("cert.key.password", PASS,
                "รหัสผ่านกุญแจใน eap-eduroam ถอดกุญแจใน server.pem ได้")
        else:
            add("cert.key.password", FAIL,
                "รหัสผ่านกุญแจใน eap-eduroam ถอดกุญแจใน server.pem ไม่ได้",
                "ค่าใน mods-available/eap-eduroam ต้องตรงกับ output_password\n"
                "ที่ใช้ตอนสร้างใบรับรองใน certs/server.cnf\n"
                "อาการที่ผู้ใช้เห็นคือเชื่อมต่อไม่ได้ทั้ง realm")


# ------------------------------------------------------------------- sec

def check_security(cd, info):
    # ผู้ใช้ทดสอบในไฟล์ users
    auth = os.path.join(cd, "mods-config", "files-eduroam", "authorize")
    text = read(auth)
    if text is None:
        add("sec.testuser.removed", SKIP, "ไม่พบไฟล์ users ของโมดูล files")
    else:
        users = [(n, l) for n, l in active_lines(text)
                 if re.search(r"(Cleartext-Password|NT-Password|Password)\s*:?=", l)]
        if users:
            add("sec.testuser.removed", FAIL,
                "ยังมีผู้ใช้ในไฟล์ users จำนวน %d รายการ" % len(users),
                "\n".join("  บรรทัดที่ %d  %s" % (n, l.split()[0]) for n, l in users)
                + "\n  ไฟล์นี้มีไว้ทดสอบ ต้องลบออกก่อนเปิดใช้งานจริง")
        else:
            add("sec.testuser.removed", PASS, "ไม่มีผู้ใช้ทดสอบค้างในไฟล์ users")

    # client localhost ที่ใช้ secret ตัวอย่าง
    found_weak = []
    for fname in ("clients.conf", "clients-eduroam.conf", "clients-local.conf"):
        text = read(os.path.join(cd, fname))
        if text is None:
            continue
        body = no_comment(text)
        for block in re.finditer(r"client\s+(\S+)\s*\{(.*?)\n\}", body, re.S):
            name, inner = block.group(1), block.group(2)
            sec = value_of(inner, "secret")
            if sec in ("testing123", "CHANGE-ME", "XXXXXXXXXXXXXXXX"):
                found_weak.append("%s ในไฟล์ %s" % (name, fname))
    if found_weak:
        add("sec.localhost.disabled", FAIL,
            "ยังมี client ที่ใช้ secret ตัวอย่าง %d รายการ" % len(found_weak),
            "\n".join("  - " + f for f in found_weak)
            + "\n  ใครที่ส่งคำขอมาจากที่อยู่นั้นได้ จะยิงทดสอบระบบได้ทันที")
    else:
        add("sec.localhost.disabled", PASS,
            "ไม่มี client ที่ใช้ secret ตัวอย่างค้างอยู่")

    # สิทธิ์ของกุญแจส่วนตัว
    server = os.path.join(cd, "certs", "server.pem")
    if os.path.exists(server):
        st = os.stat(server)
        mode = st.st_mode & 0o777
        info["cert.key.mode"] = oct(mode)
        if mode & 0o004:
            add("sec.key.permissions", FAIL,
                "certs/server.pem อ่านได้จากทุกผู้ใช้ (%s)" % oct(mode),
                "ไฟล์นี้มีกุญแจส่วนลับของเซิร์ฟเวอร์ ให้รัน bash fix-permissions.sh")
        elif mode & 0o070 and mode & 0o007 == 0:
            add("sec.key.permissions", PASS,
                "สิทธิ์ของ certs/server.pem เหมาะสม (%s)" % oct(mode))
        else:
            add("sec.key.permissions", WARN,
                "สิทธิ์ของ certs/server.pem คือ %s ตรวจทานอีกครั้ง" % oct(mode))

    # สิทธิ์ของ site.conf
    sc = os.path.join(cd, "site.conf")
    if os.path.exists(sc):
        mode = os.stat(sc).st_mode & 0o777
        if mode & 0o077:
            add("sec.siteconf.permissions", FAIL,
                "site.conf มีความลับแต่สิทธิ์เป็น %s" % oct(mode),
                "ให้รัน chmod 600 site.conf")
        else:
            add("sec.siteconf.permissions", PASS, "สิทธิ์ของ site.conf เหมาะสม")
    else:
        add("sec.siteconf.permissions", SKIP, "ไม่พบ site.conf")


# ------------------------------------------------------------------- nro

def check_nro_reachable(cd, local_secret, do_network):
    if not do_network:
        add("nro.reachable.nro1", SKIP,
            "ไม่ได้ตรวจเครือข่าย ใช้ --network เพื่อตรวจการติดต่อ NRO")
        add("nro.reachable.nro2", SKIP, "ไม่ได้ตรวจเครือข่าย")
        return
    if not shutil.which("radclient"):
        add("nro.reachable.nro1", SKIP, "ไม่พบคำสั่ง radclient")
        add("nro.reachable.nro2", SKIP, "ไม่พบคำสั่ง radclient")
        return

    proxy = read(os.path.join(cd, "proxy-eduroam.conf"))
    secret = None
    if proxy:
        body = no_comment(proxy)
        m = re.search(r"home_server\s+eduroam-th-1\s*\{(.*?)\n\}", body, re.S)
        if m:
            secret = value_of(m.group(1), "secret")
    if not secret or secret == "XXXXXXXXXXXXXXXX":
        add("nro.reachable.nro1", SKIP, "ยังไม่มี secret ของ NRO จึงทดสอบไม่ได้")
        add("nro.reachable.nro2", SKIP, "ยังไม่มี secret ของ NRO")
        return

    for cid, ip, name in (("nro.reachable.nro1", NRO1_IP, "nro1"),
                          ("nro.reachable.nro2", NRO2_IP, "nro2")):
        rc, out = run(["radclient", "-t", "4", "-r", "1",
                       "%s:1812" % ip, "status", secret],
                      stdin_data="Message-Authenticator = 0x00\n", timeout=30)
        if "Received Access-Accept" in out or "Received Status" in out or rc == 0:
            add(cid, PASS, "%s ตอบ Status-Server" % name)
        elif cid.endswith("nro2") and NRO2_IN_GRACE:
            add(cid, WARN,
                "%s ยังไม่ตอบ ซึ่งเป็นเรื่องปกติก่อนวัน cut-off" % name,
                "nro2 เพิ่งถูกเพิ่มเข้าระบบ จะเริ่มให้บริการเมื่อ cut-off เสร็จ\n"
                "ระหว่างนี้ยังไม่ต้องดำเนินการอะไร")
        else:
            add(cid, FAIL,
                "%s ไม่ตอบ Status-Server" % name,
                "ตรวจกฎไฟร์วอลล์ขาออก UDP/1812 และ secret ที่ตั้งไว้")


# ------------------------------------------------------------------- idp

def check_eap(cd, user, password, local_secret):
    tool = os.path.join(cd, "tool", "rad_eap_test")
    have_tool = os.path.exists(tool)
    have_eapol = shutil.which("eapol_test")
    if not user:
        for cid, meth in (("idp.eap.peap", "PEAP"), ("idp.eap.ttls", "TTLS")):
            add(cid, SKIP,
                "ไม่ได้ระบุบัญชีทดสอบ ใช้ --user u@realm เพื่อทดสอบ %s" % meth)
        return
    if not (have_tool or have_eapol):
        for cid in ("idp.eap.peap", "idp.eap.ttls"):
            add(cid, SKIP, "ไม่พบ tool/rad_eap_test และไม่พบ eapol_test")
        return
    if not password:
        for cid in ("idp.eap.peap", "idp.eap.ttls"):
            add(cid, SKIP, "ไม่ได้ระบุรหัสผ่านของบัญชีทดสอบ")
        return

    realm = user.split("@", 1)[1] if "@" in user else ""
    anon = "anonymous@" + realm if realm else user
    for cid, eap, meth in (("idp.eap.peap", "PEAP", "PEAP-MSCHAPv2"),
                           ("idp.eap.ttls", "TTLS", "TTLS-MSCHAPv2")):
        cmd = [tool if have_tool else "eapol_test"]
        if have_tool:
            cmd += ["-H", "127.0.0.1", "-P", "1812", "-S", local_secret,
                    "-u", user, "-A", anon, "-p", password,
                    "-m", "IEEE8021X", "-s", "eduroam", "-e", eap,
                    "-2", "MSCHAPV2"]
        else:
            add(cid, SKIP, "มีเพียง eapol_test ซึ่งต้องเขียนไฟล์คอนฟิกก่อน "
                           "ให้ใช้ tool/rad_eap_test ตามคู่มือ")
            continue
        rc, out = run(cmd, timeout=40)
        if "SUCCESS" in out.upper() or rc == 0:
            add(cid, PASS, "ยืนยันตัวตนด้วย %s สำเร็จ" % meth)
        else:
            tail = [l for l in out.split("\n") if l.strip()][-4:]
            add(cid, FAIL, "ยืนยันตัวตนด้วย %s ไม่สำเร็จ" % meth,
                "\n".join(tail))


# ---------------------------------------------------------------- รายงาน

def build_report(info, mode):
    counts = {PASS: 0, FAIL: 0, WARN: 0, SKIP: 0}
    for r in results:
        counts[r["status"]] += 1

    lines = []
    lines.append("รายงานผลการตรวจระบบ eduroam Identity Provider")
    lines.append("=" * 60)
    lines.append("realm            %s" % info.get("site.realm", "ไม่ทราบ"))
    lines.append("วันที่ตรวจ        %s" % time.strftime("%Y-%m-%d %H:%M:%S %z"))
    lines.append("ชุดคอนฟิกรุ่น     %s" % info.get("template.version", "ไม่ทราบ"))
    lines.append("freeradius       %s" % info.get("freeradius.version", "ไม่ทราบ"))
    lines.append("ตระกูลที่อยู่      %s" % info.get("site.address_family", "ไม่ทราบ"))
    lines.append("โหมด             %s" % mode)
    lines.append("")
    lines.append("สรุป   ผ่าน %d   ไม่ผ่าน %d   ข้อสังเกต %d   ข้ามไป %d"
                 % (counts[PASS], counts[FAIL], counts[WARN], counts[SKIP]))

    for status in (FAIL, WARN, PASS, SKIP):
        group = [r for r in results if r["status"] == status]
        if not group:
            continue
        lines.append("")
        lines.append("-" * 60)
        lines.append(LABEL[status])
        lines.append("-" * 60)
        for r in group:
            lines.append("  %-26s %s" % (r["id"], r["msg"]))
            if r["detail"] and status in (FAIL, WARN):
                for d in r["detail"].split("\n"):
                    lines.append("      %s" % d)

    lines.append("")
    lines.append("-" * 60)
    lines.append("ส่วนสำหรับส่งต่อผู้ดูแล -- ข้อมูลที่เครื่องอ่านได้")
    lines.append("ไม่มีค่าความลับในส่วนนี้ ความลับแสดงเป็นลายนิ้วมือสั้นเท่านั้น")
    lines.append("-" * 60)
    lines.append("report.version=1")
    lines.append("report.generated=%s" % time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    lines.append("report.mode=%s" % ("network" if "เครือข่าย" in mode else "local"))
    for k in sorted(info):
        lines.append("%s=%s" % (k, info[k]))
    for r in results:
        lines.append("check.%s=%s" % (r["id"], r["status"]))
    lines.append("summary.pass=%d" % counts[PASS])
    lines.append("summary.fail=%d" % counts[FAIL])
    lines.append("summary.warn=%d" % counts[WARN])
    lines.append("summary.skip=%d" % counts[SKIP])
    return "\n".join(lines) + "\n", counts


def main():
    args = sys.argv[1:]

    def opt(name, default=None):
        if name in args:
            i = args.index(name)
            if i + 1 < len(args):
                return args[i + 1]
        return default

    cd = opt("--confdir", "/etc/freeradius/3.0")
    do_network = "--network" in args
    user = opt("--user")
    local_secret = opt("--local-secret", "testing123")
    report_path = opt("--report")

    if not os.path.isdir(cd):
        print("ไม่พบไดเร็กทอรี่คอนฟิก %s" % cd)
        sys.exit(2)

    password = os.environ.get("EDUROAM_TEST_PASSWORD")
    if user and not password and sys.stdin.isatty():
        password = getpass.getpass("รหัสผ่านของ %s: " % user)

    site = {}
    sc = read(os.path.join(cd, "site.conf"))
    if sc:
        for line in sc.split("\n"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                site[k.strip()] = v.strip().strip('"').strip("'")

    info = {}
    check_template(cd, info)
    check_syntax(cd, info)
    realm = detect_realm(cd, site)
    check_realm_consistency(cd, realm, info)
    check_operator_name(cd, realm)
    check_nro_pool(cd)
    check_nro_secret(cd, info)
    check_family(cd, info)
    check_certs(cd, info)
    check_security(cd, info)
    check_nro_reachable(cd, local_secret, do_network)
    check_eap(cd, user, password, local_secret)

    mode = "ตรวจเครือข่ายด้วย" if do_network else "ตรวจเฉพาะในเครื่อง"
    text, counts = build_report(info, mode)
    print(text)

    if not report_path:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        rname = "eduroam-check-%s-%s.txt" % (
            (info.get("site.realm") or "unknown").replace(".", "-"), stamp)
        report_path = os.path.join("/root", rname)
    try:
        with open(report_path, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(report_path, 0o600)
        print("บันทึกรายงานไว้ที่ %s" % report_path)
        print("ส่งไฟล์นี้ให้ผู้ดูแลได้ทันทีเมื่อต้องขอความช่วยเหลือ")
    except OSError as exc:
        print("เขียนไฟล์รายงานไม่ได้: %s" % exc)

    sys.exit(1 if counts[FAIL] else 0)


if __name__ == "__main__":
    main()
