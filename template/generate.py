#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate.py -- สร้างคอนฟิกของ freeradius สำหรับ eduroam จากไฟล์ site.conf

หลักการ
    ค่าของสถาบันอยู่ที่ site.conf ไฟล์เดียว
    สคริปต์นี้กระจายค่าไปทุกจุดที่ต้องใช้ ซึ่งมีหลายไฟล์และบางค่าซ้ำกันหลายที่

    **สคริปต์นี้สร้างไฟล์จากต้นฉบับทุกครั้ง ไม่แก้ไฟล์ที่ใช้งานซ้อนของเดิม**
    จึงรันซ้ำได้ ให้ผลเหมือนเดิม และเมื่อเปลี่ยนค่าใน site.conf แล้วรันใหม่
    ค่าใหม่จะมีผลครบทุกจุด

    ต้นฉบับคือไฟล์ที่ลงท้าย -main หรือ -sub และไฟล์ในไดเร็กทอรี่ template-pristine
    **ห้ามแก้ต้นฉบับ** การอัปเกรด template รุ่นถัดไปจะทับต้นฉบับ แต่ไม่ทับ site.conf

เหตุที่ต้องมีสคริปต์นี้
    realm ของสถาบันต้องกรอกตรงกัน 5 จุดในไฟล์คอนฟิก และอีก 6 ช่องในไฟล์ใบรับรอง
    โดยสองจุดเป็น regex ที่ต้องใส่ \\ หน้าจุดทุกตัว และอีกจุดหนึ่งคือ Operator-Name
    ที่ต้องเป็นเลข 1 ตามด้วย realm การกรอกมือจึงพลาดได้ง่ายและพลาดแบบไม่มีใครเห็น
    เพราะคอนฟิกยังผ่าน freeradius -XC ได้ทั้งที่ค่าไม่ตรงกัน

วิธีใช้
    cp site.conf.example site.conf
    chmod 600 site.conf
    nano site.conf
    python3 generate.py
    bash fix-permissions.sh
    freeradius -XC

ตัวเลือก
    --dry-run   แสดงว่าจะเขียนไฟล์ใดบ้างโดยไม่เขียนจริง
    --force     เขียนทับไฟล์ที่ตรวจพบว่าถูกแก้ด้วยมือ
    --confdir   ระบุไดเร็กทอรี่คอนฟิก (ปริยาย /etc/freeradius/3.0)
"""

import hashlib
import os
import re
import shutil
import secrets
import sys
import time

PLACEHOLDER_SECRET = "XXXXXXXXXXXXXXXX"
PLACEHOLDER_STATUS = "CHANGE-ME-STATUS-SECRET"
PLACEHOLDER_KEYPW = "CHANGE-ME-KEY-PASSWORD"
PLACEHOLDER_LDAPPW = "CHANGE-ME-LDAP-PASSWORD"

MARKER = "#@generated-by"
HEADER_LINES = 3

errors = []
warnings = []
notes = []


def body_hash(body):
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]


def add_header(body, src):
    """ใส่หัวไฟล์สามบรรทัดที่บอกว่าไฟล์นี้ถูกสร้างขึ้น พร้อมลายนิ้วมือของเนื้อไฟล์

    ลายนิ้วมือทำให้ตัวสร้างแยกได้ว่าไฟล์ที่เจอเป็นผลงานของตัวเองที่ยังไม่ถูกแตะ
    หรือถูกแก้ด้วยมือหลังจากสร้าง ซึ่งต่างกันที่การปฏิบัติ
    ถ้าไม่มีลายนิ้วมือ การเปลี่ยนค่าใน site.conf แล้วรันซ้ำ
    จะถูกเข้าใจผิดว่าเป็นการแก้ด้วยมือ
    """
    return ("%s generate.py src=%s sha=%s\n"
            "# ไฟล์นี้ถูกสร้างขึ้นจากต้นฉบับ ห้ามแก้ไฟล์นี้ด้วยมือ\n"
            "# ให้แก้ค่าใน site.conf แล้วรัน  python3 generate.py  ใหม่\n"
            % (MARKER, src, body_hash(body))) + body


def split_generated(text):
    """คืน (sha, body) ถ้าเป็นไฟล์ที่ตัวสร้างเขียนไว้ มิฉะนั้นคืน None"""
    lines = text.split("\n")
    if not lines or not lines[0].startswith(MARKER):
        return None
    m = re.search(r"sha=([0-9a-f]+)", lines[0])
    if not m:
        return None
    return m.group(1), "\n".join(lines[HEADER_LINES:])


def fail(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


# ---------------------------------------------------------------- site.conf

def read_site_conf(path):
    """อ่าน site.conf รูปแบบ KEY=value ตัดคอมเมนต์และเครื่องหมายคำพูดออก"""
    values = {}
    if not os.path.exists(path):
        print("ไม่พบไฟล์ %s" % path)
        print("ให้คัดลอกจากตัวอย่างก่อน: cp site.conf.example site.conf")
        sys.exit(1)
    mode = os.stat(path).st_mode & 0o077
    if mode:
        warn("site.conf มีความลับอยู่ข้างใน แต่สิทธิ์ยังกว้างเกินไป "
             "ให้ตั้งเป็น chmod 600 site.conf")
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                warn("site.conf บรรทัดที่ %d ไม่ใช่รูปแบบ KEY=value จึงข้ามไป" % n)
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            values[key] = val
    return values


def esc_dots(realm):
    """แปลง realm เป็นรูปที่ใช้ใน regex โดยใส่ \\ หน้าจุดทุกตัว"""
    return realm.replace(".", "\\.")


def dash(realm):
    """แปลง realm เป็นรูปที่ใช้เป็นชื่อย่อ โดยเปลี่ยนจุดเป็นขีด"""
    return realm.replace(".", "-")


def validate(v):
    role = v.get("ROLE", "main")
    if role not in ("main", "sub"):
        fail("ROLE ต้องเป็น main หรือ sub")

    realm = v.get("REALM", "")
    if not realm or realm == "uxx.ac.th":
        fail("ยังไม่ได้กรอก REALM")
    elif realm != realm.lower():
        fail("REALM ต้องเป็นตัวพิมพ์เล็กทั้งหมด")
    elif not re.match(r"^[a-z0-9][a-z0-9.-]*\.[a-z]{2,}$", realm):
        fail("REALM ไม่ใช่ชื่อโดเมนที่ถูกต้อง: %s" % realm)

    fam = v.get("ADDRESS_FAMILY", "")
    if fam not in ("ipv4", "ipv6"):
        fail("ADDRESS_FAMILY ต้องเป็น ipv4 หรือ ipv6")

    for key, label in (("CA_KEY_PASSWORD", "รหัสผ่านกุญแจของ CA"),
                       ("SERVER_KEY_PASSWORD", "รหัสผ่านกุญแจของเซิร์ฟเวอร์")):
        val = v.get(key, "")
        if not val or val.startswith("CHANGE-ME"):
            fail("ยังไม่ได้กรอก %s (%s) สุ่มได้ด้วย openssl rand -hex 12" % (key, label))
        elif len(val) < 8:
            warn("%s สั้นกว่า 8 ตัวอักษร ควรสุ่มให้ยาวกว่านี้" % key)

    if role == "main":
        sec = v.get("NRO_SECRET", "")
        if not sec or sec == PLACEHOLDER_SECRET:
            fail("ยังไม่ได้กรอก NRO_SECRET ซึ่งต้องขอจากผู้ดูแล eduroam-TH")
        elif len(sec) < 12:
            warn("NRO_SECRET สั้นกว่า 12 ตัวอักษร")
    else:
        for key in ("PARENT_REALM", "PARENT_IP", "PARENT_SECRET"):
            if not v.get(key):
                fail("ROLE=sub ต้องกรอก %s" % key)

    backend = v.get("BACKEND", "")
    if backend not in ("files", "ldap", "sql", "nps"):
        fail("BACKEND ต้องเป็น files, ldap, sql หรือ nps")
    if backend == "files":
        warn("BACKEND=files ใช้ไฟล์ users ซึ่งมีไว้ทดสอบเท่านั้น "
             "ต้องเปลี่ยนเป็น ldap, sql หรือ nps ก่อนเปิดใช้งานจริง")
    if backend == "ldap":
        for key in ("LDAP_SERVER", "LDAP_IDENTITY", "LDAP_PASSWORD", "LDAP_BASEDN"):
            if not v.get(key):
                fail("BACKEND=ldap ต้องกรอก %s" % key)
    if backend == "sql":
        for key in ("SQL_SERVER", "SQL_LOGIN", "SQL_PASSWORD", "SQL_DB"):
            if not v.get(key):
                fail("BACKEND=sql ต้องกรอก %s" % key)
    if backend == "nps":
        for key in ("NPS_IP", "NPS_SECRET"):
            if not v.get(key):
                fail("BACKEND=nps ต้องกรอก %s" % key)

    # ค่าตัวอย่างที่ลืมแก้ จะทำให้ใบรับรองขึ้นชื่อสถาบันอื่น
    for key, sample in (("ORG_NAME", "XX University"),
                        ("CA_CN", "UXX"),
                        ("SERVER_CN", "UXX"),
                        ("ORG_EMAIL", "uxx.ac.th")):
        val = v.get(key, "")
        if val and sample in val:
            warn("%s ยังเป็นค่าตัวอย่าง (%s) ซึ่งจะไปปรากฏในใบรับรองที่ผู้ใช้เห็น"
                 % (key, val))

    email = v.get("ORG_EMAIL", "")
    if email and realm and not email.endswith("@" + realm):
        warn("ORG_EMAIL (%s) ไม่ได้ลงท้ายด้วย @%s ตรวจดูว่าถูกต้องหรือไม่"
             % (email, realm))


# ------------------------------------------------------- การเลือกตระกูลที่อยู่

def select_family(text, family):
    """เปิดบล็อกของตระกูลที่เลือก และปิดบล็อกของอีกตระกูล

    บล็อกถูกคั่นด้วย #--BEGIN IPV4-- / #--END IPV4-- และคู่ของ IPV6
    ในต้นฉบับ บล็อก IPv4 เปิดอยู่ ส่วนบล็อก IPv6 คอมเมนต์ไว้ทุกบรรทัด
    """
    out = []
    region = None
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped == "#--BEGIN IPV4--":
            region = "ipv4"
            out.append(line)
            continue
        if stripped == "#--BEGIN IPV6--":
            region = "ipv6"
            out.append(line)
            continue
        if stripped in ("#--END IPV4--", "#--END IPV6--"):
            region = None
            out.append(line)
            continue

        if region is None or region == family:
            # บล็อกของตระกูลที่เลือก ต้องเปิดใช้งาน
            if region == "ipv6" and line.startswith("#"):
                out.append(line[1:])
            else:
                out.append(line)
        else:
            # บล็อกของอีกตระกูล ต้องปิด
            if line and not line.lstrip().startswith("#"):
                out.append("#" + line)
            else:
                out.append(line)
    return "\n".join(out)


# --------------------------------------------------------------- การแทนค่า

def replace_outside_comments(text, old, new):
    """แทนค่าเฉพาะบรรทัดที่ไม่ใช่คอมเมนต์

    ใช้กับความลับ เพื่อไม่ให้ค่าจริงไปโผล่ในบรรทัดตัวอย่างที่คอมเมนต์ไว้
    """
    out = []
    for line in text.split("\n"):
        if line.lstrip().startswith("#"):
            out.append(line)
        else:
            out.append(line.replace(old, new))
    return "\n".join(out)


def set_key(text, key, value, quote=""):
    """ตั้งค่าของคอนฟิกตามชื่อคีย์ โดยคงคอมเมนต์ท้ายบรรทัดไว้

    ใช้กับไฟล์โมดูลที่ค่าอยู่ในรูป  key = value  ซึ่งอ้างด้วยชื่อคีย์
    แน่นอนกว่าการแทนค่าด้วยข้อความตัวอย่างเดิม
    """
    pattern = re.compile(
        r"^(?P<indent>[ \t]*)(?P<key>%s)(?P<sp>[ \t]*=[ \t]*)"
        r"(?P<val>\"[^\"]*\"|'[^']*'|\S*)(?P<tail>.*)$" % re.escape(key))
    out = []
    hit = 0
    for line in text.split("\n"):
        if line.lstrip().startswith("#"):
            out.append(line)
            continue
        m = pattern.match(line)
        if m:
            hit += 1
            out.append("%s%s%s%s%s%s%s" % (m.group("indent"), m.group("key"),
                                           m.group("sp"), quote, value, quote,
                                           m.group("tail")))
        else:
            out.append(line)
    if hit == 0:
        warn("ไม่พบคีย์ %s ในไฟล์ที่ควรมี จึงไม่ได้ตั้งค่า" % key)
    return "\n".join(out)


def apply_realm(text, v):
    role = v.get("ROLE", "main")
    realm = v["REALM"]
    if role == "sub":
        parent = v["PARENT_REALM"]
        # เรียงจากจำเพาะไปกว้าง และทำรูป regex ก่อนรูปธรรมดาเสมอ
        text = text.replace("abc\\.uxx\\.ac\\.th", esc_dots(realm))
        text = text.replace("uxx\\.ac\\.th", esc_dots(parent))
        text = text.replace("abc-uxx-ac-th", dash(realm))
        text = text.replace("uxx-ac-th", dash(parent))
        text = text.replace("abc.uxx.ac.th", realm)
        text = text.replace("uxx.ac.th", parent)
    else:
        text = text.replace("uxx\\.ac\\.th", esc_dots(realm))
        text = text.replace("uxx-ac-th", dash(realm))
        text = text.replace("uxx.ac.th", realm)
    return text


def apply_secrets(text, v, status_secret):
    role = v.get("ROLE", "main")
    peer = v["NRO_SECRET"] if role == "main" else v["PARENT_SECRET"]
    text = replace_outside_comments(text, PLACEHOLDER_SECRET, peer)
    if role == "sub" and v.get("PARENT_IP"):
        # ที่อยู่ของเซิร์ฟเวอร์ realm หลัก ใช้ทั้งใน home_server, client
        # และในด่านกันลูปของ sites-available/eduroam
        text = replace_outside_comments(text, "xxx.xxx.xxx.xxx", v["PARENT_IP"])
    text = replace_outside_comments(text, PLACEHOLDER_STATUS, status_secret)
    text = replace_outside_comments(text, PLACEHOLDER_KEYPW,
                                    v["SERVER_KEY_PASSWORD"])
    if v.get("LDAP_PASSWORD"):
        text = replace_outside_comments(text, PLACEHOLDER_LDAPPW,
                                        v["LDAP_PASSWORD"])
    return text


# ---------------------------------------------------------------- ไฟล์ใบรับรอง

CERT_DN_SECTIONS = ("[certificate_authority]", "[server]", "[client]")


def patch_cert_cnf(path, v, key_password, common_name, dry_run):
    """แก้ไฟล์ .cnf ของใบรับรอง เฉพาะส่วน DN และ [ req ] เท่านั้น

    **ห้ามแตะส่วน [ policy_match ] และ [ policy_anything ]** เพราะค่าในนั้น
    ต้องเป็นคำว่า match, supplied หรือ optional ถ้าเผลอเขียนชื่อองค์กรลงไป
    openssl จะหยุดด้วยข้อความ invalid type in 'policy' configuration
    ซึ่งเป็นความผิดพลาดที่เกิดง่ายมากเวลาใช้ sed แทนค่าทั้งไฟล์
    """
    if not os.path.exists(path):
        warn("ไม่พบ %s จึงไม่ได้ตั้งค่าใบรับรอง" % path)
        return None

    dn_values = {
        "countryName": v.get("COUNTRY", ""),
        "stateOrProvinceName": v.get("STATE", ""),
        "localityName": v.get("LOCALITY", ""),
        "organizationName": v.get("ORG_NAME", ""),
        "emailAddress": v.get("ORG_EMAIL", ""),
        "commonName": common_name,
    }

    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")

    section = None
    out = []
    for line in lines:
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            section = s
            out.append(line)
            continue

        changed = line
        if section in CERT_DN_SECTIONS:
            for key, val in dn_values.items():
                if val and re.match(r"^%s\s*=" % re.escape(key), s):
                    changed = "%s = %s" % (key, val)
                    break
        elif section == "[ req ]":
            for key in ("input_password", "output_password"):
                if re.match(r"^%s\s*=" % key, s):
                    changed = "%s = %s" % (key, key_password)
                    break
        elif section == "[ CA_default ]":
            if re.match(r"^default_days\s*=", s):
                changed = "default_days = 3650"
        out.append(changed)

    new = "\n".join(out)
    if not dry_run:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
    return new


# ------------------------------------------------------------------- หลัก

def main():
    args = sys.argv[1:]
    dry_run = "--dry-run" in args
    force = "--force" in args
    confdir = "/etc/freeradius/3.0"
    for i, a in enumerate(args):
        if a == "--confdir" and i + 1 < len(args):
            confdir = args[i + 1]

    if not os.path.isdir(confdir):
        print("ไม่พบไดเร็กทอรี่คอนฟิก %s" % confdir)
        print("ระบุด้วย --confdir /path/to/freeradius/3.0")
        sys.exit(1)

    os.chdir(confdir)
    v = read_site_conf("site.conf")
    validate(v)

    if errors:
        print("พบข้อผิดพลาดใน site.conf จึงยังไม่สร้างไฟล์ใด\n")
        for e in errors:
            print("  ไม่ผ่าน  %s" % e)
        for w in warnings:
            print("  ข้อสังเกต %s" % w)
        sys.exit(1)

    role = v.get("ROLE", "main")
    family = v["ADDRESS_FAMILY"]
    suffix = "main" if role == "main" else "sub"

    # secret ของ status server ให้คงค่าเดิมไว้เมื่อรันซ้ำ
    status_secret = v.get("STATUS_SECRET", "")
    if not status_secret:
        live = os.path.join("sites-available", "eduroam-status")
        found = ""
        if os.path.exists(live):
            with open(live, encoding="utf-8") as fh:
                m = re.search(r"^\s*secret\s*=\s*(\S+)", fh.read(), re.M)
                if m and m.group(1) != PLACEHOLDER_STATUS:
                    found = m.group(1)
        if found:
            status_secret = found
        else:
            status_secret = secrets.token_hex(16)
            notes.append("สุ่ม secret ของ status server ให้ใหม่ "
                         "ถ้าต้องการให้คงที่แม้อัปเกรด template ให้ใส่ค่านี้ "
                         "ลงใน site.conf ช่อง STATUS_SECRET")

    jobs = [
        ("proxy-eduroam-%s.conf" % suffix, "proxy-eduroam.conf"),
        ("clients-eduroam-%s.conf" % suffix, "clients-eduroam.conf"),
        (os.path.join("sites-available", "eduroam-%s" % suffix),
         os.path.join("sites-available", "eduroam")),
        (os.path.join("template-pristine", "eduroam-realm-checks.conf"),
         "eduroam-realm-checks.conf"),
        (os.path.join("template-pristine", "mods-available", "eap-eduroam"),
         os.path.join("mods-available", "eap-eduroam")),
        (os.path.join("template-pristine", "sites-available", "eduroam-status"),
         os.path.join("sites-available", "eduroam-status")),
        (os.path.join("template-pristine", "mods-available", "ldap-eduroam"),
         os.path.join("mods-available", "ldap-eduroam")),
        (os.path.join("template-pristine", "mods-available", "sql-eduroam"),
         os.path.join("mods-available", "sql-eduroam")),
    ]

    planned = []
    hand_edited = []

    for src, dst in jobs:
        if not os.path.exists(src):
            warn("ไม่พบต้นฉบับ %s จึงข้าม %s" % (src, dst))
            continue
        with open(src, encoding="utf-8") as fh:
            text = fh.read()

        text = select_family(text, family)
        text = apply_realm(text, v)
        text = apply_secrets(text, v, status_secret)

        base = os.path.basename(dst)
        if base == "eap-eduroam":
            text = set_key(text, "private_key_password",
                           v["SERVER_KEY_PASSWORD"])
        elif base == "ldap-eduroam":
            if v.get("LDAP_SERVER"):
                text = set_key(text, "server", v["LDAP_SERVER"], '"')
                text = set_key(text, "identity", v["LDAP_IDENTITY"], "'")
                text = set_key(text, "password", v["LDAP_PASSWORD"])
                text = set_key(text, "basedn", v["LDAP_BASEDN"], '"')
                attr = v.get("LDAP_USER_ATTR", "uid")
                text = text.replace("(uid=%{%{Stripped-User-Name}:-%{User-Name}})",
                                    "(%s=%%{%%{Stripped-User-Name}:-%%{User-Name}})"
                                    % attr)
        elif base == "sql-eduroam":
            if v.get("SQL_LOGIN"):
                text = set_key(text, "server", v["SQL_SERVER"], '"')
                text = set_key(text, "login", v["SQL_LOGIN"], '"')
                text = set_key(text, "password", v["SQL_PASSWORD"], '"')
                text = set_key(text, "radius_db", v["SQL_DB"], '"')

        with open(src, encoding="utf-8") as fh:
            pristine = fh.read()
        new_text = add_header(text, src)

        if os.path.exists(dst):
            with open(dst, encoding="utf-8") as fh:
                current = fh.read()
            parsed = split_generated(current)
            if parsed is None:
                # ไม่มีหัวไฟล์ ถ้าเท่ากับต้นฉบับที่แจกมา ถือว่ายังไม่มีใครแตะ
                if current != pristine and not force:
                    hand_edited.append(dst)
                    continue
            else:
                sha, old_body = parsed
                if sha != body_hash(old_body) and not force:
                    # มีหัวไฟล์ แต่เนื้อไม่ตรงลายนิ้วมือ แปลว่าถูกแก้หลังสร้าง
                    hand_edited.append(dst)
                    continue
                if old_body == text:
                    planned.append((dst, "ไม่เปลี่ยน"))
                    continue

        planned.append((dst, "เขียนใหม่"))
        if not dry_run:
            stamp = time.strftime("%Y%m%d-%H%M%S")
            if os.path.exists(dst):
                bdir = os.path.join("/root", "freeradius-template-backup", stamp)
                bpath = os.path.join(bdir, dst)
                os.makedirs(os.path.dirname(bpath), exist_ok=True)
                shutil.copy2(dst, bpath)
            os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
            with open(dst, "w", encoding="utf-8") as fh:
                fh.write(new_text)

    if hand_edited:
        print("ไฟล์ข้างล่างนี้ถูกแก้ด้วยมือ ไม่ตรงกับที่ตัวสร้างเขียนไว้")
        print("จึงไม่เขียนทับ เพื่อไม่ให้สิ่งที่แก้ไว้หายไป\n")
        for f in hand_edited:
            print("  %s" % f)
        print("\nถ้าต้องการให้เขียนทับ ให้ย้ายสิ่งที่แก้ไว้ไปอยู่ใน site.conf")
        print("หรือใน clients-local.conf แล้วรันซ้ำด้วย  python3 generate.py --force")
        sys.exit(1)

    # ไฟล์ใบรับรอง
    certs = os.path.join(confdir, "certs")
    if os.path.isdir(certs):
        patch_cert_cnf(os.path.join(certs, "ca.cnf"), v,
                       v["CA_KEY_PASSWORD"], v.get("CA_CN", ""), dry_run)
        patch_cert_cnf(os.path.join(certs, "server.cnf"), v,
                       v["SERVER_KEY_PASSWORD"], v.get("SERVER_CN", ""), dry_run)
        patch_cert_cnf(os.path.join(certs, "client.cnf"), v,
                       v["SERVER_KEY_PASSWORD"], v.get("ORG_EMAIL", ""), dry_run)
        if os.path.exists(os.path.join(certs, "server.pem")):
            notes.append("มีใบรับรองที่สร้างไว้แล้วในไดเร็กทอรี่ certs "
                         "การแก้ค่าใน site.conf ไม่เปลี่ยนใบที่สร้างแล้ว "
                         "ถ้าต้องการให้ใบรับรองตรงกับค่าใหม่ ต้องสร้างใหม่เอง")
    else:
        warn("ไม่พบไดเร็กทอรี่ certs จึงไม่ได้ตั้งค่าใบรับรอง")

    # รายงานผล
    print("ตัวสร้างคอนฟิก eduroam -- realm %s, บทบาท %s, ตระกูลที่อยู่ %s"
          % (v["REALM"], role, family))
    if dry_run:
        print("โหมด --dry-run ไม่ได้เขียนไฟล์จริง")
    print("")
    for dst, state in planned:
        print("  %-42s %s" % (dst, state))
    if os.path.isdir(certs):
        print("  %-42s %s" % ("certs/ca.cnf, server.cnf, client.cnf",
                              "ตั้งค่าแล้ว"))

    if warnings:
        print("\nข้อสังเกต")
        for w in warnings:
            print("  - %s" % w)
    if notes:
        print("\nหมายเหตุ")
        for n in notes:
            print("  - %s" % n)

    print("\nขั้นต่อไปที่ยังต้องทำเอง")
    print("  1. bash fix-permissions.sh")
    print("  2. freeradius -XC  ต้องได้ Configuration appears to be OK")
    backend = v.get("BACKEND")
    if backend == "ldap":
        print("  3. เปิดโมดูล  cd mods-enabled && ln -s ../mods-available/ldap-eduroam")
        print("     และวาง CA ของ LDAP ไว้ที่ certs/ldap-ca.pem")
        print("     และเรียก ldap-eduroam ใน sites-available/eduroam-inner-tunnel")
    elif backend == "sql":
        print("  3. เปิดโมดูล  cd mods-enabled && ln -s ../mods-available/sql-eduroam")
        print("     และเรียก sql-eduroam ใน sites-available/eduroam-inner-tunnel")
    elif backend == "nps":
        print("  3. เปิดบล็อก home_server, home_server_pool และ realm ของ nps")
        print("     ใน proxy-eduroam.conf แล้วสลับ Proxy-To-Realm")
        print("     ใน sites-available/eduroam ตามคู่มือ")
        print("     สองขั้นนี้เป็นการเปลี่ยนโครงสร้าง ตัวสร้างจึงไม่ทำให้")
    else:
        print("  3. ใส่ผู้ใช้ทดสอบใน mods-config/files-eduroam/authorize")
        print("     และ **ลบออกก่อนเปิดใช้งานจริง**")
    print("  4. สร้างใบรับรองในไดเร็กทอรี่ certs ตามคู่มือ")
    print("     ถ้า realm นี้มีเซิร์ฟเวอร์หลายเครื่อง ให้สร้างครั้งเดียวแล้วสำเนาไปเครื่องที่เหลือ")


if __name__ == "__main__":
    main()
