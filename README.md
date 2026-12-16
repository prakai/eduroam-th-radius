# eduroam-TH RADIUS setup and configuration

ชุดคอนฟิกต้นแบบและเครื่องมือสำหรับติดตั้ง FreeRADIUS เป็น Identity Provider และ
Service Provider ของ eduroam ให้สถาบันสมาชิก eduroam-TH

*Reference FreeRADIUS configuration templates and tooling for eduroam-TH member
institutions. Documentation is in Thai.*

---

## ชุดนี้มีอะไร

| ส่วน | รายละเอียด |
|---|---|
| `template/` | ชุดคอนฟิกที่แตกลงใน `/etc/freeradius/3.0` ได้โดยตรง |
| `template/script-generate` | ตัวสร้างคอนฟิก กรอกค่าที่ `site.conf` ไฟล์เดียวแล้วกระจายให้ครบทุกจุด |
| `template/script-check` | ตัวตรวจก่อนเปิดใช้งานจริง ออกไฟล์รายงานที่ส่งต่อผู้ดูแลได้ |
| `template/script-fix-permissions` | ตั้งเจ้าของและสิทธิ์ของไดเร็กทอรี่คอนฟิกให้ถูกต้อง |
| `test-tool/` | เครื่องมือยิงทดสอบ EAP ครอบ `eapol_test` |
| `make-dist.sh` | แพ็กไฟล์สำหรับแจก พร้อม `sha256` |
| `docs/` | คู่มือติดตั้งฉบับเต็ม ทั้ง Markdown และ Word |

เป้าหมายคือ **Debian 13 (trixie) กับ FreeRADIUS 3.2** ไดเร็กทอรี่คอนฟิกของ Debian
ยังชื่อ `/etc/freeradius/3.0` ตามเดิม

---

## เริ่มต้น

ขั้นตอนเต็มอยู่ใน [คู่มือติดตั้ง](docs/manual.md) โดยย่อคือ

```sh
apt update && apt upgrade -y
apt install ntpsec freeradius make wget python3 eapoltest -y

cd /etc/freeradius/3.0
tar czf /root/freeradius-backup-$(date +%F-%H%M).tgz /etc/freeradius

# ดาวน์โหลดและตรวจค่า sha256  เลขรุ่นคือวันที่ออกชุดคอนฟิก ดูได้ที่หน้า Releases
VER=2026-12-16e
BASE=https://github.com/prakai/eduroam-th-radius/releases/download/$VER
wget $BASE/$VER-freeradius-3-debian-eduroam.tar.gz
wget $BASE/SHA256SUMS -O SHA256SUMS
sha256sum -c SHA256SUMS
tar vxfz $VER-freeradius-3-debian-eduroam.tar.gz

# กรอกค่าของสถาบันไฟล์เดียว แล้วให้ตัวสร้างกระจายให้
cp site.conf.example site.conf
chmod 600 site.conf
nano site.conf
./script-generate

./script-fix-permissions
freeradius -XC
```

รายละเอียดของเครื่องหมาย `[SITE]` และ `[KEEP]` รายการค่าที่ต้องกรอกทั้งหมด
และคำอธิบายตัวสร้างกับตัวตรวจ อยู่ใน [`template/README-template.md`](template/README-template.md)

---

## ตรวจก่อนเปิดใช้งานจริง

```sh
./script-check                      # ตรวจเฉพาะในเครื่อง
./script-check --network            # ตรวจการติดต่อ nro1 และ nro2 ด้วย
./script-check --user u@realm       # ทดสอบยืนยันตัวตนจริงด้วย PEAP และ TTLS
```

ตัวตรวจออกไฟล์รายงานที่ `/root/eduroam-check-<realm>-<วันเวลา>.txt`
**เมื่อขอความช่วยเหลือ ให้แนบไฟล์นี้แทนการอธิบายอาการ**
รายงานไม่มีค่าความลับ ความลับแสดงเป็นลายนิ้วมือสั้นเท่านั้น

---

## ข้อควรรู้ที่สำคัญที่สุด

**NRO ของ eduroam-TH มีสองเครื่อง** คือ `nro1` และ `nro2` ทำงานอิสระจากกัน
ชุดนี้ตั้งทั้งสองเครื่องเป็นปลายทางให้แล้ว เหลือให้กรอกเพียง shared secret
ซึ่งใช้ค่าเดียวกันทั้งสองเครื่อง

**pool ต้องเป็น `keyed-balance` ไม่ใช่ `load-balance`** เพราะ EAP บังคับให้ทุกแพ็กเกต
ของการสนทนาชุดเดียวกันไปที่เครื่องเดียวกัน ถ้าใช้ `load-balance` การยืนยันตัวตน
จะล้มเหลวแบบสุ่ม ซึ่งเป็นอาการที่หาสาเหตุยากที่สุด

**ถ้า realm ของคุณมีเซิร์ฟเวอร์มากกว่าหนึ่งเครื่อง ทุกเครื่องต้องใช้ใบรับรองใบเดียวกัน**
ห้ามสร้างใบรับรองแยกบนแต่ละเครื่อง เพราะอุปกรณ์ผู้ใช้จำใบรับรองที่เคยยอมรับไว้
ตั้งแต่เครื่องที่สองให้สำเนา `certs` จากเครื่องแรกมาก่อน และตั้ง `CREATE_CERTS=no` ใน `site.conf`

**`site.conf` มีความลับอยู่ข้างใน** ตั้งสิทธิ์ `600` และห้ามนำขึ้น git หรือที่เก็บร่วม
ไฟล์ `.gitignore` ของ repository นี้กันไว้แล้ว แต่ให้ระวังที่เก็บอื่นด้วย

---

## แพ็กไฟล์สำหรับแจก

```sh
bash make-dist.sh
```

ได้ไฟล์ใน `dist/` พร้อม `SHA256SUMS` ไฟล์ในแพ็กเป็นของ `root:root` และไม่มีรายการ
ไดเร็กทอรี่ในไฟล์ จึงแตกทับ `/etc/freeradius/3.0` ได้โดยไม่เปลี่ยนเจ้าของไดเร็กทอรี่เดิม
ไฟล์ที่ตัวสร้างสร้างขึ้นและไฟล์ความลับจะไม่ถูกแพ็กเข้าไป

---

## การแจ้งปัญหา

เปิด issue พร้อมแนบไฟล์รายงานจาก `script-check` และระบุรุ่นของชุดคอนฟิกจากไฟล์ `VERSION`
**ห้ามแนบ `site.conf` ใบรับรอง หรือค่า secret ใด ๆ**
