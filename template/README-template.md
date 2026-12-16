# ชุดคอนฟิกต้นแบบ freeradius 3 สำหรับ eduroam บน Debian

รุ่น `2026-12-16c` (ดูไฟล์ `VERSION`) · เป้าหมาย Debian 13 / freeradius 3.2

---

## 1. เครื่องหมายกำกับในไฟล์

ทุกไฟล์ในชุดนี้ใช้เครื่องหมายสองแบบเหมือนกันทั้งหมด

| เครื่องหมาย | ความหมาย |
|---|---|
| `# [SITE]` | ค่าที่สถาบันต้องกรอกหรือเลือก **ต้องแก้ทุกจุดที่มีเครื่องหมายนี้** |
| `# [KEEP]` | ส่วนที่ไม่ควรแก้ มีเหตุผลกำกับไว้ข้างบรรทัด ถ้าจำเป็นต้องแก้ ให้แจ้งผู้ดูแล eduroam-TH |

ค้นหาสิ่งที่ต้องกรอกทั้งหมดได้ด้วย

```
cd /etc/freeradius/3.0
grep -rn '\[SITE\]' . | less
```

ค่าที่ยังไม่ได้กรอกจะคงรูปเดิมไว้เป็น `xxx.xxx.xxx.xxx`, `XXXXXXXXXXXXXXXX`,
`uxx.ac.th` หรือ `CHANGE-ME-...` จึงค้นหาค่าที่ตกหล่นได้ด้วย

```
grep -rn 'xxx\.xxx\|XXXXXXXXXXXXXXXX\|uxx\.ac\.th\|CHANGE-ME' . | less
```

---

## 2. สองวิธีในการตั้งค่า

### วิธีที่ 1 -- ใช้ตัวสร้าง (แนะนำ)

กรอกค่าที่ `site.conf` ไฟล์เดียว แล้วให้ตัวสร้างกระจายค่าไปทุกจุด

```
cd /etc/freeradius/3.0
cp site.conf.example site.conf
chmod 600 site.conf
nano site.conf
./script-generate
./script-fix-permissions
freeradius -XC
```

ดูว่าจะเขียนไฟล์ใดบ้างก่อนเขียนจริงด้วย `./script-generate --dry-run`

ตัวสร้างทำสิ่งที่พลาดบ่อยให้เอง ได้แก่ ประกอบ `Operator-Name` เป็นเลข `1` ตามด้วย realm ·
ใส่ `\` หน้าจุดทุกตัวใน regex ของ sub-realm · กระจาย shared secret ไปครบทั้งสี่จุด ·
เปิดบล็อก `listen`, `home_server` และ `client` ของตระกูลที่อยู่ที่เลือกให้สอดคล้องกันทุกไฟล์ ·
และแก้ไฟล์ `certs/*.cnf` **เฉพาะส่วน DN** โดยไม่แตะส่วน `[ policy_match ]`
ซึ่งถ้าเผลอแก้จะทำให้ `openssl` หยุดด้วยข้อความ `invalid type in 'policy' configuration`

**ตัวสร้างสร้างไฟล์จากต้นฉบับใหม่ทุกครั้ง ไม่แก้ซ้อนของเดิม** จึงรันซ้ำได้ ให้ผลเหมือนเดิม
และเมื่อเปลี่ยนค่าใน `site.conf` แล้วรันใหม่ ค่าใหม่จะมีผลครบทุกจุด
ไฟล์ที่ตัวสร้างเขียนจะมีหัวสามบรรทัดขึ้นต้นด้วย `#@generated-by` พร้อมลายนิ้วมือของเนื้อไฟล์
ถ้ามีใครแก้ไฟล์เหล่านั้นด้วยมือ ตัวสร้างจะตรวจพบและ **หยุดโดยไม่เขียนทับ**
ให้ย้ายสิ่งที่แก้ไปอยู่ใน `site.conf` `clients-local.conf` หรือ `proxy-local.conf` แล้วรันใหม่
หรือถ้ายืนยันว่าทิ้งได้ ให้ใช้ `./script-generate --force`
ตัวสร้างแสดงบรรทัดที่ต่างจาก `site.conf` ให้ดูก่อนตัดสินใจ ความลับแสดงเป็น `<hidden>`

ไฟล์เดิมที่จะถูกเขียนทับจะถูกสำรองไว้ที่ `/root/freeradius-template-backup/<วันเวลา>/` ก่อนทุกครั้ง

ตัวสร้างแสดงสิ่งที่ทำทีละขั้น คำหน้าชื่อไฟล์มีความหมายดังนี้ `write` เขียนใหม่ · `same` ตรงอยู่แล้วจึงไม่แตะ ·
`keep` ของเดิมที่ตัวสร้างไม่ทับ เช่นไฟล์ของสถาบันและใบรับรอง · `skip` ไม่เกี่ยวกับค่าที่เลือก ·
`edit` ถูกแก้ด้วยมือจึงไม่ทับ · `link` เปิดใช้ไซต์หรือโมดูล · `unlink` ยกเลิกไซต์ของแพคเกจ · `cert` สร้างใบรับรอง

แต่ละขั้นจบด้วยสถานะ และแสดงรวมทุกขั้นอีกครั้งตอนท้าย `SUCCESS` สำเร็จ · `UNCHANGED` ไม่มีอะไรเปลี่ยน ·
`FAILED` ไม่สำเร็จและหยุดที่ขั้นนั้น · `NOT RUN` ยังไม่ได้ทำเพราะขั้นก่อนหน้าไม่สำเร็จ ·
`WOULD CHANGE` ใช้กับ `--dry-run` คือจะเปลี่ยนเมื่อรันจริง
และคำหน้าชื่อไฟล์จะเป็น `would write` `would link` `would unlink` `would create` เพราะยังไม่มีไฟล์ใดถูกแก้
ถ้าต้องการเฉพาะคำเตือนและข้อผิดพลาด ใช้ `--quiet` ซึ่งใช้ได้กับสคริปต์ทั้งสามตัว

ตัวสร้างต้องใช้ `python3` ซึ่งติดตั้งได้ด้วย `apt install python3 -y`

**ตัวสร้างเปิดใช้ไซต์และโมดูล และสร้างใบรับรองให้ด้วย** ยกเลิกลิงก์ `default` และ `inner-tunnel` ของแพคเกจ
ทำลิงก์ของ eduroam ตามค่าใน `site.conf` และสร้างใบรับรองเมื่อยังไม่มี **ใบรับรองที่มีอยู่แล้วจะไม่ถูกแตะ**
และจะไม่สร้างให้ถ้าชื่อในใบยังเป็นค่าตัวอย่าง · realm ที่มีหลายเครื่อง ให้ตั้ง `CREATE_CERTS=no` ตั้งแต่เครื่องที่สอง

**สิ่งที่ตัวสร้างไม่ทำให้** การติดตั้งแพคเกจ (`freeradius-ldap` หรือ `freeradius-mysql` ต้องติดตั้งก่อนเริ่มบริการ) ·
การวาง `certs/ldap-ca.pem` · การสำเนา `certs` ข้ามเครื่อง · การลงทะเบียนเครื่องนี้บน NPS

### วิธีที่ 2 -- กรอกด้วยมือตามคู่มือ

ยังทำได้เหมือนเดิมทุกขั้น โดยคัดลอกไฟล์ `-main` หรือ `-sub` เป็นไฟล์ใช้งาน
เพิ่มบรรทัด `$INCLUDE` ของ eduroam และตั้ง `suppress_secrets = yes` ใน `radiusd.conf` ทำลิงก์ของไซต์กับโมดูล
เพิ่มสามบรรทัดต่อไปนี้ท้ายไฟล์ `dictionary` เพื่อไม่ให้ `freeradius -X` แสดงรหัสผ่าน

```
ATTRIBUTE	NT-Password	1058	octets	secret
ATTRIBUTE	Cleartext-Password	1100	string	secret
ATTRIBUTE	Password-With-Header	1101	string	secret
```

แล้วแก้ทุกจุดที่กำกับ `[SITE]` ตามคู่มือ ตัวสร้างไม่ได้บังคับให้ใช้

**ติดตั้งครั้งแรกต้องคัดลอกไฟล์ของสถาบันสามไฟล์เองด้วย** (วิธีที่ 1 ตัวสร้างทำให้) ตัวเลือก `-n` กันไม่ให้ทับของเดิม

```
cp -n template-pristine/proxy-local.conf  .
cp -n template-pristine/clients-local.conf  .
cp -n template-pristine/mods-config/files-eduroam/authorize  mods-config/files-eduroam/
```

**ห้ามใช้สองวิธีสลับกันบนเครื่องเดียว** ถ้ากรอกด้วยมือไว้แล้วมารันตัวสร้างทีหลัง
ตัวสร้างจะหยุดและเตือน เพื่อไม่ให้งานที่กรอกไว้หาย

---

## 3. ตัวตรวจก่อนใช้งานจริง

```
./script-check                     ตรวจเฉพาะในเครื่อง ไม่แตะเครือข่าย
./script-check --network           ตรวจการติดต่อ nro1 และ nro2 ด้วย (ROLE=sub ตรวจเครื่องของ realm หลัก)
./script-check --user u@realm      ทดสอบยืนยันตัวตนจริงด้วย PEAP และ TTLS
```

รายการตรวจใช้รหัสคงที่ **ชุดคำศัพท์เดียวกับ IdP Probe ของ eduroam-mon**
เพื่อให้ผู้ดูแลอ่านผลจากในสถาบันและจากศูนย์กลางด้วยคำเดียวกัน

| กลุ่ม | ตรวจอะไร |
|---|---|
| `tmpl.*` | รุ่นของชุดคอนฟิก |
| `conf.*` | ไวยากรณ์ · บรรทัด `$INCLUDE` ใน `radiusd.conf` · realm ตรงกันครบ 5 จุด · `Operator-Name` · nro1 กับ nro2 ครบคู่ · ชนิด pool · `Load-Balance-Key` · secret ตรงกัน 4 จุด · ตระกูลที่อยู่สอดคล้อง · การเก็บบันทึกลงฐานข้อมูลเรียกครบสองจุดและไม่ซ้ำ |
| `sql.*` | ตาราง `eduroam_access` ครบ · คำสั่งบันทึก**ไม่มีรหัสผ่าน** · จำนวนแถวและเวลาล่าสุด (เฉพาะเมื่อ `ACCESS_LOG=mysql`) |
| `cert.*` | มีใบรับรอง · วันหมดอายุ · ออกโดย CA ที่ตั้งไว้ · **รหัสผ่านกุญแจถอดกุญแจจริงได้** |
| `sec.*` | ลบผู้ใช้ทดสอบแล้ว · ไม่มี client ที่ใช้ secret ตัวอย่าง · สิทธิ์ของกุญแจ · สิทธิ์ของ `site.conf` |
| `nro.*` | nro1 และ nro2 ตอบ Status-Server (ต้องใช้ `--network`) |
| `parent.*` | เครื่องของ realm หลักตอบ Status-Server (เฉพาะ `ROLE=sub` และต้องใช้ `--network`) |
| `idp.*` | ยืนยันตัวตนด้วย PEAP และ TTLS สำเร็จจริง (ต้องใช้ `--user`) |

สถานะมีสี่แบบ **ผ่าน · ไม่ผ่าน · ข้อสังเกต · ข้ามไป** และสคริปต์คืนค่าออกเป็น 1
เมื่อมีรายการที่ไม่ผ่าน จึงนำไปใช้ในงานอัตโนมัติได้

**nro2 ไม่ตอบถือเป็นข้อสังเกต ไม่ใช่ไม่ผ่าน** เพราะ nro2 เพิ่งถูกเพิ่มเข้าระบบ
และจะเริ่มให้บริการเมื่อ cut-off เสร็จ เมื่อ cut-off เสร็จแล้วให้เปลี่ยนค่า
`NRO2_IN_GRACE` ใน `script-check` เป็น `False` เพื่อให้รายงานเป็นไม่ผ่าน

### ไฟล์รายงานที่ส่งต่อได้

ทุกครั้งที่รัน จะได้ไฟล์รายงานหนึ่งไฟล์ที่ `/root/eduroam-check-<realm>-<วันเวลา>.txt`
(สิทธิ์ `600`) มีสองส่วนในไฟล์เดียว

- **ส่วนที่คนอ่าน** รายการที่ไม่ผ่านขึ้นก่อน พร้อมคำอธิบายว่าอาการที่ผู้ใช้เห็นคืออะไร
- **ส่วนที่เครื่องอ่าน** รูป `คีย์=ค่า` เช่น `check.conf.operator_name=PASS`
  พร้อม realm, รุ่น template, รุ่น freeradius, วันหมดอายุใบรับรองและ subject

**ไม่มีค่าความลับอยู่ในรายงาน** ความลับแสดงเป็นลายนิ้วมือสั้นแปดตัวอักษรกับความยาว
เช่น `nro.secret.fingerprint=a1b2c3d4` ซึ่งผู้ดูแล eduroam-TH ใช้เทียบได้ว่า
secret ตรงกับที่ออกให้หรือไม่ โดยไม่ต้องให้สถาบันส่งค่าจริงมา

**เมื่อขอความช่วยเหลือ ให้แนบไฟล์นี้แทนการอธิบายอาการ**

### ข้อที่ต้องรู้ก่อนใช้

`--network` จะส่ง Status-Server ไปที่ nro1 และ nro2 จริง ค่าปริยายจึงไม่ตรวจเครือข่าย

`--user` ต้องเป็นบัญชีจริงจากแหล่งข้อมูลผู้ใช้ที่ใช้งานอยู่ ไม่ใช่ผู้ใช้ในไฟล์ `users`
เพราะรายการ `sec.testuser.removed` กำหนดให้ลบผู้ใช้ในไฟล์นั้นออกก่อนเปิดใช้งานจริง
รหัสผ่านถามตอนรัน หรือตั้งตัวแปรสภาพแวดล้อม `EDUROAM_TEST_PASSWORD`

การยิงทดสอบต้องมี client ของเครื่องตัวเอง ซึ่งหลังเปิดใช้งานจริงจะไม่ใช่
`localhost` ที่ secret เป็น `testing123` อีก ให้ทำ client `localhost-mgmt`
ด้วย secret ที่สุ่มขึ้นตามตัวอย่างที่ 3 ใน `clients-local.conf`
แล้วส่งค่านั้นให้ตัวตรวจด้วย `--local-secret`

---

## 4. ไฟล์ในชุดนี้ และใครเป็นเจ้าของ

| ไฟล์ | เจ้าของ | การอัปเกรด template รุ่นถัดไป |
|---|---|---|
| `proxy-eduroam-main.conf` / `-sub.conf` | template | ทับ |
| `clients-eduroam-main.conf` / `-sub.conf` | template | ทับ |
| `sites-available/eduroam-main` / `-sub` | template | ทับ |
| `sites-available/eduroam-inner-tunnel` | template | ทับ |
| `sites-available/eduroam-status` | template | ทับ |
| `eduroam-realm-checks.conf` | template | ทับ |
| `eduroam-mon-checks.conf` | template | ทับ |
| `eduroam-access.conf` | template (ตัวสร้างเขียนทั้งไฟล์) | ทับ แล้วรัน `./script-generate` ซ้ำ |
| `mods-config/sql/main/mysql/queries-eduroam.conf` | template (ตัวสร้างเขียนเฉพาะบล็อก `post-auth` เมื่อ `ACCESS_LOG=mysql`) | ทับ แล้วรัน `./script-generate` ซ้ำ |
| `mods-available/eap-eduroam` | template | ทับ |
| `mods-available/cache-eduroam`, `files-eduroam`, `ldap-eduroam`, `sql-eduroam` | template | ทับ |
| `script-fix-permissions` | template | ทับ |
| `VERSION` | template | ทับ |
| `script-generate` | template | ทับ |
| `script-check` | template | ทับ |
| `site.conf.example` | template | ทับ |
| `template-pristine/*` | template | ทับ |
| **`site.conf`** | **สถาบัน** | **ไม่ทับ** |
| **`clients-local.conf`** | **สถาบัน** | **ไม่ทับ** |
| **`proxy-local.conf`** | **สถาบัน** | **ไม่ทับ** |
| **`mods-config/files-eduroam/authorize`** | **สถาบัน** | **ไม่ทับ** |
| `certs/*` | สถาบัน | ไม่ทับ |

**อุปกรณ์เครือข่ายของสถาบันเอง ให้ใส่ใน `clients-local.conf` เท่านั้น**
ไฟล์นั้นถูก include จาก `clients-eduroam.conf` อยู่แล้ว ไม่ต้องแก้ `radiusd.conf` เพิ่ม

**เซิร์ฟเวอร์ของ sub-realm ให้ใส่ใน `proxy-local.conf` และ `clients-local.conf` คู่กัน ด้วย secret เดียวกัน**
มีตัวอย่างในทั้งสองไฟล์ ตัวสร้างไม่แตะสองไฟล์นี้อีกแม้ใช้ `--force` จึงรันตัวสร้างซ้ำได้เสมอ

ไฟล์ของสถาบันสามไฟล์นี้ไม่มีอยู่ในชุดดาวน์โหลด มีเฉพาะต้นฉบับใน `template-pristine/`
ตัวสร้างสร้างให้เมื่อยังไม่มี การแตกชุดรุ่นใหม่จึงไม่ทับของเดิม

**ต้นฉบับห้ามแก้** ไฟล์ที่ลงท้าย `-main` หรือ `-sub` และทุกไฟล์ใน `template-pristine/`
เป็นต้นฉบับที่ตัวสร้างอ่าน การแก้ต้นฉบับจะหายเมื่ออัปเกรด template

**`site.conf` มีความลับอยู่ข้างใน** ต้องตั้งสิทธิ์ `600` และห้ามนำขึ้น git, Google Drive
หรือที่เก็บร่วม ตัวสร้างจะเตือนถ้าสิทธิ์กว้างเกินไป

ไฟล์ของแพ็กเกจ Debian เอง เช่น `radiusd.conf`, `clients.conf`, `proxy.conf`
และ `mods-available/*` ที่ไม่ลงท้ายด้วย `-eduroam` **ไม่ใช่ของชุดนี้**
ตัวสร้างแก้เฉพาะ `radiusd.conf` (บรรทัด `$INCLUDE` สองบรรทัด และ `suppress_secrets`)
กับ `dictionary` (สามบรรทัดท้ายไฟล์) ไม่แตะบรรทัดอื่น
นอกนั้นแก้เท่าที่คู่มือสั่ง และห้ามแทนที่ด้วยไฟล์จากที่อื่น

---

## 5. รายการค่าที่สถาบันต้องกรอก

ตารางนี้คือรายการค่าทั้งหมดของสถาบัน และทุกจุดที่ค่านั้นปรากฏ
ใช้เป็นรายการตรวจเวลากรอกด้วยมือ และเป็นที่มาของชื่อค่าใน `site.conf`

### 5.1 ค่าที่กระจายไปหลายไฟล์ -- พลาดบ่อยที่สุด

| ค่า | ปรากฏที่ |
|---|---|
| **realm ของสถาบัน** | `proxy-eduroam.conf` บล็อก `realm` และ `realm ~.` · `sites-available/eduroam` เงื่อนไข `&Realm ==` และ regex `/\.---\.---$/` ของ sub-realm และ `Operator-Name` · `eduroam-realm-checks.conf` regex กั้นหมวดที่ 3 · `eduroam-access.conf` regex ของ realm (เฉพาะเมื่อ `ACCESS_LOG=mysql`) · `certs/ca.cnf` `server.cnf` `client.cnf` ช่อง emailAddress และ commonName |
| **`Operator-Name`** | `sites-available/eduroam` ส่วน `pre-proxy` · ต้องเป็นเลข `1` ตามด้วย realm ไม่มีจุดหรือเว้นวรรคคั่น |
| **regex ของ sub-realm** | `sites-available/eduroam`, `eduroam-realm-checks.conf` และ `eduroam-access.conf` · **ต้องใส่ `\` หน้าจุดทุกตัว** |
| **รหัสผ่านกุญแจของเซิร์ฟเวอร์** | `certs/server.cnf` ช่อง `input_password` และ `output_password` · `mods-available/eap-eduroam` ช่อง `private_key_password` · ทั้งสามจุดต้องตรงกัน |
| **รหัสผ่านกุญแจของ CA** | `certs/ca.cnf` ช่อง `input_password` และ `output_password` |

realm จึงต้องกรอกตรงกัน **5 จุดในไฟล์คอนฟิก (6 จุดเมื่อ `ACCESS_LOG=mysql`) และอีก 6 ช่องในไฟล์ใบรับรองสามไฟล์**
ถ้ามีจุดใดไม่ตรง อาการที่เห็นจะเป็นผู้ใช้บางกลุ่มใช้งานไม่ได้ ไม่ใช่ระบบล่มทั้งระบบ
จึงมักถูกพบช้า

### 5.2 ค่าของ eduroam-TH NRO

| ค่า | ปรากฏที่ |
|---|---|
| **shared secret กับ NRO** | `proxy-eduroam.conf` บล็อก `home_server eduroam-th-1` และ `eduroam-th-2` · `clients-eduroam.conf` บล็อก `client eduroam-th-1` และ `eduroam-th-2` · **ทั้งสี่จุดใช้ค่าเดียวกัน** |

ที่อยู่ของ nro1 และ nro2 ใส่ค่าจริงมาให้แล้วและกำกับว่า `[KEEP]` ไม่ต้องกรอก

### 5.3 ตระกูลที่อยู่ IPv4 หรือ IPv6

เลือกอย่างใดอย่างหนึ่ง และต้องเลือกให้ตรงกันทั้งสามที่
`sites-available/eduroam` บล็อก `listen` · `proxy-eduroam.conf` บล็อก `home_server`
ของ NRO · `clients-eduroam.conf` บล็อก `client` ของ NRO

**ห้ามใส่ `ipv4addr` และ `ipv6addr` ในบล็อก `listen` เดียวกัน** freeradius จะใช้เพียง
ค่าแรกที่พบแล้วเงียบ ๆ ไม่ฟังอีกตระกูลหนึ่ง ซึ่งทำให้เข้าใจผิดว่าเปิดฟังครบแล้ว
ถ้าต้องการฟังทั้งสองตระกูลจริง ให้เปิดบล็อก `listen` ทั้งสองชุด

### 5.4 ค่าของแหล่งข้อมูลผู้ใช้ -- เลือกใช้ตามที่สถาบันมี

| แหล่ง | ไฟล์ | ค่าที่ต้องกรอก |
|---|---|---|
| ไฟล์ (ทดสอบเท่านั้น) | `mods-config/files-eduroam/authorize` | ผู้ใช้ทดสอบ **ต้องลบก่อนเปิดใช้งานจริง** |
| LDAP | `mods-available/ldap-eduroam` | `server` `identity` `password` `basedn` `filter` และวาง CA ของ LDAP ไว้ที่ `certs/ldap-ca.pem` |
| MySQL | `mods-available/sql-eduroam` | `server` `login` `password` `radius_db` |
| Microsoft NPS (ใช้ตัวสร้าง กรอกเพียง `NPS_IP` และ `NPS_SECRET`) | `proxy-eduroam.conf` | บล็อก `home_server` `home_server_pool` และ `realm` ของ NPS และสลับ `Proxy-To-Realm` ใน `sites-available/eduroam` |

การเก็บบันทึกการเข้าใช้งานลงฐานข้อมูล (`ACCESS_LOG=mysql`) ใช้ค่าชุด MySQL ชุดเดียวกันนี้
ไม่ว่าบัญชีผู้ใช้จะมาจากแหล่งใด ดูคู่มือหัวข้อการเก็บบันทึกการเข้าใช้งานลงฐานข้อมูล

### 5.5 อุปกรณ์และเซิร์ฟเวอร์อื่น

| ค่า | ปรากฏที่ |
|---|---|
| wireless controller และ AP ของสถาบัน | `clients-local.conf` |
| เซิร์ฟเวอร์ของ sub-realm | `clients-local.conf` และ `proxy-local.conf` ต้องเพิ่มคู่กันทั้งสองไฟล์ |
| secret ของ status server | `sites-available/eduroam-status` · ถ้าเว้น `STATUS_SECRET` ใน `site.conf` ว่างไว้ จะไม่เปิด status server |

---

## 6. สิ่งที่เปลี่ยนในรุ่นนี้

1. **เพิ่ม nro2** ชุดนี้ตั้ง `eduroam-th-1` และ `eduroam-th-2` เป็นปลายทางทั้งคู่ด้วยค่าจริง
   เหลือให้กรอกเพียง secret ซึ่งใช้ค่าเดียวกันทั้งสองเครื่อง
2. **pool เป็น `keyed-balance`** พร้อมกำหนด `Load-Balance-Key` ใน `pre-proxy`
   **ห้ามเปลี่ยนเป็น `load-balance`** เพราะจะกระจายแพ็กเกตของการสนทนา EAP ชุดเดียวกัน
   ไปคนละเครื่อง แล้วการยืนยันตัวตนจะล้มเหลวแบบสุ่ม
3. **แก้บั๊ก `listen`** ฉบับก่อนใส่ `ipv4addr` และ `ipv6addr` ไว้ในบล็อกเดียวกัน
   ซึ่งทำให้ฟังเฉพาะ IPv4 โดยไม่มีคำเตือน รุ่นนี้แยกบล็อกตามตระกูลที่อยู่
4. **เพิ่ม `clients-local.conf`** แยกอุปกรณ์ของสถาบันออกจากไฟล์ของ template
   เพื่อให้การอัปเกรดไม่ทับค่าของสถาบัน
5. **เพิ่มด่านกันลูป** ในกิ่งที่ส่งคำขอออกไปที่ NRO ของ `sites-available/eduroam`
   ปฏิเสธกรณีคำขอของ realm ภายนอกเข้ามาจาก NRO เอง
6. **แก้การคัดกรอง realm** เลิกใช้กฎที่ปฏิเสธทุก realm ที่ลงท้าย `.com` และ `.co.xx`
   ซึ่งปฏิเสธผู้มาเยือนที่ถูกต้องด้วย เปลี่ยนเป็นรายชื่อโดเมนผู้บริโภคที่ระบุชัด
   และให้รายชื่อนั้นทำงานเฉพาะคำขอที่ realm ไม่ใช่ของสถาบัน
   ส่วนการตรวจเชิงโครงสร้างยังใช้กับทุกทิศทาง
7. **เพิ่ม `script-fix-permissions`** แทน `chown -Rh freerad:freerad` ซึ่งโอนกุญแจส่วนตัว
   ให้เป็นของผู้ใช้ที่เดมอนรันอยู่ รุ่นนี้ให้ `root` เป็นเจ้าของ กลุ่ม `freerad` อ่านได้เท่านั้น
8. **เพิ่ม `VERSION`** เพื่อให้ตอบได้ว่าสถาบันใช้ชุดคอนฟิกรุ่นใดเวลาขอความช่วยเหลือ
9. **เพิ่มคำเตือนเรื่องใบรับรองของ realm ที่มีหลายเครื่อง** ทุกเครื่องของ realm เดียวกัน
   ต้องใช้ใบรับรองใบเดียวกัน ห้ามรัน `certs/bootstrap` แยกบนแต่ละเครื่อง
10. **เพิ่มตัวสร้างคอนฟิก** `script-generate` กับ `site.conf` ไฟล์ค่าเดียวของสถาบัน
    และไดเร็กทอรี่ `template-pristine` สำหรับต้นฉบับของไฟล์ที่ใช้งานในที่เดิม
11. **`script-fix-permissions` อ้างไดเร็กทอรี่ของตัวเองเป็นค่าปริยาย** จึงไม่ไปแก้ไดเร็กทอรี่อื่น
    โดยไม่ตั้งใจเวลารันจากที่อื่น
12. **เพิ่มตัวตรวจก่อนใช้งานจริง** `script-check` พร้อมไฟล์รายงานที่ส่งต่อผู้ดูแลได้
    และรหัสรายการตรวจที่ใช้คำศัพท์ร่วมกับ eduroam-mon
13. **`script-fix-permissions` ตั้ง `site.conf` เป็น 600 ไม่ใช่ 640** เพราะไฟล์นั้นเก็บความลับ
    และตัวเดมอนไม่ได้อ่านมันเลย จึงไม่มีเหตุให้เปิดให้กลุ่ม `freerad` อ่าน
14. **เพิ่มตัวอย่าง client `localhost-mgmt`** ใน `clients-local.conf` สำหรับตรวจระบบ
    ด้วยตัวเองหลังปิด `localhost` ที่ใช้ secret ตัวอย่างไปแล้ว
15. **เพิ่มการเก็บบันทึกการเข้าใช้งานลงฐานข้อมูล** `ACCESS_LOG` ใน `site.conf` ค่าปริยายคือไม่เปิด
    ทำงานแยกจาก `BACKEND` และฐานข้อมูลที่ล่มไม่ทำให้ผู้ใช้ยืนยันตัวตนไม่ผ่าน
16. **บันทึก `reply_log` ของ Access-Reject** เดิมไฟล์ reply-detail มีแต่รายการที่ผ่าน
17. **`BACKEND=sql` ปรับไฟล์ให้ครบ** ตัวสร้างเปิดบล็อก `sql-eduroam` ใน `eduroam-inner-tunnel`
    และตั้ง `sql_user_name` ตาม `SQL_USER_WITH_REALM` เหลือเพียงติดตั้ง `freeradius-mysql` และทำ symlink
18. **เพิ่ม `proxy-local.conf`** สำหรับ sub-realm เดิมต้องแก้ `proxy-eduroam.conf` ด้วยมือ แล้วรันตัวสร้างซ้ำไม่ได้
    สถาบันที่เคยเพิ่ม sub-realm ไว้ใน `proxy-eduroam.conf` หรือ `clients-eduroam.conf` ให้ย้ายมาไว้ใน
    `proxy-local.conf` และ `clients-local.conf` ก่อน แล้วจึงรัน `./script-generate --force` หนึ่งครั้ง
19. **แก้การอัปเกรดทับไฟล์ของสถาบัน** ชุดดาวน์โหลดรุ่น 2026-12-15 และก่อนหน้ามี `clients-local.conf`
    และ `mods-config/files-eduroam/authorize` อยู่ด้วย การแตกทับจึงล้างรายการอุปกรณ์และนำบัญชีทดสอบกลับมา
    รุ่นนี้ย้ายต้นฉบับไปไว้ใน `template-pristine/`
20. **สคริปต์ทั้งสามแสดงขั้นตอนการทำงาน** และมี `--quiet`
21. **สลับแหล่งบัญชีได้จาก `BACKEND` ทุกแบบ** ตัวสร้างเปิดบล็อก `ldap-eduroam` หรือ `sql-eduroam` ใน `eduroam-inner-tunnel`
    และบล็อก NPS พร้อม `Proxy-To-Realm` ให้ และปิดให้เมื่อเปลี่ยนกลับ บล็อกที่สถาบันเปิดเองจะไม่ถูกปิด
    สถาบันที่เคยเปิดบล็อก NPS ด้วยมือ ให้กรอก `NPS_IP` และ `NPS_SECRET` แล้วใช้ `--force` หนึ่งครั้ง
22. **แสดงบรรทัดที่แก้ด้วยมือ** เมื่อตัวสร้างหยุด และสำรอง `certs/*.cnf` กับ `xpextensions` ก่อนเขียนทุกครั้ง
23. **เว้น `NRO_SECRET` ว่างได้ระหว่างติดตั้ง** ตัวสร้างเตือนแล้วทำต่อ `script-check` จะไม่ผ่านจนกว่าจะกรอก
24. **`script-check` เพิ่มรายการ `conf.backend_ldap`**
25. **`script-check` ตรวจเครื่อง Sub-Realm ได้ถูกต้อง** เดิมขึ้น FAIL เพราะหา nro1 และ nro2 เสมอ
    เมื่อ `ROLE=sub` จะตรวจเครื่องของ realm หลักแทน รายการใหม่คือ `conf.parent` `conf.secret.parent` และ `parent.reachable`
    ส่วนรายการของ NRO ขึ้น SKIP · ผลตรวจของ `ROLE=main` ไม่เปลี่ยน
26. **ตัวสร้างเพิ่มบรรทัด `$INCLUDE` ของ eduroam ใน `radiusd.conf` ให้** ไม่ต้องแก้ด้วยมือ ที่แก้ไว้แล้วจะไม่เพิ่มซ้ำ
    ถ้าหาตำแหน่งไม่พบจะหยุดก่อนเขียนไฟล์ใด ๆ และบอกบรรทัดที่ต้องเพิ่มเอง
    `script-check` เพิ่มรายการ `conf.radiusd_include` เพราะ `freeradius -XC` ผ่านแม้ไม่มีสองบรรทัดนี้
27. **ตัวสร้างเปิดใช้ไซต์กับโมดูล และสร้างใบรับรองให้** ไม่ต้องทำ symlink หรือรัน `bash bootstrap` เอง
    ลบเฉพาะลิงก์ `default` และ `inner-tunnel` ที่แพคเกจทำไว้ และไม่สร้างใบรับรองทับของเดิม
    ค่าใหม่ใน `site.conf` คือ `CREATE_CERTS` · รายงานแสดงสถานะของทุกขั้น ทั้งใน `script-generate` และ `script-fix-permissions`
    `script-check` เพิ่มรายการ `conf.sites_enabled` และ `conf.mods_enabled`
28. **`STATUS_SECRET` ว่างหมายถึงไม่เปิด status server** เดิมตัวสร้างสุ่มค่าให้
    สถาบันที่เปิดใช้อยู่แล้วต้องกรอก `STATUS_SECRET` ก่อนรันตัวสร้าง เพราะการแตกชุดคอนฟิกใหม่ทำให้ไฟล์กลับไปใช้ค่าตัวอย่าง
    หรือปิดด้วย `rm sites-enabled/eduroam-status`
29. **`--dry-run` ใช้คำที่บอกชัดว่ายังไม่ได้ทำ** เช่น `would write` และ `would link` ไม่แสดงขั้นตอนถัดไป
    และปิดท้ายด้วยคำสั่งที่ใช้รันจริง
30. **ค้นบัญชีได้หลายแหล่งพร้อมกัน** เปิดบล็อก `ldap-eduroam` หรือ `sql-eduroam` ใน `sites-available/eduroam-inner-tunnel`
    เพิ่มจากแหล่งใน `BACKEND` ได้ ตัวสร้างคงบล็อกนั้นไว้และทำลิงก์ของโมดูลให้ ถ้ากรอกค่าของแหล่งนั้นใน `site.conf` ครบ
    ถ้ายังไม่ได้กรอก ตัวสร้างจะปิดบล็อกกลับและเตือนชื่อค่าที่ขาด เพราะ FreeRADIUS จะไม่เริ่มทำงาน
    **การแตกชุดใหม่ทับทำให้ไฟล์นี้กลับเป็นต้นฉบับ** สถาบันที่เปิดบล็อกด้วยมือไว้ต้องเปิดใหม่ก่อนรันตัวสร้าง
31. **ลำดับการค้นบัญชีเปลี่ยนเป็น files, sql, ldap** เดิมค้น LDAP ก่อน SQL มีผลเฉพาะสถาบันที่เปิดทั้งสองแหล่ง
32. **ค่าของ LDAP หรือ SQL ที่กรอกไม่ครบทำให้ตัวสร้างหยุด** ไม่ว่า `BACKEND` เป็นค่าใด
    ให้กรอกให้ครบ หรือลบค่าที่กรอกไว้ถ้ายังไม่ใช้แหล่งนั้น ค่าตั้งต้นของ `SQL_SERVER` และ `SQL_DB` ไม่นับ
33. **ค้นบัญชีครั้งเดียวต่อการล็อกอิน** เดิม PEAP ค้นสองครั้ง โมดูลใหม่ `cache-eduroam` เก็บผลไว้ในหน่วยความจำ 10 วินาที
    จึงอาจใช้เวลาถึง 10 วินาทีกว่าการเปลี่ยนรหัสผ่านหรือการระงับบัญชีจะมีผล บัญชีที่ตั้ง `Auth-Type := Reject` ไว้จะไม่ถูกเก็บ
    **หลังแตกชุดใหม่ต้องรัน `./script-generate` ก่อนเริ่มบริการ** เพราะไซต์ inner tunnel เรียกโมดูลนี้ ถ้าไม่มีลิงก์ใน `mods-enabled` FreeRADIUS จะไม่เริ่มทำงาน
34. **`freeradius -X` ไม่แสดงรหัสผ่านของผู้ใช้** ตัวสร้างตั้ง `suppress_secrets = yes` ใน `radiusd.conf`
    และกำหนดให้ `Cleartext-Password` `NT-Password` `Password-With-Header` เป็นความลับในไฟล์ `dictionary`
    ค่าเหล่านี้แสดงเป็น `<<< secret >>>` ถ้าต้องดูค่าจริงให้ใช้ `freeradius -Xx` สถาบันที่ตั้ง `suppress_secrets` เองไว้แล้ว ตัวสร้างจะไม่เปลี่ยน
    `cache-eduroam` เก็บ NT hash แทนรหัสผ่าน **hash นี้ยังแสดงตอนเก็บและใช้ล็อกอินแบบ MSCHAPv2 ได้ จึงต้องถือว่าผลของ `-X` เป็นความลับ**
    `script-check` เพิ่มรายการ `conf.hide_passwords` ซึ่งเตือนแต่ไม่ทำให้ตรวจไม่ผ่าน

---

## 7. ลำดับการติดตั้งโดยย่อ

ขั้นตอนเต็มอยู่ในคู่มือ `eduroam Setup Workshop - Debian - Main`

1. สำรองคอนฟิกเดิม
2. แตกชุดนี้ลง `/etc/freeradius/3.0`
3. กรอกค่าใน `site.conf` แล้ว `./script-generate`
   (หรือกรอกทุกจุดที่กำกับ `[SITE]` ด้วยมือตามคู่มือ)
4. ตรวจใบรับรองที่ตัวสร้างออกให้ (ถ้ากรอกด้วยมือ ให้รัน `bash bootstrap` ใน `certs`)
5. `./script-fix-permissions`
6. `freeradius -XC` ต้องได้ `Configuration appears to be OK`
7. ทดสอบด้วย `tool/rad_eap_test` ทั้ง PEAP และ TTLS
8. `./script-check` แล้วแก้ทุกรายการที่ไม่ผ่าน
   โดยเฉพาะการลบผู้ใช้ทดสอบ และการปิด client `localhost` ที่ใช้ secret `testing123`
9. `./script-check --network --user <บัญชีจริง>` เพื่อยืนยันครบวงจรก่อนเปิดใช้งาน
