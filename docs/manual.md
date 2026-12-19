# คู่มือการติดตั้ง RADIUS server สำหรับบริการ eduroam

## สำหรับการเป็นผู้ให้บริการหลัก (Main Realm) ของสถาบัน

## 1. บทนำ และสภาพแวดล้อม

### 1.1 บทนำ

eduroam ย่อมาจาก “educational roaming” เป็นเครื่องหมายที่จดทะเบียนโดย TERENA ที่ก่อกำเนิดจากเครือข่ายการศึกษาและวิจัยของยุโรป (NRENs) เพื่อการใช้งานเครือข่ายที่เรียบง่าย ปลอดภัย และรองรับผู้ใช้งานที่ขยายตัวเพิ่มมากขึ้นได้  โดย eduroam เป็นบริการเครือข่ายโรมมิ่งเพื่อการศึกษาและวิจัยสำหรับนักศึกษาและบุคลากรของสถาบันการศึกษาที่เป็นสมาชิกเครือข่าย eduroam เพื่ออำนวยความสะดวกในการใช้งานเครือข่ายอินเตอร์เน็ตได้ โดยอยู่ภายใต้เงื่อนไขการใช้งานของสถาบันผู้ให้บริการเครือข่าย (Service Provider)

eduroam เริ่มต้นขึ้นในปี 2546 จากการสาธิตความเป็นไปได้สำหรับการให้บริการงานเครือข่ายโรมมิ่งข้ามเครือข่าย โดยการใช้มาตรฐาน 802.1x ทำงานร่วมกับ RADIUS Server ของแต่ละสถาบันเพื่อให้บริการกับนักศึกษาและนักวิจัยจากสถาบันสมาชิกจาก 5 ประเทศ ประกอบด้วย เนเธอเลนด์ ฟินแลน โปรตุเกส โครเอเชีย และสหราชอาณาจักร

สำหรับในประเทศไทย สำนักงานบริหารเทคโนโลยีสารสนเทศเพื่อพัฒนาการศึกษา (UniNet) จะทำหน้าที่เป็นผู้ดำเนินการหลักของประเทศไทย (National Roaming Operator for Thailand: NRO) เป็นผู้รับผิดชอบการให้บริการ eduroam สำหรับประเทศไทย และเป็นผู้กำหนดนโยบายการใช้งานระดับประเทศ

คู่มือฉบับนี้เป็นขั้นตอนการติดตั้งแม่ข่าย freeradius สำหรับสถาบันสมาชิกในประเทศไทย เพื่อเชื่อมเข้าต่อบริการเข้ากับ eduroam ประเทศไทย และให้บริการตรวจสอบบัญชีผู้ใช้ของสถาบันที่เชื่อมต่อเข้ากับบริการ eduroam

ขั้นตอนการติดตั้ง จะประกอบด้วย 3 ขั้นตอนหลัก กับ 1 ขั้นตอนเสริม ประกอบด้วย

1. การติดตั้งและทดสอบพื้นฐาน
   เป็นขั้นตอนหลักที่จะทำให้ RADIUS Server ทำงานได้ด้วยตัวเอง ใช้บัญชีผู้ใช้ที่มีอยู่ในไฟล์ของโปรแกรม

2. การติดตั้งใช้งานร่วมกับ eduroam-TH

   เป็นขั้นตอนหลักที่จะทำให้ RADIUS Server ของสถาบันเชื่อมต่อบริการเข้ากับ RADIUS Server ของ eduroam-TH หรือ NRO และบริการเป็นส่วนหนึ่งของเครือข่าย eduroam

3. การเชื่อมต่อกับเครื่องให้บริการย่อย (Sub-Realm) ของสถาบัน

   เป็นขั้นตอนเสริมกรณีที่สถาบันมีการบริหารบัญชีแยกเป็นบริการย่อย หรือ Sub-Realm

4. การเลือกใช้ฐานข้อมูลบัญชีผู้ใช้จากระบบภายนอก
   เป็นขั้นตอนหลักที่จะทำให้ RADIUS Server ของสถาบันตรวจสอบบัญชีผู้ใช้ภายในสถาบันได้ โดยบัญชีผู้ใช้ที่ RADIUS Server ใช้ในการตรวจสอบนั้นมาจากฐานข้อมูลบัญชีผู้ใช้ที่อยู่ภายนอกโปรแกรม RADIUS Server ในคู่มือฉบับนี้มีขั้นตอนแนะนำสำหรับใช้ฐานข้อมูลบัญชีผู้ใช้ภายนอกจำนวน 3 ทางเลือก

   - การติดตั้งโดยมี LDAP Server เป็นฐานข้อมูลบัญชีผู้ใช้

   - การติดตั้งโดยมี MySQL เป็นฐานข้อมูลบัญชีผู้ใช้

   - การติดตั้งโดยมี Microsoft NPS (Network Policy Service) เป็นบริการตรวจสอบบัญชีผู้ใช้

วิธีการติดตั้ง เป็นการแนะนำคำสั่งในการดำเนินการอย่างเป็นลำดับ พร้อมตัวอย่างคำสั่งที่ตรงกับสภาพแวดล้อมของ เครื่องมากที่สุด เช่น การติดตั้งแพคเกจ การแก้ไขไฟล์ การทดสอบการทำงาน เป็นต้น โดยคุณสมบัติของโปรแกรม เกือบทั้งหมด เป็นการนำไฟล์สำเร็จรูปที่ผ่านการปรับรูปแบบเพื่อไม่ให้ซ้ำกับไฟล์คุณสมบัติเดิมของโปรแกรม นำมาติดตั้ง ดำเนินการแก้ไขเนื้อหาในไฟล์ให้เหมาะสม และใช้งาน

เพื่อให้การติดตั้งมีความถูกต้องและสามารถทำงานได้อย่างไม่มีข้อผิดพลาด จำเป็นต้องดำเนินการตามลำดับขั้นโดย ละเอียด ยกเว้นการเลือกใช้ฐานข้อมูลบัญชีผู้ใช้ที่สามารถเลือกได้อย่างใดอย่างหนึ่ง

ในบทที่ 9 การตรวจวิเคราะห์และการบำรุงรักษา เป็นส่วนของการแนะนำการปรับแต่งคุณสมบัติ เพื่อให้ RADIUS server ทำงานที่แตกต่างหรือเพิ่มเติมจากการติดตั้งนี้ รวมถึงการตรวจสอบกิจกรรมที่เกิดขึ้นที่บันทึกไว้ในไฟล์ Log

วิธีการกำหนดคุณสมบัติของอุปกรณ์ WLC หรือ AP ให้ทำงานร่วมกับ RADIUS server แยกเป็นคู่มืออีกเล่มหนึ่ง คือคู่มือการตั้งค่า Wireless Controller ร่วมกับ RADIUS Server สำหรับบริการ eduroam

ลักษณะเด่นของการกำหนดคุณสมบัติในการติดตั้งนี้คือ สามารถเปิดโอกาสให้สมาชิกภายในองค์กรใช้บริการเครือข่ายภายในองค์กรได้ ประโยชน์ก็เพื่อให้สมาชิกดำเนินการกำหนดคุณสมบัติการเชื่อมต่อจากเครือข่ายภายในให้สำเร็จก่อน แก้ปัญหาให้เสร็จก่อน จากนั้นจึงจะไปใช้บริการจากผู้ให้บริการอื่นได้ทันที

### 1.2 รุ่นของระบบปฏิบัติการและโปรแกรม freeradius ที่ติดตั้ง

การติดตั้งและกำหนดคุณสมบัติของโปรแกรมในคู่มือการติดตั้ง RADIUS server สำหรับบริการ eduroam นี้จะดำเนินการบนของระบบปฏิบัติการ Debian 13 (trixie) และโปรแกรม freeradius รุ่น 3.2 (ไดเร็กทอรี่คอนฟิกของ Debian ยังชื่อ /etc/freeradius/3.0) แต่อาจสามารถนำขั้นตอนหรือหลักการไปปรับใช้กับระบบปฏิบัติการอื่น หรือโปรแกรม freeradius รุ่นอื่นนั้น

คำสั่งและไฟล์จะอ้างอิงตามระบบปฏิบัติการและโปรแกรม freeradius จึงควรเลือกใช้คำสั่งอย่างถูกต้อง ดังนี้

- Debian 13.8 (trixie) ตรวจด้วย `cat /etc/os-release`
- freeradius 3.2.7 ตรวจด้วย `freeradius -v`

### 1.3 โครงสร้างเครือข่ายประกอบการติดตั้ง

คุณสมบัติหรือการตั้งค่าการทำงานของโปรแกรม freeradius และบริการประกอบ จะเป็นไปตามโครงสร้างการเชื่อมต่อเครือข่ายดังภาพต่อไปนี้

```
|	+------------------+
+---| eduroam-TH nro1  |
|	+------------------+
|    nro1.uni.net.th (202.28.112.6)
|
|	+------------------+
+---| eduroam-TH nro2  |
|	+------------------+
|    nro2.uni.net.th (202.28.197.6)
|
|	+------------------+
+---| RADIUS server    |  Main Realm
|	+------------------+  eduroam@uxx.ac.th
|    radius.uxx.ac.th (192.168.1.1)
|
|	+------------------+
+---| RADIUS server    |  Sub-Realm
|	+------------------+  eduroam@abc.uxx.ac.th
|    radius.abc.uxx.ac.th (192.168.1.111)
|
|
|
|	+-------------------+
+---| LDAP/MySQL server |  ldap.uxx.ac.th
|	+-------------------+  user@uxx.ac.th
|    ldap.uxx.ac.th (192.168.1.2)
|    mysql.uxx.ac.th (192.168.1.2)
|     (radius:radpass@mysql.uxx.ac.th/radius)
|          or
|	+------------------+
+---| Microsoft NPS    |  ad.uxx.local/UXX.LOCAL
|	+------------------+  user@uxx.ac.th
|    ad.uxx.ac.th (192.168.1.3)
|    ipaddr = xxx.xxx.xxx.xxx
|    port = 1812
|    secret = XXXXXXXXXXXXXXXX
|
+---[ WLC or AP ]
```

NRO ของ eduroam-TH มีเครื่องแม่ข่ายสองเครื่องคือ nro1 และ nro2 ทำงานอิสระจากกัน ไม่มีที่อยู่เสมือน การตั้งค่าปกติคือใช้ทั้งสองเครื่อง ชุดคอนฟิกใส่ที่อยู่ของทั้งสองเครื่องมาให้เรียบร้อยแล้ว ผู้ติดตั้งไม่ต้องเลือกว่าจะใช้เครื่องใด เหลือเพียงกรอก secret ซึ่งใช้ค่าเดียวกันทั้งสองเครื่อง

RADIUS server ของสถาบันรู้จัก NRO สองทาง ขาออกประกาศเป็น home server ในไฟล์ `proxy-eduroam.conf` และขาเข้าประกาศเป็น client ในไฟล์ `clients-eduroam.conf` ทั้งสองไฟล์มีรายการของ nro1 และ nro2 ครบอยู่แล้ว

ไฟร์วอลล์ของสถาบันต้องเปิด UDP 1812 และ 1813 กับที่อยู่ของทั้งสองเครื่อง ทั้งขาเข้าและขาออก ถ้าเปิดเฉพาะ nro1 คำขอที่มาจาก nro2 จะถูกทิ้งโดยไม่มีข้อความใดในไฟล์ log ซึ่งเป็นอาการที่หาสาเหตุได้ยาก

รายละเอียดการตั้งค่าและเหตุผลที่ชุดคอนฟิกใช้ `keyed-balance` ไม่ใช่ `load-balance` อยู่ในหัวข้อ 4.4

```
== Hosts Account/Password ==
Linux: root/asdf
Windows: Administrator/Asdf1234
```

## 2. เตรียมเครื่อง ติดตั้งแพคเกจ ดาวน์โหลดและแตกชุดคอนฟิก

เป็นการติดตั้งและกำหนดคุณสมบัติพื้นฐานให้ RADIUS server สามารถทำงานได้ด้วยตัวเอง ประกอบด้วยการติดตั้งโปรแกรม ติดตั้งแพคเกจพื้นฐาน ติดตั้งแพคเกจสนับสนุน ติดตั้งโปรแกรมสำหรับทดสอบ แก้ไขคุณสมบัติพื้นฐาน และทดสอบการทำงาน โดยการทดสอบจะนำข้อมูลผู้ใช้แบบไฟล์ข้อความที่มีอยู่ไฟล์ user-eduroam.conf มาใช้งาน

### 2.1 สำรองไฟล์ก่อนเริ่ม และตรวจคอนฟิกทุกครั้งที่แก้

ก่อนเริ่มแต่ละบท ให้สำรองไดเร็กทอรี่คอนฟิกไว้ก่อน

```
tar czf /root/freeradius-backup-$(date +%F-%H%M).tgz /etc/freeradius 2>/dev/null
```

ทุกครั้งที่แก้ไฟล์คุณสมบัติ ให้ตรวจไวยากรณ์ก่อนรีสตาร์ต บรรทัดสุดท้ายต้องเป็น Configuration appears to be OK ถ้าไม่ใช่ ให้อ่านบรรทัดก่อนหน้าซึ่งบอกชื่อไฟล์และเลขบรรทัดที่ผิด (ดูหัวข้อ 9.6 ข้อความผิดพลาดที่พบบ่อยและวิธีแก้)

```
freeradius -XC
```

ถ้าแก้ไม่ได้ ให้คืนค่าจากไฟล์สำรอง

```
tar xzf /root/freeradius-backup-<date>.tgz -C /
```

### 2.2 อัพเกรดแพคเกจล่าสุดและแพคเกจพื้นฐาน

```
apt update
apt upgrade -y
```

อาจต้องรีสตาร์ทเครื่อง

```
apt install ntpsec -y
```

### 2.3 ติดตั้งแพคเกจ freeradius และแพคเกจสนับสนุน

```
apt install freeradius -y
apt install make -y
apt install wget -y
apt install python3 -y
```

make ใช้สร้างใบรับรองในขั้นสร้างไฟล์ Certificate (ถ้าไม่มี make สคริปต์ bootstrap จะสร้างไฟล์ dh ขนาด 2048 บิต ซึ่งใช้เวลานานและไม่จำเป็น)

python3 ใช้สำหรับสคริปต์ script-generate และ script-check Debian 13 ส่วนใหญ่มีอยู่แล้ว คำสั่งนี้จึงมักไม่ติดตั้งอะไรเพิ่ม

### 2.4 ติดตั้งและดาวน์โหลดเครื่องมือสำหรับทดสอบ

เป็นเครื่องมือหรือโปรแกรมสำหรับใช้ทดสอบการทำงานไปยัง RADIUS Server โดยสามารถทดสอบกับ RADIUS Server เกี่ยวกับ WPA-Enterprise ถึงขั้น phase-2 ได้

```
apt install eapoltest -y

cd /etc/freeradius/3.0

VER=2026-12-19b
wget https://github.com/prakai/eduroam-th-radius/releases/download/$VER/$VER-freeradius-test-tool.tar.gz

tar vxfz $VER-freeradius-test-tool.tar.gz
```

ไฟล์ทั้งหมดอยู่ที่ https://github.com/prakai/eduroam-th-radius หน้า Releases ให้ตั้งค่า VER เป็นเลขรุ่นที่ต้องการใช้ ซึ่งเป็นวันที่ออกชุดคอนฟิกนั้น เลขรุ่นของชุดที่ติดตั้งอยู่ตรวจได้จากไฟล์ VERSION ในไดเร็กทอรี่คอนฟิก

### 2.5 ดาวน์โหลดชุดไฟล์คุณสมบัติสำเร็จรูป

เป็นไฟล์คุณสมบัติสำเร็จรูปจะได้รับการปรับแต่งค่าตัวแปรบางส่วนไว้แล้ว

```
cd /etc/freeradius/3.0

VER=2026-12-19b
BASE=https://github.com/prakai/eduroam-th-radius/releases/download/$VER
wget $BASE/$VER-freeradius-3-debian-eduroam.tar.gz
wget $BASE/SHA256SUMS -O SHA256SUMS

sha256sum -c SHA256SUMS
--------
2026-12-19b-freeradius-3-debian-eduroam.tar.gz: OK
2026-12-19b-freeradius-test-tool.tar.gz: OK
```

ผลต้องเป็น OK ทั้งสองไฟล์ ถ้าไม่ใช่ห้ามแตกไฟล์ ให้ดาวน์โหลดใหม่

### 2.6 แตกไฟล์คุณสมบัติสำเร็จรูป

แตกไฟล์คุณสมบัติสำเร็จรูป โดยไฟล์คุณสมบัติสำเร็จรูปมีหลายไฟล์ ได้รับการปรับแต่งค่าตัวแปรบางส่วนไว้แล้ว รวมถึงได้ตัดคำอธิบาย (comment) ออกไป เพื่อให้เนื้อหาในไฟล์มีความกระชับขึ้น

```
tar vxfz $VER-freeradius-3-debian-eduroam.tar.gz
```

รายการไฟล์คุณสมบัติสำเร็จรูปมีดังนี้

- การคัดกรองบัญชีผู้ใช้หรือ realm ที่ไม่ถูกต้อง
   - `eduroam-realm-checks.conf`
   - `eduroam-mon-checks.conf`
- การเก็บบันทึกการเข้าใช้งานลงฐานข้อมูล (ค่าปริยายไม่เปิด ดูหัวข้อ 8.2)
   - `eduroam-access.conf`
- ประกาศไซต์หรือการบริการของ freeradius สำหรับ eduroam แบบ Main realm หรือ Sub-realm
   - `sites-available/eduroam-main`
   - `sites-available/eduroam-sub`
   - `sites-available/eduroam-inner-tunnel`
   - `sites-available/eduroam-status`
- การเชื่อมต่อกับ radius เครื่องอื่น เช่น NRO, Main realm หรือ Sub-realm
   - `proxy-eduroam-main.conf`
   - `proxy-eduroam-sub.conf`
   - `clients-eduroam-main.conf`
   - `clients-eduroam-sub.conf`
- คุณสมบัติโมดูล EAP
   - `mods-available/eap-eduroam`
- การเก็บผลการค้นบัญชีไว้ชั่วคราว
   - `mods-available/cache-eduroam`
- บัญชีผู้ใช้แบบไฟล์
   - `mods-available/files-eduroam`
   - `mods-config/files-eduroam/accounting`
   - `mods-config/files-eduroam/pre-proxy`
   - `mods-config/files-eduroam/authorize`
- บัญชีผู้ใช้จาก LDAP server
   - `mods-available/ldap-eduroam`
- บัญชีผู้ใช้จาก MySQL server
   - `mods-available/sql-eduroam`
   - `mods-config/sql/main/mysql/queries-eduroam.conf`

### 2.7 เตรียมไฟล์ site.conf

ชุดคอนฟิกนี้มีไฟล์ที่ต้องใส่ค่าของสถาบันอยู่หลายไฟล์ และค่าเดียวกันต้องใส่ซ้ำในหลายไฟล์ เช่น ชื่อ realm ของสถาบัน หรือ shared secret ที่ใช้กับ eduroam-TH ถ้ากรอกด้วยมือทีละไฟล์ ความผิดพลาดที่พบบ่อยที่สุดคือกรอกไม่ครบทุกไฟล์ หรือกรอกครบแต่ค่าไม่ตรงกัน และความผิดพลาดแบบนี้ตรวจยาก เพราะ freeradius -XC จะยังบอกว่าคอนฟิกถูกต้อง มันตรวจได้แค่รูปแบบการเขียน ไม่ได้ตรวจว่าค่าตรงกันหรือไม่ ปัญหาจึงไปปรากฏตอนมีผู้ใช้งานจริง

ชุดคอนฟิกนี้จึงมีไฟล์ site.conf ไว้ให้กรอกค่าของสถาบันที่เดียว แล้วให้สคริปต์นำค่าไปเติมให้ครบทุกไฟล์ในหัวข้อถัดไป หัวข้อนี้ทำเพียงอย่างเดียวคือสร้างไฟล์ขึ้นมาแล้วกรอกค่า **ยังไม่ต้องรันสคริปต์**

```
cd /etc/freeradius/3.0

cp site.conf.example site.conf
chmod 600 site.conf
nano site.conf
```

**กรอกเฉพาะส่วนที่จำเป็นพื้นฐานก่อน** ไม่ต้องกรอกให้ครบทุกช่องในรอบเดียว ช่องที่เหลือกรอกเพิ่มทีหลังแล้วรันสคริปต์ซ้ำได้เสมอ ทุกช่องมีคำอธิบายกำกับไว้ในไฟล์แล้ว

**ค่าที่ต้องกรอกตอนนี้**

| ตัวตั้งค่า | คำอธิบาย |
|---|---|
| `ROLE` | บทบาทของเครื่อง ใช้ค่า `main` สำหรับ realm หลักของสถาบัน |
| `REALM` | realm ของสถาบัน เช่น `uxx.ac.th` ใช้ชื่อโดเมนของสถาบันที่จดทะเบียนกับ eduroam-TH ไว้ ไม่ใช่ชื่อเครื่อง |
| `ADDRESS_FAMILY` | หมายเลขไอพีที่ใช้ กรอก `ipv4` หรือ `ipv6` อย่างใดอย่างหนึ่ง |
| `CA_KEY_PASSWORD` และ `SERVER_KEY_PASSWORD` | รหัสกุญแจของ CA และของเซิร์ฟเวอร์ สร้างค่าได้ด้วย `openssl rand -hex 12` ค่าทั้งสองไม่ต้องเหมือนกัน |
| `ORG_NAME` `ORG_EMAIL` `COUNTRY` `STATE` `LOCALITY` `CA_CN` | ข้อมูลสถาบันที่จะปรากฏในใบรับรอง ใช้ชื่อสถาบันจริงและอีเมลที่ติดต่อได้ |
| `SERVER_CN` | ชื่อในใบรับรองเซิร์ฟเวอร์ เช่น `radius.uxx.ac.th` เว้นว่างไว้ได้ สคริปต์จะใช้ `radius.<REALM>` ให้เอง |
| `BACKEND` | แหล่งบัญชีผู้ใช้ ตั้งต้นเป็น `files` อยู่แล้ว **ใส่ได้มากกว่าหนึ่งแหล่งโดยคั่นด้วยจุลภาค** เช่น `files,sql` ดูหัวข้อ 8.4 ส่วน `nps` ใช้ร่วมกับแหล่งอื่นไม่ได้ ต้องอยู่ลำพัง ถ้ารู้แล้วว่าจะใช้แหล่งใดจะกรอกค่าของแหล่งนั้นไปพร้อมกันเลยก็ได้ หรือรอไปกรอกในบทที่ 5 ถึง 7 ก็ได้ |

**ค่าที่กรอกภายหลังได้**

| ตัวตั้งค่า | คำอธิบาย |
|---|---|
| `NRO_SECRET` | shared secret ที่ใช้กับ eduroam-TH กรอกตอนเชื่อมต่อกับ NRO ในหัวข้อ 4.1 เว้นว่างไว้สคริปต์จะขึ้นคำเตือนแต่ทำงานต่อจนเสร็จ ระหว่างนี้ทดสอบได้เฉพาะผู้ใช้ของสถาบันเอง |
| `STATUS_SECRET` | รหัสของ status server ระบบให้บริการได้ตามปกติโดยไม่ต้องมีค่านี้ กรอกเมื่อต้องการดูสถิติตามหัวข้อ 9.7 |
| `ACCESS_LOG` | การเก็บบันทึกการเข้าใช้งานลงฐานข้อมูล เว้นเป็น `none` ไว้ก่อน เปิดใช้ด้วยค่า `sql` ดูหัวข้อ 8.2 เมื่อต้องการ |
| `CREATE_CERTS` | ให้สคริปต์ออกใบรับรองหรือไม่ เว้นเป็น `yes` ไว้ ตั้งเป็น `no` เฉพาะเครื่องที่สองขึ้นไปของ realm เดียวกัน ดูหัวข้อ 8.1 |

**การเลือกใช้ IPv4 หรือ IPv6**

สถาบันเลือกใช้อย่างใดอย่างหนึ่ง และต้องเลือกให้ตรงกันทั้งสามไฟล์คือ sites-available/eduroam, proxy-eduroam.conf และ clients-eduroam.conf ถ้าใช้สคริปต์ ให้ตั้ง ADDRESS_FAMILY ใน site.conf เป็น ipv4 หรือ ipv6 ที่เดียว แล้วทั้งสามไฟล์จะตรงกันเอง

ห้ามใส่ ipv4addr และ ipv6addr ไว้ในบล็อก listen เดียวกัน เพราะจะได้ผลเพียงแบบเดียว โดยไม่มีคำเตือนและ freeradius -XC ก็ยังผ่าน ทำให้ดูเหมือนเปิดทั้งคู่ทั้งที่ไม่ใช่ ถ้าจำเป็นต้องใช้ทั้งสองแบบจริง ให้แยกเป็นบล็อก listen สองชุด

**รหัสของ status server**

ค่านี้ไม่เกี่ยวกับการให้บริการ eduroam **ระบบยืนยันตัวตนและโรมมิ่งทำงานได้ตามปกติโดยไม่ต้องมีค่านี้** ใช้เฉพาะเมื่อต้องการสอบถามสถิติการทำงานของเครื่องตัวเองตามหัวข้อ 9.7 ซึ่งรับคำขอเฉพาะที่ 127.0.0.1 เท่านั้น

ถ้ายังไม่ต้องการดูสถิติ เว้นว่างไว้ได้ แล้วค่อยกรอกภายหลังเมื่อต้องการ สร้างค่าได้ด้วย `openssl rand -hex 16` แต่ละเครื่องใช้ค่าต่างกันได้ ไม่ต้องสำเนาข้ามเครื่อง

**ไฟล์นี้มีความลับอยู่ข้างใน** site.conf เก็บ shared secret รหัสผ่านกุญแจ และรหัสผ่านฐานข้อมูล จึงต้องตั้งสิทธิ์เป็น 600 และห้ามนำขึ้น git, Google Drive หรือที่เก็บร่วม

site.conf เป็นไฟล์ของสถาบัน เมื่ออัปเกรดชุดคอนฟิกเป็นรุ่นใหม่ ไฟล์นี้จะไม่ถูกทับ จึงไม่ต้องกรอกค่าใหม่ทั้งหมดทุกครั้งที่อัปเกรด

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

### 2.8 สร้างไฟล์คุณสมบัติด้วย script-generate

เมื่อกรอก `site.conf` เรียบร้อยแล้ว ให้สคริปต์นำค่าที่กรอกไปเติมในไฟล์คุณสมบัติให้ทั้งหมด ไม่ต้องไล่แก้ทีละไฟล์

**ลองดูก่อนว่าจะเกิดอะไรขึ้น** ตัวเลือก `--dry-run` แสดงรายการไฟล์ที่จะถูกแก้พร้อมเหตุผล โดยยังไม่แตะไฟล์จริงแม้แต่ไฟล์เดียว แนะนำให้รันคำสั่งนี้ก่อนเสมอ โดยเฉพาะการรันครั้งแรกและการรันซ้ำหลังเปลี่ยนค่า

```
cd /etc/freeradius/3.0
./script-generate --dry-run
```

รายงานของการรันแบบนี้ใช้คำว่า `would write` และ `would link` แทน `write` และ `link` และปิดท้ายด้วยข้อความว่ายังไม่มีอะไรเปลี่ยน พร้อมคำสั่งที่ใช้รันจริง **ไม่มีหัวข้อ Next steps เพราะยังไม่ได้ทำอะไรเลย** ถ้าเห็นหัวข้อนั้นแปลว่ารันจริงไปแล้ว

ดูรายการแล้วเห็นว่าถูกต้อง จึงรันจริง

```
./script-generate
```

สคริปต์จะรายงานการทำงานเป็นขั้น ตั้งแต่ค่าที่อ่านได้จาก `site.conf` การตรวจว่ากรอกครบหรือไม่ ไปจนถึงรายชื่อไฟล์ที่เขียน ตัวอย่างผลลัพธ์ที่ย่อมาบางส่วน

```
eduroam configuration generator <version>

[1/7] Reading site.conf
      realm           uxx.ac.th, role main, ipv4
      accounts from   files
      access log      none
      certificate     XX University, server name radius.uxx.ac.th
      => SUCCESS

[2/7] Checking your values
      ok      REALM, ADDRESS_FAMILY, BACKEND
      ok      CA_KEY_PASSWORD, SERVER_KEY_PASSWORD   set
      warn    NRO_SECRET                             empty
      ...
      => SUCCESS       2 warnings

[3/7] Looking for edits made by hand
      ok      8 files                                safe to write
      => SUCCESS

[4/7] Writing configuration files
      write   proxy-eduroam.conf                     realm, NRO servers
      write   clients-eduroam.conf                   NRO secret
      ...
      write   radiusd.conf                           $INCLUDE, secrets
      write   dictionary                             password attributes
      write   proxy-local.conf                       your sub-realms
      ...
      => SUCCESS       13 written

[5/7] Enabling sites and modules
      unlink  sites-enabled/default                  replaced by eduroam
      unlink  sites-enabled/inner-tunnel             replaced by eduroam
      link    sites-enabled/eduroam                  main site
      link    sites-enabled/eduroam-inner-tunnel     user inside EAP
      skip    sites-enabled/eduroam-status           no STATUS_SECRET
      link    mods-enabled/eap-eduroam               EAP, certificate
      link    mods-enabled/files-eduroam             accounts in a file
      link    mods-enabled/cache-eduroam             account cache
      => SUCCESS       5 linked, 2 unlinked

[6/7] Creating certificates
      write   certs/ca.cnf                           name of your CA
      ...
      cert    certs/server.pem                       created
              name  radius.uxx.ac.th
              DNS   radius.uxx.ac.th
      => SUCCESS       4 written, 1 created

[7/7] Finished
      copies of replaced files: /root/freeradius-template-backup
      => SUCCESS

Summary
  [1/7] Reading site.conf               SUCCESS
  [2/7] Checking your values            SUCCESS      2 warnings
  [3/7] Looking for edits made by hand  SUCCESS
  [4/7] Writing configuration files     SUCCESS      13 written
  [5/7] Enabling sites and modules      SUCCESS      5 linked, 2 unlinked
  [6/7] Creating certificates           SUCCESS      4 written, 1 created
  [7/7] Finished                        SUCCESS

Next steps
  1. Set a test user in mods-config/files-eduroam/authorize, and
     remove it before going into service
  2. ./script-fix-permissions
  3. freeradius -XC     must end with  Configuration appears to be OK
```

**บรรทัดที่ควรอ่านที่สุดคือขั้นที่ 1** เพราะเป็นการทวนค่าที่สคริปต์อ่านได้จริงจาก `site.conf` กลับมาให้เห็น ข้อผิดพลาดที่พบบ่อยที่สุดคือกรอกผิดช่องแล้วไม่รู้ตัว การดูบรรทัดเหล่านี้ทำให้จับได้ทันทีก่อนไปต่อ

ความหมายของสถานะหน้าชื่อไฟล์

| สถานะ | หมายความว่า |
|---|---|
| `write` | เขียนไฟล์ใหม่จากค่าใน `site.conf` |
| `same` | เนื้อหาที่จะเขียนเหมือนของเดิม จึงไม่แตะไฟล์ |
| `keep` | ของเดิมที่สคริปต์ไม่ทับ เช่นไฟล์ของสถาบันและใบรับรองที่มีอยู่แล้ว |
| `link` | เปิดใช้ไซต์หรือโมดูลด้วยการทำ symlink |
| `unlink` | ยกเลิกไซต์ที่แพคเกจเปิดไว้ |
| `cert` | สร้างใบรับรอง |
| `edit` | ตรวจพบว่าไฟล์ถูกแก้ด้วยมือ สคริปต์จะไม่เขียนทับและจะหยุด |
| `skip` | ไม่เกี่ยวกับค่าที่เลือกไว้ จึงไม่ต้องทำ |
| `warn` | ค่านั้นควรแก้ก่อนเปิดใช้งานจริง แต่สคริปต์ทำงานต่อได้ |

ทุกขั้นจบด้วยสถานะของขั้นนั้น และแสดงรวมกันอีกครั้งในส่วน `Summary` ตอนท้าย

| สถานะของขั้น | หมายความว่า |
|---|---|
| `SUCCESS` | สำเร็จ |
| `UNCHANGED` | ไม่เปลี่ยนแปลง ทุกอย่างตรงกับ `site.conf` อยู่แล้ว พบเมื่อรันซ้ำ |
| `FAILED` | ไม่สำเร็จ สคริปต์หยุดที่ขั้นนั้นและบอกเหตุผล |
| `NOT RUN` | ยังไม่ได้ทำ เพราะขั้นก่อนหน้าไม่สำเร็จ |
| `WOULD CHANGE` | จะเปลี่ยนเมื่อรันจริง พบเฉพาะเมื่อใช้ `--dry-run` |

ถ้ามีจำนวน `warning` ต่อท้าย ให้อ่านคำเตือนนั้นก่อนไปต่อ โดยเฉพาะขั้นที่ 6 เพราะสคริปต์จะไม่ออกใบรับรองให้ถ้าชื่อสถาบันหรืออีเมลใน `site.conf` ยังเป็นค่าตัวอย่าง ให้แก้ค่าแล้วรันอีกครั้ง

ถ้าขึ้นสถานะ `edit` แปลว่ามีคนแก้ไฟล์นั้นด้วยมือหลังจากสคริปต์เขียนไปแล้ว สคริปต์จะหยุดเพื่อไม่ให้งานที่แก้ไว้หาย และแสดงบรรทัดที่ต่างจากค่าใน `site.conf` ตัวอย่างเช่น

```
  proxy-eduroam.conf
    line 107   in the file     ipaddr = 192.0.2.6
               site.conf says  ipaddr = 202.28.112.6
    line 109   in the file     secret = <hidden>
               site.conf says  secret = <hidden>
```

บรรทัด `in the file` คือค่าที่อยู่ในไฟล์ตอนนี้ ส่วน `site.conf says` คือค่าที่จะได้ถ้าเขียนทับ secret และรหัสผ่านจะแสดงเป็น `<hidden>` เสมอ ถ้าการแก้นั้นไม่ต้องการแล้วจึงสั่ง `./script-generate --force` เพื่อเขียนทับ ไฟล์เดิมจะถูกสำรองไว้ก่อน


**แก้ค่าแล้วรันซ้ำได้เสมอ** ถ้ากรอกผิดหรือต้องการเปลี่ยนค่าภายหลัง ให้แก้ที่ site.conf แล้วรันใหม่ ค่าใหม่จะไปถึงทุกไฟล์ครบเหมือนเดิม ไม่ต้องไล่แก้ทีละไฟล์และไม่ต้องกังวลว่าของเก่าจะค้าง ก่อนแก้ไฟล์ทุกครั้งสคริปต์จะสำรองของเดิมไว้ที่ /root/freeradius-template-backup/ ตามวันเวลาที่รัน และจะรันซ้ำอีกหลายครั้งในบทต่อ ๆ ไปเมื่อเปลี่ยนค่าใน site.conf

**ขั้นตอนนี้รวมการสำเนาไฟล์ต้นแบบไว้แล้ว** สคริปต์อ่านค่า `ROLE` แล้วเลือกไฟล์ชุด `-main` หรือ `-sub` มาสร้างเป็นไฟล์ใช้งานให้เอง พร้อมเติมค่าของสถาบันลงไปในคราวเดียว **จึงไม่มีขั้นตอนสำเนาไฟล์ด้วยมือแยกต่างหาก และไม่ต้องทำซ้ำอีก**

| ไฟล์ต้นแบบ | กลายเป็นไฟล์ใช้งาน |
|---|---|
| `proxy-eduroam-main.conf` หรือ `-sub` | `proxy-eduroam.conf` |
| `clients-eduroam-main.conf` หรือ `-sub` | `clients-eduroam.conf` |
| `sites-available/eduroam-main` หรือ `-sub` | `sites-available/eduroam` |

**ไฟล์ของสถาบันสามไฟล์** คือ `proxy-local.conf` · `clients-local.conf` และ `mods-config/files-eduroam/authorize` สคริปต์สร้างให้เมื่อยังไม่มี แล้วไม่เขียนทับอีกเลย จึงแก้ไขได้ตามต้องการและจะไม่หายเมื่อรันสคริปต์ซ้ำหรืออัปเกรดชุดคอนฟิก

**ขั้นตอนนี้รวมการเปิดใช้ไซต์กับโมดูล และการสร้างใบรับรองไว้แล้วด้วย** สคริปต์ยกเลิกไซต์ของแพคเกจ ทำ symlink ของไซต์และโมดูลตามค่าใน `site.conf` แล้วออกใบรับรองให้ถ้ายังไม่มี ผลของสามเรื่องนี้พาดูในหัวข้อ 2.10, 3.2 และ 3.3 ซึ่งเป็นการตรวจผล ไม่ใช่ขั้นตอนที่ต้องทำซ้ำ

**สิ่งที่สคริปต์ไม่ได้ทำให้** มีสี่อย่าง คือการติดตั้งแพคเกจ การนำใบรับรองของ CA ที่ออกให้ LDAP server มาวางไว้ที่ `certs/ldap-ca.pem` การสำเนาไดเร็กทอรี่ `certs` ข้ามเครื่องตามหัวข้อ 8.1 และการลงทะเบียนเครื่องเป็นไคลเอนต์บน NPS ทั้งสี่อย่างเป็นงานที่สคริปต์บนเครื่องเดียวทำแทนไม่ได้ หรือเป็นไฟล์ที่สคริปต์ไม่มีทางรู้ที่มา

ส่วนการสลับแหล่งบัญชีผู้ใช้ระหว่างไฟล์ LDAP, MySQL และ Microsoft NPS สคริปต์ปรับไฟล์คุณสมบัติให้ตามค่า `BACKEND` และสลับกลับได้ด้วยวิธีเดียวกัน

ชุดสคริปต์ในไดเร็กทอรี่คอนฟิกเรียกใช้ได้โดยตรงโดยไม่ต้องนำหน้าด้วย python3 หรือ bash หากเครื่องใดเมานต์ /etc ด้วยตัวเลือก noexec จนเรียก ./script-generate ไม่ได้ ให้ใช้ python3 script-generate แทน ซึ่งทำงานได้เหมือนกัน

> **หมายเหตุ** เนื้อหาในไฟล์ที่สคริปต์เขียนให้ จะพาเปิดดูทีละไฟล์ในหัวข้อ 3.6 และ 4.4 ซึ่งเป็นการเปิดเพื่อ **ตรวจสอบผลของสคริปต์** ว่าค่าที่เติมมาตรงกับของสถาบันจริง ไม่ต้องกรอกค่าที่สคริปต์เติมมาแล้วซ้ำอีก
>
> ถ้าไม่ได้ใช้สคริปต์ สองหัวข้อนั้นคือจุดที่ต้องกรอกค่าของสถาบันเองทีละไฟล์
>
> สิ่งที่แก้ด้วยมือไว้จะไม่หายเมื่อรัน ./script-generate อีกครั้ง

*เนื้อหาย่อหน้าต่อไปนี้และคำสั่งถัดจากนั้น สำหรับผู้ที่เลือกไม่ใช้สคริปต์เท่านั้น ผู้ที่รันสคริปต์ตามข้างบนแล้วให้ข้ามไปหัวข้อถัดไปได้เลย*

หากต้องการกรอกเองทุกไฟล์โดยไม่ใช้สคริปต์ ให้สำเนาไฟล์ต้นแบบด้วยคำสั่งต่อไปนี้ แก้ `radiusd.conf` และ `dictionary` ตามตัวอย่างในหัวข้อ 2.9 และกรอกค่าตามหัวข้อ 3.6 และ 4.4 แต่ **ห้ามใช้สองวิธีสลับกันบนเครื่องเดียวกัน**

>! **ห้ามรันคำสั่งข้างล่างนี้ ถ้ารัน ./script-generate ไปแล้ว**
>!
>! สคริปต์สำเนาและเติมค่าให้เรียบร้อยแล้ว การสำเนาซ้ำจะทับไฟล์ที่เติมค่าแล้วด้วยไฟล์ต้นแบบเปล่า ทำให้ realm และ shared secret ที่กรอกไว้หายไปทั้งหมด
>!
>! อาการนี้ตรวจจับยาก เพราะ freeradius -XC จะยังบอกว่าคอนฟิกถูกต้อง มันตรวจแค่รูปแบบการเขียน ไม่ได้ตรวจว่ามีค่าของสถาบันอยู่หรือไม่ ปัญหาจึงไปปรากฏตอนมีผู้ใช้งานจริง
>!
>! ถ้าเผลอรันไปแล้ว แก้ได้โดยรัน ./script-generate อีกครั้ง ค่าทั้งหมดจะถูกเติมกลับจาก site.conf

```norun
cp proxy-eduroam-main.conf  proxy-eduroam.conf
cp clients-eduroam-main.conf  clients-eduroam.conf
cp sites-available/eduroam-main  sites-available/eduroam

cp -n template-pristine/proxy-local.conf  .
cp -n template-pristine/clients-local.conf  .
cp -n template-pristine/mods-config/files-eduroam/authorize  mods-config/files-eduroam/
```

จากนั้นยกเลิกไซต์ของแพคเกจ แล้วเปิดใช้ไซต์และโมดูลของ eduroam

```norun
rm sites-enabled/default sites-enabled/inner-tunnel

ln -s ../sites-available/eduroam  sites-enabled/
ln -s ../sites-available/eduroam-inner-tunnel  sites-enabled/
ln -s ../mods-available/eap-eduroam  mods-enabled/
ln -s ../mods-available/files-eduroam  mods-enabled/
ln -s ../mods-available/cache-eduroam  mods-enabled/
```

เมื่อใช้ LDAP หรือ MySQL ให้ทำลิงก์ของ `ldap-eduroam` หรือ `sql-eduroam` ใน `mods-enabled` เพิ่มด้วยวิธีเดียวกัน หลังติดตั้งแพคเกจของโมดูลนั้นแล้ว ส่วนใบรับรองให้สร้างเองตามท้ายหัวข้อ 2.10.1

### 2.9 ผลของสคริปต์ในไฟล์ radiusd.conf

ไฟล์นี้แยกมาเป็นหัวข้อของตัวเอง เพราะเป็นไฟล์ของแพคเกจ freeradius ไม่ใช่ไฟล์ของชุดคอนฟิก การดูแลจึงต่างจากไฟล์อื่น

สคริปต์เพิ่มบรรทัด `$INCLUDE` ให้สองจุด จุดหนึ่งในส่วนพร็อกซีและอีกจุดหนึ่งในส่วนไคลเอนต์ และเปิดใช้ `suppress_secrets` ในส่วน `log` เปิดดูว่าตรงตามนี้

```
nano radiusd.conf
--------
log {
...
	suppress_secrets = yes
}

...

# PROXY CONFIGURATION
#
proxy_requests  = yes
$INCLUDE proxy.conf
#  eduroam
$INCLUDE proxy-eduroam.conf

...

# CLIENTS CONFIGURATION
#
$INCLUDE clients.conf
#  eduroam
$INCLUDE clients-eduroam.conf
```

สองบรรทัด `$INCLUDE` คือสิ่งที่ทำให้ freeradius อ่านไฟล์คุณสมบัติของ eduroam ถ้าขาดไป เดมอนจะเริ่มทำงานได้ตามปกติและ `freeradius -XC` ก็ผ่าน แต่จะไม่รู้จัก realm และไม่รู้จักไคลเอนต์ของ eduroam เลย

`suppress_secrets` ทำให้ `freeradius -X` ไม่แสดงรหัสผ่านของผู้ใช้ โดยต้องใช้คู่กับสามบรรทัดแรกที่สคริปต์เพิ่มท้ายไฟล์ `dictionary` ส่วนบรรทัดสุดท้ายโหลดแอตทริบิวต์ที่นโยบายของชุดคอนฟิกประกาศไว้ในไฟล์ `dictionary-eduroam` ดังนี้

```
nano dictionary
--------
ATTRIBUTE  NT-Password           1058  octets  secret
ATTRIBUTE  Cleartext-Password    1100  string  secret
ATTRIBUTE  Password-With-Header  1101  string  secret

$INCLUDE dictionary-eduroam
```

ถ้าขาดบรรทัด `$INCLUDE dictionary-eduroam` freeradius จะไม่เริ่มทำงาน เพราะนโยบายอ้างแอตทริบิวต์ที่ไม่รู้จัก ผู้ที่กรอกคอนฟิกเองโดยไม่ใช้สคริปต์ต้องเพิ่มบรรทัดนี้เอง

สคริปต์แก้เฉพาะบรรทัดเหล่านี้ ไม่ได้นำไฟล์จากที่อื่นมาทับ เพราะ `radiusd.conf` ของ freeradius 3.2 มีส่วน security ที่ป้องกันช่องโหว่ Blast-RADIUS ซึ่งต้องคงไว้

> **ข้อควรรู้** `radiusd.conf` เป็นไฟล์คอนฟิกของแพคเกจ เมื่ออัพเกรดแพคเกจ freeradius ในอนาคต `apt` จะถามว่าจะเก็บไฟล์ที่แก้ไว้หรือใช้ของใหม่ ให้ตอบว่าเก็บของเดิม แล้วรัน `./script-generate` อีกครั้งเพื่อให้แน่ใจว่าบรรทัดเหล่านั้นยังอยู่ ไฟล์ `dictionary` ก็ทำแบบเดียวกัน

### 2.10 สร้างไฟล์ Certificate

**ขั้นตอนนี้สคริปต์ทำให้แล้วตั้งแต่หัวข้อ 2.8 ไม่ต้องรัน `bash bootstrap` ซ้ำอีก** สคริปต์เติมค่าของสถาบันลงในไฟล์ `.cnf` ทั้งสาม ใส่ `subjectAltName` ใน `xpextensions` ใส่รหัสกุญแจลงใน `mods-available/eap-eduroam` ให้ตรงกับ `server.cnf` แล้วจึงเรียก `bootstrap` ออกใบรับรองให้ในคราวเดียว

**ถ้ามีใบรับรองอยู่แล้ว สคริปต์จะไม่แตะของเดิม** จึงรันซ้ำได้โดยใบรับรองไม่เปลี่ยน ข้อนี้สำคัญเพราะการออกใบใหม่ทำให้อุปกรณ์ของผู้ใช้ที่เคยยอมรับใบเดิมไว้ต้องยืนยันใหม่ทั้งหมด

>! **กรณีมีหลายเครื่อง ต้องสำเนาไดเร็กทอรี่ `certs` มาก่อนรันสคริปต์**
>!
>! ทุกเครื่องของ realm เดียวกันต้องใช้ใบรับรองใบเดียวกันและกุญแจเดียวกัน ถ้ารันสคริปต์บนเครื่องที่สองก่อนสำเนา `certs` มา เครื่องนั้นจะได้ CA คนละใบ
>!
>! อาการที่ตามมาคือผู้ใช้บางคนเชื่อมต่อไม่ได้เป็นบางครั้ง เฉพาะตอนที่คำขอไปตกที่เครื่องนั้น ซึ่งหาสาเหตุยากมากเพราะคอนฟิกทุกอย่างดูถูกต้อง
>!
>! ขั้นตอนที่ถูกต้องอยู่ในหัวข้อ 8.1 และตั้ง `CREATE_CERTS=no` ใน `site.conf` ของเครื่องที่สองขึ้นไปไว้อีกชั้นหนึ่ง

ตรวจว่าใบรับรองเซิร์ฟเวอร์มีชื่อถูกต้องทั้ง CN และ subjectAltName

```
openssl x509 -in /etc/freeradius/3.0/certs/server.pem -noout -subject -ext subjectAltName
--------
subject=C=TH, ST=Bangkok, O=XX University, CN=radius.uxx.ac.th, emailAddress=eduroam@uxx.ac.th
X509v3 Subject Alternative Name:
    DNS:radius.uxx.ac.th
```

ชื่อของใบรับรองเซิร์ฟเวอร์ต้องเป็นชื่อแบบโดเมน เช่น `radius.<realm>` ไม่ใช่คำบรรยายและไม่ใช่ที่อยู่ไอพี เพราะอุปกรณ์ของผู้ใช้ตรวจเซิร์ฟเวอร์ด้วยชื่อนี้ (ช่อง Domain ของ Android) ชื่อนี้ไม่จำเป็นต้องมีอยู่จริงใน DNS และทุกเครื่องของ realm ใช้ชื่อเดียวกันเพราะใช้ใบรับรองใบเดียวกัน ตั้งได้ที่ `SERVER_CN` ใน `site.conf` หรือเว้นว่างไว้เพื่อใช้ `radius.<REALM>`

#### 2.10.1 สิ่งที่ต้องตรวจสอบและทบทวน หรือหากต้องการปรับแต่งด้วยตนเอง

เปิดดูไฟล์ที่สคริปต์เขียนให้ เพื่อตรวจว่าค่าตรงกับของสถาบันจริง ไม่ต้องกรอกค่าที่สคริปต์เติมมาแล้วซ้ำอีก

ไฟล์ `ca.cnf` ข้อมูลของ CA ผู้ออกใบรับรอง

```
nano /etc/freeradius/3.0/certs/ca.cnf
--------
[ CA_default ]
...
default_days        = 3650
...

[ req ]
input_password      = <CA-KEY-PASSWORD>
output_password     = <CA-KEY-PASSWORD>

[certificate_authority]
countryName         = TH
stateOrProvinceName = Bangkok
localityName        = -
organizationName    = XX University
emailAddress        = eduroam@uxx.ac.th
commonName          = "UXX Wi-Fi Certificate Authority"
```

ไฟล์ `server.cnf` ข้อมูลของใบรับรองเซิร์ฟเวอร์ ซึ่งเป็นใบที่อุปกรณ์ของผู้ใช้เห็น

```
nano server.cnf
--------
[ req ]
input_password      = <KEY-PASSWORD>
output_password     = <KEY-PASSWORD>

[server]
countryName         = TH
stateOrProvinceName = Bangkok
localityName        = -
organizationName    = XX University
emailAddress        = eduroam@uxx.ac.th
commonName          = radius.uxx.ac.th
```

ชื่อเดียวกันนี้ต้องอยู่ใน `subjectAltName` ของไฟล์ `xpextensions` ด้วย

```
nano xpextensions
--------
[ xpserver_ext]
...
subjectAltName = DNS:radius.uxx.ac.th
```

ไฟล์ `client.cnf` ใช้ออกใบรับรองฝั่งไคลเอนต์ ซึ่งการติดตั้งแบบนี้ไม่ได้ใช้ แต่ `bootstrap` อ่านไฟล์นี้ด้วยจึงต้องมีค่าที่ถูกต้อง

```
nano client.cnf
--------
[client]
countryName         = TH
stateOrProvinceName = Bangkok
localityName        = -
organizationName    = XX University
emailAddress        = eduroam@uxx.ac.th
commonName          = eduroam@uxx.ac.th
```

รหัสกุญแจเซิร์ฟเวอร์ใน `certs/server.cnf` และ `mods-available/eap-eduroam` ต้องตรงกัน ไม่เช่นนั้น freeradius จะเปิดกุญแจไม่ได้ สคริปต์ใส่ค่าเดียวกันจาก `SERVER_KEY_PASSWORD` ให้ทั้งสองที่แล้ว

สามเรื่องต่อไปนี้คือกับดักที่พบบ่อยเมื่อแก้ไฟล์เหล่านี้ด้วยมือ

**ห้ามแก้ `countryName = match` ในส่วน `[policy_match]`** ถ้าเผลอแก้เป็น `TH` ด้วยคำสั่ง `sed` ที่กวาดทั้งไฟล์ `bootstrap` จะล้มด้วยข้อความ `TH:invalid type in 'policy' configuration` สคริปต์แก้เฉพาะส่วน DN จึงไม่มีปัญหานี้

**ไม่ต้องแก้ส่วน `[alt_names]` ใน `server.cnf`** ส่วนนั้นไม่ถูกนำไปใช้ เพราะบรรทัด `req_extensions = v3_req` ถูกปิดไว้ และถ้าเปิด `bootstrap` จะล้มด้วยข้อความ `no issuer certificate` จาก `authorityKeyIdentifier` ในส่วน `v3_req` ค่า `subjectAltName` ที่ไปถึงใบรับรองจริงคือค่าใน `xpextensions`

**ไม่ต้องลบไฟล์และไม่ต้องคัดลอกไฟล์จาก `/usr/share/doc`** เพราะแพคเกจของ Debian ติดตั้งไฟล์ชุดนี้ไว้ในไดเร็กทอรี่ `certs` แล้ว และไม่ต้องแก้ `Makefile`

ถ้าต้องการออกใบรับรองเองโดยไม่ใช้สคริปต์ ให้แก้สามไฟล์ข้างบนให้ครบ สร้างรหัสกุญแจด้วย `openssl rand -hex 12` แล้วจึงรัน

```norun
cd /etc/freeradius/3.0/certs
bash bootstrap
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

### 2.11 ปรับสิทธิ์ของไฟล์ และตรวจคอนฟิก

```
cd /etc/freeradius/3.0

./script-fix-permissions
--------
Setting owner and permissions on /etc/freeradius/3.0
[1/5] owner  root:freerad   everything           SUCCESS    81 changed
[2/5] 2750   root writes    directories          SUCCESS    65 changed
[3/5] 640    freerad reads  configuration files  SUCCESS    282 changed
[4/5] 600    root only      site.conf            UNCHANGED
[5/5] 600    root only      private keys         SUCCESS    7 changed

Next step:  freeradius -XC

freeradius -XC
--------
Configuration appears to be OK
```

`SUCCESS` คือแก้ให้แล้วตามจำนวนที่แสดง `UNCHANGED` คือถูกต้องอยู่แล้ว และ `FAILED` คือตั้งค่าไม่สำเร็จ มักเกิดจากไม่ได้รันด้วย root จำนวนที่เห็นจริงต่างจากตัวอย่างได้

**รันซ้ำได้เสมอและควรรันบ่อย ๆ** สคริปต์นี้ไม่แก้เนื้อหาของไฟล์ใด ๆ ตั้งเจ้าของและสิทธิ์อย่างเดียว จึงรันกี่ครั้งก็ได้โดยไม่มีผลข้างเคียง ถ้าไม่แน่ใจว่าสิทธิ์ถูกต้องหรือไม่ ให้รันไว้ก่อน

จังหวะที่ต้องรันเป็นอย่างน้อย

| เมื่อ | เหตุผล |
|---|---|
| หลังรัน `./script-generate` ทุกครั้ง | ไฟล์ที่สคริปต์เขียนขึ้นใหม่ยังไม่มีสิทธิ์ที่ถูกต้อง |
| หลังสร้างหรือต่ออายุใบรับรอง | ไฟล์กุญแจที่เกิดใหม่ต้องเป็น 600 |
| หลังแก้ไฟล์คุณสมบัติด้วยมือ หรือสำเนาไฟล์มาจากที่อื่น | โดยเฉพาะไฟล์ที่สำเนาข้ามเครื่องมา ซึ่งมีเจ้าของและสิทธิ์ของเครื่องต้นทางติดมาด้วย |
| หลังอัพเกรดชุดคอนฟิก | ไฟล์ที่แตกจาก `.tar.gz` มีสิทธิ์ตามที่บีบอัดไว้ |

อาการที่พบเมื่อลืมรันคือ freeradius เริ่มบริการไม่ได้ และขึ้นข้อความ `rlm_eap_tls: Failed initializing SSL context`

สคริปต์นี้ตั้งเจ้าของเป็น root กลุ่มเป็น freerad ไดเร็กทอรี่เป็น 2750 ไฟล์เป็น 640 และบังคับ site.conf เป็น 600

เหตุที่ไม่ใช้ chown -Rh freerad:freerad แบบคู่มือฉบับก่อน เพราะคำสั่งนั้นทำให้ไฟล์เป็นของผู้ใช้ freerad ซึ่งเป็นผู้ใช้ที่ตัวเดมอนลดสิทธิ์ลงไปรัน เท่ากับเดมอนแก้คอนฟิกและกุญแจของตัวเองได้ และเพราะ chown ไม่เปลี่ยนสิทธิ์ ไฟล์จึงยังเป็น 644 คือผู้ใช้ทุกคนบนเครื่องอ่าน shared secret รหัสผ่านกุญแจ และรหัสผ่านฐานข้อมูลได้ เดมอนต้องการเพียงสิทธิ์อ่านไฟล์ในไดเร็กทอรี่นี้ ส่วนที่เดมอนต้องเขียนคือ /var/log/freeradius และ /var/run/freeradius ซึ่งอยู่นอกไดเร็กทอรี่คอนฟิก


## 3. ติดตั้งให้ใช้งานกับบัญชีผู้ใช้แบบไฟล์

### 3.1 ทบทวนค่าใน site.conf สำหรับบัญชีผู้ใช้แบบไฟล์

ชุดคอนฟิกตั้งต้นมาด้วย `BACKEND=files` อยู่แล้ว จึงไม่ต้องแก้อะไรถ้าจะใช้บัญชีผู้ใช้แบบไฟล์ ขั้นตอนนี้เป็นการทบทวนว่าค่าที่กรอกไว้ในหัวข้อ 2.7 ถูกต้อง ก่อนจะตรวจไซต์และโมดูลที่สคริปต์เปิดใช้ให้ในหัวข้อถัดไป

```
grep -E "^(ROLE|REALM|ADDRESS_FAMILY|BACKEND)=" site.conf
--------
ROLE=main
REALM=uxx.ac.th
ADDRESS_FAMILY=ipv4
BACKEND=files
```

บัญชีผู้ใช้แบบไฟล์ใช้สำหรับการติดตั้งและการทดสอบเท่านั้น ไม่เหมาะกับการใช้งานจริงที่มีผู้ใช้จำนวนมาก เมื่อระบบทำงานได้ครบแล้วจึงค่อยเปลี่ยนไปใช้แหล่งบัญชีจากระบบภายนอกตามบทที่ 5 ถึง 7

การเปลี่ยนแหล่งบัญชีในภายหลังทำได้โดยแก้ค่า `BACKEND` แล้วรันสคริปต์ซ้ำ ไม่ต้องติดตั้งใหม่

### 3.2 ไซต์ที่สคริปต์เปิดใช้ให้

**ขั้นตอนนี้สคริปต์ทำให้แล้วตั้งแต่หัวข้อ 2.8 ไม่ต้องทำซ้ำอีก** สคริปต์ยกเลิกไซต์ของแพคเกจและเปิดใช้ไซต์ของ eduroam ให้เอง ตามค่าใน `site.conf`

| ไซต์ใน `sites-enabled` | สคริปต์ทำอะไร |
|---|---|
| `default` | ยกเลิก เพราะไซต์นี้รับคำขอทุกรูปแบบ และจะทับการทำงานของไซต์ eduroam |
| `inner-tunnel` | ยกเลิก ไซต์ของ eduroam ใช้ `eduroam-inner-tunnel` แทน |
| `eduroam` | เปิดใช้ ไซต์หลักที่รับคำขอจากอุปกรณ์เครือข่ายและจาก NRO |
| `eduroam-inner-tunnel` | เปิดใช้ ไซต์ที่ตรวจบัญชีผู้ใช้ภายในอุโมงค์ TLS |
| `eduroam-status` | เปิดใช้ **เฉพาะเมื่อกรอก `STATUS_SECRET` ไว้** ถ้าเว้นว่างก็ไม่เปิด และระบบยังให้บริการได้ตามปกติ |

ตรวจผลได้ด้วยคำสั่งนี้

```
ls -l /etc/freeradius/3.0/sites-enabled
--------
eduroam -> ../sites-available/eduroam
eduroam-inner-tunnel -> ../sites-available/eduroam-inner-tunnel
```

ถ้ายังเห็น `default` หรือ `inner-tunnel` อยู่ แปลว่าไฟล์นั้นไม่ใช่ลิงก์ที่แพคเกจวางไว้ สคริปต์จึงไม่ลบให้และขึ้นคำเตือนไว้แทน ให้ตรวจก่อนว่าเป็นของที่ตั้งใจวางไว้เองหรือไม่ ถ้าไม่ใช่จึงลบด้วยมือ

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

### 3.3 โมดูลที่สคริปต์เปิดใช้ให้

**ขั้นตอนนี้สคริปต์ทำให้แล้วเช่นกัน** สคริปต์เลือกเปิดใช้โมดูลตามค่า `BACKEND` ที่กรอกไว้

| โมดูลใน `mods-enabled` | เปิดใช้เมื่อ |
|---|---|
| `eap-eduroam` | ทุกกรณี เป็นโมดูลที่ทำ EAP และถือใบรับรองของเซิร์ฟเวอร์ |
| `files-eduroam` | เมื่อ `BACKEND` มี `files` ซึ่งเป็นค่าตั้งต้น **ถ้าลบลิงก์นี้ขณะที่ `BACKEND` ยังมี `files` freeradius จะเริ่มบริการไม่ได้** |
| `cache-eduroam` | ทุกกรณี `eduroam-inner-tunnel` ใช้เก็บผลการค้นบัญชีไว้ 10 วินาที เพื่อให้ค้นครั้งเดียวต่อการล็อกอิน **ถ้าลบลิงก์นี้ freeradius จะเริ่มบริการไม่ได้** |
| `ldap-eduroam` | `BACKEND` มี `ldap` อยู่ด้วย ดูบทที่ 5 |
| `sql-eduroam` | `BACKEND` มี `sql` อยู่ด้วย หรือเปิดการเก็บบันทึกการเข้าใช้งานตามหัวข้อ 8.2 |

ตรวจผลได้ด้วยคำสั่งนี้

```
ls -l /etc/freeradius/3.0/mods-enabled
--------
cache-eduroam -> ../mods-available/cache-eduroam
eap-eduroam -> ../mods-available/eap-eduroam
files-eduroam -> ../mods-available/files-eduroam
```

เมื่อเปลี่ยน `BACKEND` ในภายหลัง สคริปต์จะเปิดโมดูลของแหล่งใหม่ให้ แต่**ไม่ลบลิงก์ของโมดูลเดิม** เพราะการลบเป็นการตัดสินใจของผู้ดูแล โมดูลที่โหลดไว้เฉย ๆ โดยไม่มีใครเรียกใช้ไม่ทำให้ทำงานผิด สคริปต์จะขึ้นคำเตือนพร้อมคำสั่งที่ใช้เอาออกไว้ให้

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

### 3.4 ทดสอบการทำงานแบบพื้นฐาน

บัญชีผู้ใช้สำหรับการทดสอบอยู่ในไฟล์ `mods-config/files-eduroam/authorize` ซึ่งเป็นไฟล์ของสถาบัน สคริปต์สร้างให้ครั้งแรกแล้วไม่เขียนทับอีก

```
nano mods-config/files-eduroam/authorize
--------
eduroam	Cleartext-Password := "TESTING-PASSWORD"
```

หน้าจอที่  1

```
systemctl stop freeradius.service
freeradius -X
--------
(stop debugging with CTRL+C)
```

หน้าจอที่ 2

```
cd /etc/freeradius/3.0/tool
```

```
./rad_eap_test -H 127.0.0.1 -P 1812 -S testing123 \
-u 'eduroam@uxx.ac.th' \
-A 'anonymous@uxx.ac.th' \
-p 'TESTING-PASSWORD' \
-v -m IEEE8021X \
-s eduroam -e PEAP -2 MSCHAPV2
--------
access-accept; 0
RADIUS message: code=2 (Access-Accept) identifier=8 length=187
   Attribute 27 (Session-Timeout) length=6
  	Value: 600
   Attribute 1 (User-Name) length=21
  	Value: 'eduroam@uxx.ac.th'
   Attribute 79 (EAP-Message) length=6
  	Value: 03080004
   Attribute 80 (Message-Authenticator) length=18
  	Value: 6668fe5c30e59946dc91ad7200c0a810
```

ตัวเลือก -A กำหนด outer identity เป็น anonymous@uxx.ac.th ถ้าไม่ใส่ ใน freeradius -X จะเห็นข้อความ WARNING: Outer and inner identities are the same. User privacy is compromised. ซึ่งไม่ใช่ข้อผิดพลาด แต่แสดงว่าชื่อจริงของผู้ใช้ถูกส่งผ่านทุกเครื่องระหว่างทางโดยไม่เข้ารหัส ควรแนะนำผู้ใช้ให้ตั้ง outer identity เป็น anonymous@<realm>

### 3.5 ลงทะเบียนอุปกรณ์เครือข่ายของสถาบัน

เพิ่ม IP address หรือเครือข่ายของ Anonymous Access Point

อุปกรณ์เครือข่ายของสถาบันให้ใส่ใน clients-local.conf ซึ่งเป็นไฟล์ของสถาบัน การอัปเกรดชุดคอนฟิกรุ่นถัดไปจะไม่ทับไฟล์นี้ ไฟล์นี้ถูก include จาก clients-eduroam.conf อยู่แล้ว จึงไม่ต้องแก้ radiusd.conf เพิ่ม และห้ามลบไฟล์นี้แม้ยังไม่มีรายการ

ห้ามใส่อุปกรณ์ของสถาบันไว้ใน clients-eduroam.conf เพราะไฟล์นั้นเป็นของชุดคอนฟิกและจะถูกทับเมื่ออัปเกรด

สองข้อที่พลาดกันบ่อย ข้อแรก ที่อยู่ที่ต้องใส่คือที่อยู่ต้นทางที่อุปกรณ์ใช้ส่งคำขอ RADIUS ออกมา ซึ่งอาจไม่ใช่ที่อยู่ของ SSID หรือของ management interface ถ้าไม่แน่ใจให้ดูจาก freeradius -X ว่าคำขอมาจากที่อยู่ใด ข้อสอง ถ้าลืมลงทะเบียน จะเห็นข้อความ Ignoring request from unknown client ใน freeradius -X ซึ่งไม่ใช่การปฏิเสธ แต่เป็นการไม่ตอบเลย

```
cd /etc/freeradius/3.0
```

```
nano clients-local.conf
--------
client <ip_or_network_of_access_point_or_wlc> {
	secret = testing123
shortname  = my_access_point
}
```

```
client 172.16.11.8 {
	secret = secret_for_172_16_11_8
	shortname  = ap_172_16_11_8
}
```

```
client 192.168.0.0/24 {
	secret = secret_for_net_192_168_0_0_24
	shortname  = ap_in_net_192_168_0_0_24
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

**การตั้งค่าอุปกรณ์ Wireless Controller**


ขั้นตอนการตั้งค่าฝั่งอุปกรณ์แยกเป็นคู่มืออีกเล่มหนึ่ง เพราะต่างกันไปตามยี่ห้อและรุ่น และผู้ติดตั้งแต่ละแห่งใช้เพียงยี่ห้อที่ตนมี

> **เล่มแยก** ขั้นตอนของ Cisco และ Aruba Wireless Controller อยู่ในคู่มือการตั้งค่า Wireless Controller ร่วมกับ RADIUS Server สำหรับบริการ eduroam

สิ่งที่ต้องทำที่ฝั่ง RADIUS server ก่อนไปตั้งค่าอุปกรณ์ คือลงทะเบียนอุปกรณ์ในไฟล์ clients-local.conf ตามหัวข้อนี้ แล้วจดค่าสามอย่างไว้ใช้ที่ฝั่งอุปกรณ์ คือหมายเลขไอพีของ RADIUS server · shared secret ที่ตั้งไว้ · และพอร์ต 1812 กับ 1813


### 3.6 สิ่งที่ต้องตรวจสอบและทบทวน หรือหากต้องการปรับแต่งด้วยตนเอง

ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano proxy-eduroam.conf
--------
#
#  Realm of UXX.AC.TH at local service
#
realm uxx.ac.th {
        auth_pool = localhost
        nostrip
}
```

```
#
#  All sub-realm of UXX.AC.TH
#
realm ~.uxx.ac.th {
        virtual_server = auth-reject
        nostrip
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

**แก้ไขไฟล์ sites-available/eduroam**


ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano sites-available/eduroam
--------
authorize {
	...
	#
	# Change realm to be LOCAL for local user or others to NRO
	if (&Realm && &Realm == "uxx.ac.th") {		# [SITE]
		#
		# If user database is on local (file, LDAP, MySQL),
		# uncomment this block
		#
		update control {
			Proxy-To-Realm := LOCAL
		}
		#
		# - OR -
		# If user database is on NPS, uncomment this block
		#
		#update control {
		#	Proxy-To-Realm := "nps.uxx.ac.th"	# [SITE]
		#}
	}
	...
}
```

```
...

pre-proxy {
	...
	# Update Operator-Name to IdP
	if (!Operator-Name) {
		update proxy-request {
			Operator-Name := "1uxx.ac.th"	# [SITE]
		}
	}
	...
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

### 3.7 ทางเลือกของแหล่งบัญชีผู้ใช้

บทที่ 5 ถึง 7 เป็นทางเลือก เลือกแหล่งบัญชีที่ตรงกับสถาบัน ความต่างของแต่ละแบบสรุปได้ดังนี้ ช่อง sites-available และ mods-enabled สคริปต์ทำให้ทั้งหมดตามค่า `BACKEND` แล้ว **ผู้ติดตั้งทำเฉพาะช่องแพคเกจ**

**แหล่งบัญชีที่ค้นในเครื่องนี้** เรียงตามลำดับที่ระบบค้นจริง

| ค่าใน `BACKEND` | แหล่งบัญชี | sites-available/eduroam-inner-tunnel | mods-enabled | แพคเกจ |
| --- | --- | --- | --- | --- |
| `files` (ตั้งต้น) | ไฟล์ในเครื่องนี้ | เปิดบล็อก files-eduroam | files-eduroam | - |
| `sql` | MySQL หรือ MariaDB | เปิดบล็อก sql-eduroam | sql-eduroam | freeradius-mysql |
| `ldap` | LDAP server | เปิดบล็อก ldap-eduroam | ldap-eduroam | freeradius-ldap |

ทั้งสามแหล่งใช้ `Proxy-To-Realm := LOCAL` ใน `sites-available/eduroam` เหมือนกัน และรองรับ PEAP/MSCHAPv2, TTLS/PAP และ TTLS/MSCHAPv2 ครบทุกแบบ

**ใช้ได้มากกว่าหนึ่งแหล่งพร้อมกัน** โดยใส่ใน `BACKEND` คั่นด้วยจุลภาค เช่น `BACKEND=files,sql` สคริปต์จะเปิดบล็อกของแหล่งที่ระบุและปิดบล็อกของแหล่งที่ไม่ได้ระบุให้เอง **ไม่ต้องแก้ไฟล์ inner tunnel ด้วยมือ** ดูรายละเอียดในหัวข้อ 8.4

**ลำดับการค้นตายตัวเป็น `files` แล้ว `sql` แล้ว `ldap` เสมอ** ไม่ว่าจะเขียนเรียงกันอย่างไรใน `BACKEND` เพราะแหล่งที่อยู่ในเครื่องนี้ตอบเร็วกว่าแหล่งที่อยู่ข้ามเครื่อง แหล่งแรกที่พบบัญชีจะหยุดการค้น แหล่งที่เหลือไม่ถูกถาม สคริปต์พิมพ์ลำดับที่ใช้จริงออกมาในขั้นที่ 1 ของรายงาน

**แหล่งบัญชีที่ส่งต่อออกไปนอกเครื่อง**

| ค่าใน `BACKEND` | แหล่งบัญชี | sites-available/eduroam | mods-enabled | แพคเกจ |
| --- | --- | --- | --- | --- |
| `nps` | Microsoft NPS | `Proxy-To-Realm := "nps.<realm>"` แทนบล็อก LOCAL สคริปต์เปิดบล็อก NPS ใน proxy-eduroam.conf ให้ | ไม่ต้องเพิ่ม | - |

>! **`nps` ใช้ร่วมกับแหล่งอื่นไม่ได้ ต้องอยู่ลำพังใน `BACKEND`**
>!
>! เพราะ NPS ไม่ใช่การค้นบัญชีในเครื่องนี้ แต่เป็นการส่งต่อคำขอทั้งก้อนออกไปตั้งแต่ไซต์ชั้นนอก ก่อนเปิดอุโมงค์ TLS ด้วยซ้ำ **จึงไม่มีขั้นตอนการค้นบัญชีในเครื่องให้ต่อท้าย** เขียนเป็น `BACKEND=files,nps` ไม่ได้ สคริปต์จะหยุดพร้อมแจ้งเหตุผล
>!
>! การยืนยันตัวตนแบบใดใช้ได้บ้างขึ้นกับการตั้งค่าของ NPS เอง ไม่ใช่ของเครื่องนี้ ดูบทที่ 7

## 4. เชื่อมต่อกับ eduroam-TH NRO

### 4.1 กรอก secret ของ NRO แล้วสร้างไฟล์คุณสมบัติใหม่
การเชื่อมต่อกับ eduroam-TH NRO ใช้ค่าเดียว คือ shared secret ที่ขอจากผู้ดูแล eduroam-TH ซึ่งใช้ค่าเดียวกันทั้ง nro1 และ nro2

```
nano site.conf
--------
NRO_SECRET=<secret_from_eduroam_th_administrator>
```

```
./script-generate
./script-fix-permissions
freeradius -XC
systemctl restart freeradius
```

สคริปต์จะนำค่านี้ไปเติมให้ครบทั้งสี่จุด คือฝั่ง home server ของ nro1 และ nro2 ใน `proxy-eduroam.conf` และฝั่งไคลเอนต์ของทั้งสองเครื่องใน `clients-eduroam.conf` ไม่ต้องกรอกซ้ำสี่ครั้งและไม่มีโอกาสกรอกไม่ตรงกัน

ที่อยู่ของ nro1 และ nro2 สคริปต์กำหนดให้เองตามค่าที่เลือกไว้ใน `ADDRESS_FAMILY` จึงไม่ต้องกรอก

### 4.2 ทดสอบการทำงานด้วยผู้ใช้ eduroam จาก IdP อื่น

หน้าจอที่ 1

```
systemctl stop freeradius.service
freeradius -X
(stop debugging with CTRL+C)
```

หน้าจอที่ 2

```
cd /etc/freeradius/3.0/tool

./rad_eap_test -H 127.0.0.1 -P 1812 -S testing123 \
-u 'eduroam@uni.net.th' \
-A 'anonymous@uni.net.th' \
-p 'AskToUniNet' \
-v -m IEEE8021X \
-s eduroam -e PEAP -2 MSCHAPV2
--------
access-accept; 0
RADIUS message: code=2 (Access-Accept) identifier=8 length=187
   Attribute 27 (Session-Timeout) length=6
  	Value: 600
   Attribute 1 (User-Name) length=21
  	Value: 'eduroam@uni.net.th'
   Attribute 79 (EAP-Message) length=6
  	Value: 03080004
   Attribute 80 (Message-Authenticator) length=18
  	Value: 4f334b7622ec20537163ac31c1926d84
```

### 4.3 ตรวจก่อนเปิดใช้งานจริง

ชุดคอนฟิกนี้มีสคริปต์ตรวจ `script-check` ที่รวบรายการทั้งหมดไว้เป็นคำสั่งเดียว

```
cd /etc/freeradius/3.0

./script-check
```

แก้ทุกรายการที่ขึ้นว่าไม่ผ่าน แล้วรันซ้ำจนไม่เหลือ จากนั้นตรวจแบบเต็มอีกครั้ง

```
./script-check --network --user <a_real_account_of_your_site>
```

script-check ออกไฟล์รายงานที่ /root/eduroam-check-<realm>-<วันเวลา>.txt ซึ่งมีสองส่วน คือส่วนที่คนอ่าน และส่วนที่เครื่องอ่านรูป คีย์=ค่า เมื่อขอความช่วยเหลือ ให้แนบไฟล์นี้แทนการอธิบายอาการ รายงานไม่มีค่าความลับอยู่ข้างใน ความลับแสดงเป็นลายนิ้วมือสั้นแปดตัวอักษร ซึ่งผู้ดูแล eduroam-TH ใช้เทียบได้ว่า secret ตรงกับที่ออกให้หรือไม่ โดยสถาบันไม่ต้องส่งค่าจริงมา

ตัวเลือก --network ส่ง Status-Server ไปที่ nro1 และ nro2 จริง ค่าปริยายจึงไม่ตรวจเครือข่าย

nro2 ไม่ตอบถือเป็นข้อสังเกต ไม่ใช่ไม่ผ่าน เพราะ nro2 เพิ่งถูกเพิ่มเข้าระบบและจะเริ่มให้บริการเมื่อการ cut-off เสร็จ

ตัวเลือก --user ต้องเป็นบัญชีจริงจากแหล่งข้อมูลผู้ใช้ที่ใช้งานอยู่ ไม่ใช่บัญชีในไฟล์ users เพราะรายการ sec.testuser.removed กำหนดให้ลบบัญชีในไฟล์นั้นออกก่อนเปิดใช้งานจริง และการยิงทดสอบต้องมี client ของเครื่องตัวเองซึ่งไม่ใช่ localhost ที่ secret เป็น testing123 อีก ให้ทำ client localhost-mgmt ด้วย secret ที่สุ่มขึ้นตามตัวอย่างใน clients-local.conf แล้วส่งค่านั้นให้ script-check ด้วย --local-secret

รายการที่ script-check ตรวจให้ มีดังนี้

- ลบบัญชีทดสอบ eduroam (และบัญชีทดสอบอื่น) ออกจาก mods-config/files-eduroam/authorize

- เปลี่ยน secret ของ client localhost ใน clients.conf จาก testing123 หรือปิดไว้ถ้าไม่ใช้

- secret กับ NRO และ Sub-realm เป็นค่าที่ได้รับจริง ไม่ใช่ XXXXXXXXXXXXXXXX

- ถ้าเปิดใช้ไซต์ eduroam-status ไว้ ต้องตั้ง secret แล้ว ไม่ใช่ CHANGE-ME-STATUS-SECRET

- รหัสกุญแจใบรับรองไม่ใช่ whatever และตรงกันระหว่าง certs/server.cnf กับ mods-available/eap-eduroam

- Operator-Name เป็น 1<realm ของสถาบัน>

- freeradius -XC ผ่าน แล้วจึง systemctl enable --now freeradius

- ไฟร์วอลล์เปิด UDP 1812/1813 เฉพาะ NRO, Sub-realm และ WLC/AP ของสถาบัน

- ทดสอบด้วย rad_eap_test ผ่าน NRO ตามนัดกับ UniNet

### 4.4 สิ่งที่ต้องตรวจสอบและทบทวน หรือหากต้องการปรับแต่งด้วยตนเอง

ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano proxy-eduroam.conf
--------
##########################################################
#
#  eduroam-TH NRO service configuration
#
# - nro1
home_server eduroam-th-1 {
		ipaddr = 202.28.112.6
		secret = XXXXXXXXXXXXXXXX
		...
}
# - nro2
home_server eduroam-th-2 {
		ipaddr = 202.28.197.6
		secret = XXXXXXXXXXXXXXXX
		...
}

home_server_pool eduroam-th {
		type = keyed-balance
		home_server = eduroam-th-1
		home_server = eduroam-th-2
}
```

NRO ของ eduroam-TH มีเครื่องแม่ข่ายสองเครื่องคือ nro1 และ nro2 ทำงานอิสระจากกัน ไม่มีที่อยู่เสมือน ชุดคอนฟิกใส่ที่อยู่จริงของทั้งสองเครื่องมาให้แล้ว เหลือให้กรอกเพียง secret ซึ่งใช้ค่าเดียวกันทั้งสองเครื่อง ตามที่ผู้ดูแล eduroam-TH กำหนด รูปแบบเดียวกับ etlr1 และ etlr2 ที่ใช้ค่าเดียวร่วมกัน

ถ้าใช้สคริปต์ ให้กรอก NRO_SECRET ใน site.conf ครั้งเดียว สคริปต์จะกระจายไปให้ครบทั้งสี่จุด คือใน proxy-eduroam.conf สองจุด และใน clients-eduroam.conf สองจุด

ห้ามเปลี่ยน keyed-balance เป็น load-balance เพราะ load-balance กระจายงานทีละแพ็กเกต ทำให้แพ็กเกตของการสนทนา EAP ชุดเดียวกันไปคนละเครื่อง แล้วการยืนยันตัวตนล้มเหลวแบบสุ่ม ซึ่งเป็นอาการที่หาสาเหตุยากที่สุดอย่างหนึ่ง ส่วน keyed-balance เลือกเครื่องจากการ hash ค่า Load-Balance-Key ที่กำหนดไว้ในส่วน pre-proxy ของ sites-available/eduroam ค่าเดียวกันไปเครื่องเดียวกันเสมอ จึงทำให้ทุกแพ็กเกตของการสนทนาเดียวกันไปที่เครื่องเดิมตามที่ EAP บังคับ ถ้าไม่ตั้ง Load-Balance-Key ไว้ keyed-balance จะทำงานเหมือน load-balance

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

**แก้ไขไฟล์ clients-eduroam.conf**


ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano clients-eduroam.conf
--------
#
#  eduroam-TH server (NRO)
#

client eduroam-th-1 {
    ipaddr = 202.28.112.6 #UniNet nro1
    netmask = 32
    secret = XXXXXXXXXXXXXXXX
    require_message_authenticator = yes
    limit_proxy_state = true
    shortname = eduroam-th
    nastype = other
    virtual_server = eduroam
}

client eduroam-th-2 {
    ipaddr = 202.28.197.6 #UniNet nro2
    netmask = 32
    secret = XXXXXXXXXXXXXXXX
    require_message_authenticator = yes
    limit_proxy_state = true
    shortname = eduroam-th
    nastype = other
    virtual_server = eduroam
}
```

ต้องลงทะเบียนทั้งสองเครื่อง เพราะคำขอของผู้ใช้สถาบันที่โรมมิ่งอยู่ที่อื่นเข้ามาจากเครื่องใดก็ได้ ถ้าลงทะเบียนไว้เครื่องเดียว ผู้ใช้จะใช้งานไม่ได้เป็นบางครั้ง ซึ่งหาสาเหตุยาก และ secret ใช้ค่าเดียวกันกับที่ตั้งใน proxy-eduroam.conf

secret ใน proxy-eduroam.conf และ clients-eduroam.conf ต้องเป็นค่าเดียวกันที่ได้รับจาก NRO

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

## 5. เชื่อมต่อกับ LDAP Server

เป็นการติดตั้งและกำหนดคุณสมบัติพื้นฐานให้ RADIUS Server สามารถทำงานกับ LDAP server (OpenLDAP) เพื่อใช้บัญชีผู้ใช้จากฐานข้อมูล LDAP ข้อมูลบัญชีผู้ใช้ควรมีการเก็บรหัสผ่านในรูปแบบ NT Hash (NT-Password)

การทำงานของ RADIUS Server จะติดต่อโดยตรงไปยัง LDAP server ผ่านโมดูลที่มีอยู่ใน RADIUS Server

>! **บทนี้ใช้กับ LDAP server ที่เก็บรหัสผ่านในรูป NT Hash ให้อ่านได้ ไม่ใช่ Active Directory**
>!
>! AD ไม่ยอมให้อ่านรหัสผ่านออกมาทาง LDAP เพราะแอททริบิวต์ `unicodePwd` เขียนได้อย่างเดียว โมดูลจึงพบบัญชีแต่ไม่ได้รหัสผ่านมาด้วย แล้ว `mschap` ไม่มีค่าให้เทียบ จึงปฏิเสธด้วยข้อความ `FAILED: No NT/LM-Password` ทั้งที่บัญชีถูกต้อง
>!
>! **ถ้าบัญชีผู้ใช้อยู่ใน Active Directory ให้ใช้ Microsoft NPS ตามบทที่ 7 แทน** การตั้ง `ldap-eduroam` ชี้ไปที่ AD ไม่ได้ช่วยให้ใช้งานได้ และถ้าใช้ร่วมกับการค้นหลายแหล่งตามหัวข้อ 8.4 จะทำให้แหล่งถัดไปไม่ถูกค้นเลย

### 5.1 โครงสร้างข้อมูลใน LDAP Server

**ตัวอย่าง**โครงสร้างหลักโดยย่อของข้อมูลผู้ใช้ใน LDAP Server

```
dn: dc=uxx,dc=ac,dc=th
objectClass: top
objectClass: organization
dc: u

dn: ou=People,dc=uxx,dc=ac,dc=th
ou: People
objectClass: top
objectClass: organizationalUnit

dn: ou=Group,dc=uxx,dc=ac,dc=th
ou: Group
objectClass: top
objectClass: organizationalUnit

dn: cn=Users,ou=Group,dc=uxx,dc=ac,dc=th
cn: Users
objectClass: posixGroup
gidNumber: 1001
description: Group of Users on Unix System

dn: uid=user,ou=People,dc=uxx,dc=ac,dc=th
cn: User
sn: User
objectClass: top
objectClass: posixAccount
objectClass: shadowAccount
objectClass: inetOrgPerson
objectClass: sambaSamAccount
uid: user
uidNumber: 1001
gidNumber: 1001
loginShell: /bin/bash
homeDirectory: /home/user
gecos: User User
description: User User
displayName: User User
sambaAcctFlags: [U      	]
sambaNTPassword: 2C47AA9B5AC02360473ECE87B6800920
sambaSID: ...
sambaPrimaryGroupSID: ...
userPassword:: e1NTSEF9Y0F1dXBVNURlbVFhakxxaDFSU2VVTHl5Wi9NQ1dlSXM=
```

### 5.2 สร้างบัญชีสำหรับ freeradius และจำกัดสิทธิ์อ่าน NT Hash (ที่ LDAP server)

สร้างบัญชีที่ freeradius ใช้ bind และให้เฉพาะบัญชีนี้อ่าน sambaNTPassword ได้ (ตัวอย่างสำหรับ OpenLDAP 2.6 บน Debian 13)

```
dn: ou=Services,dc=uxx,dc=ac,dc=th
ou: Services
objectClass: organizationalUnit

dn: cn=freeradius,ou=Services,dc=uxx,dc=ac,dc=th
cn: freeradius
objectClass: organizationalRole
objectClass: simpleSecurityObject
userPassword: <output of slappasswd>

ldapmodify -Y EXTERNAL -H ldapi:/// <<EOF
dn: olcDatabase={1}mdb,cn=config
changetype: modify
add: olcAccess
olcAccess: {0}to attrs=sambaNTPassword by dn.exact="cn=freeradius,ou=Services,dc=uxx,dc=ac,dc=th" read by * none
EOF

ldapsearch -x -H ldap://ldap.uxx.ac.th -b dc=uxx,dc=ac,dc=th "(uid=user)" sambaNTPassword
--------
(no sambaNTPassword attribute in the output)
```

### 5.3 ติดตั้งแพคเกจ freeradius-ldap

ติดตั้ง module เสริม เพื่อให้ freeradius เข้าถึงข้อมูลจาก LDAP ได้

```
 apt install freeradius-ldap -y
```

### 5.4 ปรับ site.conf แล้วสร้างไฟล์คุณสมบัติใหม่
```
nano site.conf
--------
BACKEND=ldap
LDAP_SERVER=<ldap_server_hostname>
LDAP_IDENTITY=<bind_account_dn>
LDAP_PASSWORD=<bind_account_password>
LDAP_BASEDN=<base_dn_for_user_search>
LDAP_USER_ATTR=uid
```

`LDAP_SERVER` ต้องเป็นชื่อโฮสต์ที่ตรงกับใบรับรองของ LDAP server ไม่ใช่หมายเลขไอพี มิฉะนั้นการเชื่อมต่อแบบเข้ารหัสจะไม่ผ่าน

`LDAP_USER_ATTR` คือแอตทริบิวต์ที่เก็บชื่อผู้ใช้ โดยทั่วไปเป็น `uid` สำหรับ OpenLDAP และ `sAMAccountName` สำหรับ Active Directory

```
./script-generate
```

สคริปต์จะเติมค่าเหล่านี้ลงใน `mods-available/ldap-eduroam` และปรับบล็อกการค้นบัญชีใน `sites-available/eduroam-inner-tunnel` ให้เรียก `ldap-eduroam` ให้เอง

วางใบรับรองของ CA ที่ออกใบรับรองให้ LDAP server ไว้ที่ `certs/ldap-ca.pem` ถ้าไม่มีไฟล์นี้ การเชื่อมต่อแบบเข้ารหัสจะไม่ผ่าน

```
cp <LDAP-SERVER-CA.pem> /etc/freeradius/3.0/certs/ldap-ca.pem
```

### 5.5 โมดูล ldap-eduroam ที่สคริปต์เปิดใช้ให้

**สคริปต์เปิดใช้โมดูลให้แล้วตอนรันในหัวข้อ 5.4 ไม่ต้องทำ symlink เอง** เพราะ `BACKEND=ldap` ตรวจผลได้ด้วยคำสั่งนี้

```
ls -l /etc/freeradius/3.0/mods-enabled/ldap-eduroam
--------
ldap-eduroam -> ../mods-available/ldap-eduroam
```

ลิงก์ของโมดูลเดิมเช่น `files-eduroam` ยังอยู่ สคริปต์ไม่ลบให้ตามเหตุผลในหัวข้อ 3.3 และ **ห้ามลบลิงก์ `files-eduroam`** เพราะ `sites-available/eduroam-inner-tunnel` ยังเรียกโมดูลนี้ก่อน `ldap-eduroam` บัญชีในไฟล์จึงยังใช้ได้ ให้ลบบัญชีทดสอบออกก่อนเปิดใช้งานจริง

### 5.6 ปรับสิทธิ์ของไฟล์ และตรวจคอนฟิก

รันทุกครั้งหลังรันสคริปต์ ตามเหตุผลในหัวข้อ 2.11

```
cd /etc/freeradius/3.0

./script-fix-permissions

freeradius -XC
--------
Configuration appears to be OK
```


### 5.7 ทดสอบการทำงานด้วยผู้ใช้จาก LDAP Server

หน้าจอที่ 1

```
systemctl stop freeradius.service
freeradius -X
(stop debugging with CTRL+C)
```

หน้าจอที่ 2

```
cd /etc/freeradius/3.0/tool

./rad_eap_test -H 127.0.0.1 -P 1812 -S testing123 \
-u 'user@uxx.ac.th' \
-A 'anonymous@uxx.ac.th' -p 'Asdf1234' \
-v -m IEEE8021X \
-s eduroam -e PEAP -2 MSCHAPV2
--------
access-accept; 0
RADIUS message: code=2 (Access-Accept) identifier=8 length=187
   Attribute 27 (Session-Timeout) length=6
  	Value: 600
   Attribute 1 (User-Name) length=21
  	Value: 'user@uxx.ac.th'
   Attribute 79 (EAP-Message) length=6
  	Value: 03080004
   Attribute 80 (Message-Authenticator) length=18
  	Value: 4f334b7622ec20537163ac31c1926d84
```

### 5.8 สิ่งที่ต้องตรวจสอบและทบทวน หรือหากต้องการปรับแต่งด้วยตนเอง

ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano sites-available/eduroam-inner-tunnel
--------
authorize {
	...
	group {
		#
		#  Read the 'users-eduroam' file.
		files-eduroam {
			# return if match
			ok = return
			updated = return
		}

		#
		#  for MySQL or sql module.
		#sql-eduroam {
		#	# return if match
		#	ok = return
		#	updated = return
		#}

		#
		#  for LDAP module.
		ldap-eduroam {
			# return if match
			ok = return
			updated = return
		}

		#
		# return reject if not match any modules.
		notfound = reject
	}
	...
}

authenticate {
	#
	#  PAP authentication.
	Auth-Type PAP {
		pap
	}

	#
	#  MSCHAP authentication.
	Auth-Type MS-CHAP {
		mschap
	}

	#
	#  Allow EAP authentication.
	eap-eduroam
	...
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

**แก้ไขไฟล์ mods-available/ldap-eduroam**


โดยปรับแก้ทุกจุดให้ถูกต้อง สัมพันธ์กับ LDAP server

```
cd /etc/freeradius/3.0
```

```
nano mods-available/ldap-eduroam
--------
ldap ldap-eduroam {

    server = "ldap.uxx.ac.th"    # must match the name in the LDAP server certificate
    #port = 389

    identity = 'cn=freeradius,ou=Services,dc=uxx,dc=ac,dc=th'
    password = <LDAP-BIND-PASSWORD>

    basedn = "ou=People,dc=uxx,dc=ac,dc=th"
```

```
    update {
         control:Password-With-Header += 'userPassword'
#        control:NT-Password          := 'ntPassword'
         control:NT-Password          := 'sambaNTPassword'
		...
    }
...
	user {
		...
		filter = "(uid=%{%{Stripped-User-Name}:-%{User-Name}})"
		...
		access_attribute = 'uid'
		...
	}
    ...
    tls {
        start_tls = yes
        ca_file = ${certdir}/ldap-ca.pem
        require_cert = 'demand'
    }
 	...
}
```

```
cp <LDAP-SERVER-CA.pem> /etc/freeradius/3.0/certs/ldap-ca.pem
```

server ต้องเป็นชื่อเครื่องที่ตรงกับชื่อในใบรับรองของ LDAP server (ถ้าใช้ IP ใบรับรองต้องมี IP นั้นใน subjectAltName) ไม่เช่นนั้น start_tls จะล้มด้วยข้อความ hostname does not match name in peer certificate ถ้า ldap-ca.pem ไม่ใช่ CA ที่ออกใบรับรองให้ LDAP server จะพบข้อความ Could not start TLS: Connect error

ห้ามใช้การ bind แบบไม่ระบุตัวตน จากการทดสอบกับ slapd ของ Debian 13 ด้วย ACL ตั้งต้น ผู้ใดก็อ่าน sambaNTPassword ได้ และ NT Hash ใช้แทนรหัสผ่านได้ ให้สร้างบัญชีและจำกัดสิทธิ์ตามขั้นก่อนหน้า

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

## 6. เชื่อมต่อกับ MySQL

เป็นการติดตั้งและกำหนดคุณสมบัติพื้นฐานให้ RADIUS Server สามารถทำงานโดยเข้าถึงฐานข้อมูลผู้ใช้ที่เก็บไว้ในเซิร์ฟเวอร์ MySQL

ข้อมูลบัญชีผู้ใช้ที่เก็บในรูปแบบของฐานข้อมูลนั้น สามารถมีโครงสร้างใดก็ได้ ขึ้นอยู่กับมหาวิทยลัยออกแบบและจัดเก็บ แต่ในคู่มือนี้ จะอ้างอิงรูปแบบการจัดเก็บข้อมูลตามวิธีการพื้นฐานของ freeradius-mysql

### 6.1 โครงสร้างข้อมูลใน MySQL Server

องค์ประกอบพื้นฐานที่สุดของการจัดเก็บข้อมูลบัญชีผู้ใช้ ตามรูปแบบของ freeradius-mysql นั้น ข้อมูลผู้ใช้จะเก็บไว้ในตาราง ชื่อ radcheck มีรูปแบบของข้อมูลผู้ใช้ ดังนี้

```
mysql> select * from radcheck;
+----+----------+--------------------+----+----------+
| id | username | attribute          | op | value    |
+----+----------+--------------------+----+----------+
|  1 | user     | Cleartext-Password | := | Asdf1234 |
+----+----------+--------------------+----+----------+

mysql> select * from radcheck;
+----+----------+-------------+----+----------------------+
| id | username | attribute   | op | value                |
+----+----------+-------------+----+----------------------+
|  1 | user     | NT-Password | := | 2C47AA9B5AC02360473..|
+----+----------+-------------+----+----------------------+
```

**ชื่อผู้ใช้ในตารางมี realm หรือไม่ เป็นจุดที่พลาดกันบ่อยที่สุด** ตัวอย่างข้างบนเก็บเป็น `user` คือไม่มี realm ถ้าสถาบันเก็บเป็น `user@uxx.ac.th` ต้องตั้ง `SQL_USER_WITH_REALM=yes` ในหัวข้อ 6.3 มิฉะนั้น **ทุกบัญชีจะถูกปฏิเสธโดยไม่มีข้อความผิดพลาดใดบอกสาเหตุ**

สร้างผู้ใช้ฐานข้อมูลให้ freeradius โดยให้สิทธิ์เท่าที่จำเป็น

```
mysql -u root -p
--------
CREATE USER 'radius'@'127.0.0.1' IDENTIFIED BY '<password_of_database_user>';
GRANT SELECT ON radius.radcheck TO 'radius'@'127.0.0.1';
GRANT SELECT ON radius.radreply TO 'radius'@'127.0.0.1';
GRANT SELECT ON radius.radgroupcheck TO 'radius'@'127.0.0.1';
GRANT SELECT ON radius.radgroupreply TO 'radius'@'127.0.0.1';
GRANT SELECT ON radius.radusergroup TO 'radius'@'127.0.0.1';
FLUSH PRIVILEGES;
```

**host ที่ใช้ตอน CREATE USER ต้องตรงกับค่า `SQL_SERVER` ที่จะกรอกในหัวข้อ 6.3** เพราะ `127.0.0.1` กับ `localhost` เป็นคนละรายการกันในตารางสิทธิ์ของ MySQL ค่า `127.0.0.1` เชื่อมต่อผ่าน TCP ส่วน `localhost` เชื่อมต่อผ่าน socket **ตัวอย่างข้างบนใช้ `127.0.0.1` ให้ตรงกับค่าตั้งต้นของ `SQL_SERVER` ในชุดคอนฟิก** ถ้าสถาบันจะใช้ `localhost` ให้เปลี่ยนทั้งสองที่ให้ตรงกัน

**ฐานข้อมูลต้องเปิดอยู่ตอนเริ่มบริการ** เมื่อตั้ง `BACKEND=sql` แล้ว ถ้าฐานข้อมูลดับอยู่ตอนที่ freeradius เริ่มทำงาน เดมอนจะเริ่มไม่ได้และขึ้นข้อความ `Instantiation failed for module "sql-eduroam"` ถ้าใช้ฐานข้อมูลบนเครื่องเดียวกัน ให้ตั้งลำดับการเริ่มบริการให้ MySQL ขึ้นก่อน

### 6.2 ติดตั้งแพคเกจ freeradius-mysql

ติดตั้ง module เสริม เพื่อให้ freeradius เข้าถึงข้อมูลจาก MySQL ได้

```
 apt-get install freeradius-mysql -y
```

### 6.3 ปรับ site.conf แล้วสร้างไฟล์คุณสมบัติใหม่
```
nano site.conf
--------
BACKEND=sql
SQL_SERVER=127.0.0.1
SQL_LOGIN=radius
SQL_PASSWORD=<password_of_database_user>
SQL_DB=radius
SQL_USER_WITH_REALM=no
```

**`SQL_SERVER` ต้องตรงกับ host ที่ใช้ตอน CREATE USER** ค่า `127.0.0.1` เชื่อมต่อผ่าน TCP และตรงกับผู้ใช้ฐานข้อมูล `'radius'@'127.0.0.1'` ส่วน `localhost` เชื่อมต่อผ่าน socket และตรงกับ `'radius'@'localhost'` ซึ่งเป็นคนละรายการกันในตารางสิทธิ์ของ MySQL ถ้าใส่ไม่ตรงกับตอนสร้างผู้ใช้ จะเชื่อมต่อฐานข้อมูลไม่ได้

**`SQL_USER_WITH_REALM` สำคัญและพลาดกันบ่อยที่สุด** ค่า `no` ใช้เมื่อตาราง `radcheck` เก็บชื่อผู้ใช้โดยไม่มี realm เช่น `user` ส่วนค่า `yes` ใช้เมื่อเก็บเป็น `user@uxx.ac.th` ถ้าตั้งไม่ตรงกับข้อมูลจริงในตาราง **ทุกบัญชีจะถูกปฏิเสธโดยไม่มีข้อความผิดพลาดใด ๆ บอกสาเหตุ**

```
./script-generate
```

สคริปต์จะเติมค่าลงใน `mods-available/sql-eduroam` ปรับบล็อกการค้นบัญชีใน `sites-available/eduroam-inner-tunnel` ให้เรียก `sql-eduroam` และตั้ง `sql_user_name` ใน `queries-eduroam.conf` ให้ตรงกับค่า `SQL_USER_WITH_REALM` ที่เลือกไว้

### 6.4 โมดูล sql-eduroam ที่สคริปต์เปิดใช้ให้

**สคริปต์เปิดใช้โมดูลให้แล้วตอนรันในหัวข้อ 6.3 ไม่ต้องทำ symlink เอง** ทั้งกรณี `BACKEND=sql` และกรณีเปิดการเก็บบันทึกการเข้าใช้งานตามหัวข้อ 8.2 ตรวจผลได้ด้วยคำสั่งนี้

```
ls -l /etc/freeradius/3.0/mods-enabled/sql-eduroam
--------
sql-eduroam -> ../mods-available/sql-eduroam
```

### 6.5 ปรับสิทธิ์ของไฟล์ และตรวจคอนฟิก

รันทุกครั้งหลังรันสคริปต์ ตามเหตุผลในหัวข้อ 2.11

```
cd /etc/freeradius/3.0

./script-fix-permissions

freeradius -XC
--------
Configuration appears to be OK
```


### 6.6 ทดสอบการทำงานด้วยผู้ใช้จาก MySQL

หน้าจอที่ 1

```
systemctl stop freeradius.service
freeradius -X
(stop debugging with CTRL+C)
```

หน้าจอที่ 2

```
cd /etc/freeradius/3.0/tool

./rad_eap_test -H 127.0.0.1 -P 1812 -S testing123 \
-u 'user@uxx.ac.th' \
-A 'anonymous@uxx.ac.th' -p 'Asdf1234' \
-v -m IEEE8021X \
-s eduroam -e PEAP -2 MSCHAPV2
--------
access-accept; 0
RADIUS message: code=2 (Access-Accept) identifier=8 length=187
   Attribute 27 (Session-Timeout) length=6
  	Value: 600
   Attribute 1 (User-Name) length=21
  	Value: 'user@uxx.ac.th'
   Attribute 79 (EAP-Message) length=6
  	Value: 03080004
   Attribute 80 (Message-Authenticator) length=18
  	Value: 4f334b7622ec20537163ac31c1926d84
```

> **ขั้นสูง** ถ้าต้องการเก็บบันทึกการเข้าใช้งานลงฐานข้อมูลเพื่อทำสถิติด้วย ดูหัวข้อ 8.2

### 6.7 สิ่งที่ต้องตรวจสอบและทบทวน หรือหากต้องการปรับแต่งด้วยตนเอง

ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano sites-available/eduroam-inner-tunnel
--------
authorize {
	...
	group {
		#
		#  Read the 'users-eduroam' file.
		files-eduroam {
			# return if match
			ok = return
			updated = return
		}

		#
		#  for MySQL or sql module.
		sql-eduroam {
			# return if match
			ok = return
			updated = return
		}

		#
		#  for LDAP module.
		#ldap-eduroam {
		#	# return if match
		#	ok = return
		#	updated = return
		#}

		#
		# return reject if not match any modules.
		notfound = reject
	}
	...
}

authenticate {
	#
	#  PAP authentication.
	Auth-Type PAP {
		pap
	}

	#
	#  MSCHAP authentication.
	Auth-Type MS-CHAP {
		mschap
	}

	#
	#  Allow EAP authentication.
	eap-eduroam
	...
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

**แก้ไขไฟล์ mods-available/sql-eduroam**


ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano mods-available/sql-eduroam
--------
sql sql-eduroam {
    ...
    #
    driver = "rlm_sql_mysql"
 	dialect = "mysql"
	...
    # Connection info:
    server = "<mysql_server_host_address>" # 192.168.1.2
    #port = 3306
    login = "radius"
    password = "radpass"

	radius_db = "radius"
```

```
	acct_table1 = "radacct"
    acct_table2 = "radacct"
	...
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

**แก้ไขไฟล์ mods-config/sql/main/mysql/queries-eduroam.conf**


ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

กรณีมีฐานข้อมูลบัญชีผู้ใช้ที่ไม่เป็นไปตามรูปแบบของ freeradius-mysql จำเป็นต้องแก้ไขคำสั่ง SQL เพื่อให้เหมาะสมกับโครงสร้างข้อมูลนั้น

```
cd /etc/freeradius/3.0
```

```
nano mods-config/sql/main/mysql/queries-eduroam.conf
--------
...
#  Query config:  Username
...
sql_user_name = "%{%{Stripped-User-Name}:-%{%{User-Name}:-DEFAULT}}"
#sql_user_name = "%{User-Name}"
...
#  Authorization Queries
...
authorize_check_query = "\
        SELECT id, username, attribute, value, op \
        FROM ${authcheck_table} \
        WHERE username = '%{SQL-User-Name}' \
        ORDER BY id"
```

```
authorize_reply_query = "\
        SELECT id, username, attribute, value, op \
        FROM ${authreply_table} \
        WHERE username = '%{SQL-User-Name}' \
        ORDER BY id"
...
#group_membership_query = "\
#       SELECT groupname \
...
#       ORDER BY priority"
```

```
#authorize_group_check_query = "\
#       SELECT id, groupname, attribute, \
...
#       ORDER BY id"
```

```
#authorize_group_reply_query = "\
#       SELECT id, groupname, attribute, \
...
#       ORDER BY id"
...
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

## 7. เชื่อมต่อกับ Microsoft NPS

> **บทนี้ใช้แทนบทที่ 5 และ 6 ไม่ใช่ใช้ร่วมกัน** `BACKEND=nps` ต้องอยู่ลำพัง ใส่ร่วมกับ `files` `sql` หรือ `ldap` ไม่ได้ ดูเหตุผลในหัวข้อ 3.7
>
> ถ้าบัญชีผู้ใช้อยู่ใน Active Directory **บทนี้คือวิธีที่ถูกต้อง** ไม่ใช่การตั้ง `ldap-eduroam` ชี้ไปที่ AD ซึ่งใช้กับ PEAP/MSCHAPv2 ไม่ได้ ดูกรอบคำเตือนต้นบทที่ 5

กรณีที่สถาบันมีบัญชีผู้ใช้อยู่ใน Microsoft Active Directory บนเครื่อง Microsoft Windows Server 2012 ขึ้นไป จะมีโปรแกรมที่เป็นช่องทางในการเข้าถึงฐานข้อมูลบัญชีผู้ใช้โดยไม่ต้องเข้าถึงบริการ Microsoft Active Directory โดยตรง โปรแกรมที่ Microsoft พัฒนาขึ้นมาให้ใช้นี้คือ Microsoft NPS (Network Policy Service)

โปรแกรม Microsoft NPS มีช่องทางการใช้บริการเช่นเดียวกันกับ RADIUS มาตรฐาน ดังนั้น กรณีนี้เป็นการกำหนดคุณสมบัติของโปรแกรม freeradius ให้ส่งต่อการร้องขอไปยัง Microsoft NPS และโปรแกรม Microsoft NPS จะดำเนินการตรวจสอบบัญชีผู้ใช้ใน Microsoft Active Directory อีกชั้น

การกำหนดคุณสมบัตินี้เป็นการทำให้ freeradius ทำหน้าที่เป็น proxy ไปยัง Microsoft NPS หรือ เมื่อมีการร้องขอตรวจสอบบัญชีผู้ใช้มายัง freeradius โปรแกรม freeradius จะส่งต่อการร้องขอทั้งหมดไปยัง Microsoft NPS และในทางกลับกัน โปรแกรม freeradius จะรับผลการร้องขอจาก Microsoft NPS และส่งต่อไปยังเครื่องต้นทางที่ร้องขอการตรวจสอบบัญชีผู้ใช้

ในคู่มือนี้จะแนะนำการกำหนดคุณสมบัติโดยมี Microsoft Active Directory อยู่แล้ว จึงเหลือขั้นตอนการดำเนินการ 2 ส่วน และ 1 ส่วนเสริม ประกอบด้วย

1. การติดตั้งและกำหนดคุณสมบัติของโปรแกรม Microsoft NPS (7.1 - 7.3)

2. (เสริม) เพิ่ม Realm ให้ Active Directory (7.4 - 7.6)

3. การกำหนดคุณสมบัติโปรแกรม freeradius (7.7 - 7.10)

### 7.1 เพิ่มบริการ Microsoft Network Policy and Access Service ใน Microsoft Windows Server

- ที่โปรแกรม **Server Manager** คลิกรายการ **Dashboard** ที่รายการด้านซ้าย

- ที่เมนูด้านบนขวา คลิกเมนู **Manage** >> **Add Roles and Features**

![ภาพประกอบ](images/fig-01.png)

- ที่หน้าต่าง Before you begin คลิกปุ่ม **Next**

- ที่หน้าต่าง Select installation type เลือก Role-based and feature-based installation และคลิกปุ่ม **Next**

- ที่หน้าต่าง Select destination server เลือก **Select a server from the server pool** เลือกเซิร์ฟเวอร์จากรายการ และคลิกปุ่ม **Next**

- ที่หน้าต่าง Select server roles ในรายการ Role เลือก **Network Policy and Access Service**

![ภาพประกอบ](images/fig-02.png)

- ที่หน้าต่าง Add features that are required for Network Policy and Access Service? คลิกปุ่ม **Add Features**

![ภาพประกอบ](images/fig-03.png)

- ที่หน้าต่าง Select server roles ในรายการ Role คลิกปุ่ม **Next**

![ภาพประกอบ](images/fig-04.png)

- ที่หน้าต่าง Features คลิกปุ่ม **Next**

![ภาพประกอบ](images/fig-05.png)

- ที่หน้าต่าง Network Policy and Access Service คลิกปุ่ม **Next**

![ภาพประกอบ](images/fig-06.png)

- ที่หน้าต่าง Confirm installation selection คลิกปุ่ม Install

![ภาพประกอบ](images/fig-07.png)

- หลังจากดำเนินการติดตั้งบริการแล้วเสร็จ ที่หน้าต่าง Installation progress คลิกปุ่ม **Close**

![ภาพประกอบ](images/fig-08.png)

### 7.2 สร้าง Self-signed Certificate

- เปิดโปรแกรม **Windows PowerShell**

- สร้าง Self-signed Certificate ด้วยคำสั่ง (ในบรรทัดเดียว)

```
PS C:\> New-SelfSignedCertificate -DnsName eduroam.uxx.ac.th -CertStoreLocation cert:\LocalMachine\My -NotAfter (Get-Date).AddYears(10)
```

### 7.3 กำหนดคุณสมบัติ Microsoft Network Policy Service

- ที่โปรแกรม **Server Manager** ที่เมนูด้านบนขวา คลิกเมนู **Tools** >> **Network Policy Service**

- ที่โปรแกรม Network Policy Service คลิกปุ่มด้านขวาของเมาส์ที่รายการด้านซ้าย รายการ **NPS (Local)** แล้วเลือกเมนู **Register server in Active Directory** และยอมรับหรือดำเนินการต่อไปจนแล้วเสร็จ

![ภาพประกอบ](images/fig-09.png)

- ที่โปรแกรม Network Policy Service เลือกรายการกลางหน้าจอ รายการ **RADIUS server for 802.1X Wireless or Wired Connections** และคลิกลิงค์ **Configure 802.1X**

![ภาพประกอบ](images/fig-10.png)

- ที่หน้าต่าง Select 802.1X Connections Type เลือก **Secure Wireless Connections** และคลิกปุ่ม **Next**

![ภาพประกอบ](images/fig-11.png)

- ที่หน้าต่าง Specify 802.1X Switches คลิกปุ่ม **Add...**

![ภาพประกอบ](images/fig-12.png)

- ที่หน้าต่าง New RADIUS Client ให้กรอกรายละเอียดของ RADIUS Server ของ eduroam และข้อกำหนดของการสื่อสาร แล้วคลิกปุ่ม **Next** โดยรายละเอียดประกอบด้วย
   - Friendly name: **eduroam-Radius**
   - Address (IP or DNS): **192.168.1.1**
   - **(0) Manual**
   - Shared secret/Confirm shared secret: **XXXXXXXXXXXXXXXX** (X จำนวน 16 ตัว)

![ภาพประกอบ](images/fig-13.png)

- ที่หน้าต่าง Specify 802.1X Switches คลิกปุ่ม **Next**

![ภาพประกอบ](images/fig-14.png)

- ที่หน้าต่าง Configure and Authentication Method เลือกรายการ Type (): เป็น **Microsoft: Protected EAP (PEAP)** และคลิกปุ่ม **Configure...**

![ภาพประกอบ](images/fig-15.png)

- ที่หน้าต่าง Edit Protected EAP Properties เลือก Certificate issued to: **eduroam.uxx.ac.th** และคลิกปุ่ม **OK**

![ภาพประกอบ](images/fig-16.png)

- ที่หน้าต่าง Configure and Authentication Method คลิกปุ่ม Next

![ภาพประกอบ](images/fig-15.png)

- ที่หน้าต่าง Specify User Groups คลิกปุ่ม **Next**

![ภาพประกอบ](images/fig-17.png)

- ที่หน้าต่าง Configure Traffic Controls คลิกปุ่ม **Next**

![ภาพประกอบ](images/fig-18.png)

- ที่หน้าต่าง Completing New IEEE 802.1X Secure Wired and Wireless Connections and RADIUS clients คลิกปุ่ม **Finish**

![ภาพประกอบ](images/fig-19.png)

- ผลกำหนดคุณสมบัติเกี่ยวกับ RADIUS server for 802.1X Wireless or Wired Connections ส่วนของ **RADIUS Client** ชื่อ **eduroam-Radius** อยู่ในรายการ **RADIUS Clients and Servers** >> **RADIUS Clients** สามารถปรับแต่งได้

![ภาพประกอบ](images/fig-20.png)

- ผลกำหนดคุณสมบัติเกี่ยวกับ RADIUS server for 802.1X Wireless or Wired Connections ส่วนของ **Connection Request Policies** ชื่อ **Secure Wireless Connections** อยู่ในรายการ **Policies >> Connection Request Policies** สามารถปรับแต่งได้

![ภาพประกอบ](images/fig-21.png)

- ผลกำหนดคุณสมบัติเกี่ยวกับ RADIUS server for 802.1X Wireless or Wired Connections ส่วนของ **Network Policies** ชื่อ **Secure Wireless Connections** อยู่ในรายการ **Policies >> Network Policies** สามารถปรับแต่งได้

![ภาพประกอบ](images/fig-22.png)

### 7.4 เพิ่ม Realm ให้ Active Directory

กรณีที่มีการประกาศ Active Directory โดยมี Realm หรือชื่อในโครงสร้าง (Forest) ไม่ตรงกับการใช้งานของ eduroam จำเป็นต้องทำให้ Active Directory มี Realm ตรง หรือใช้วิธีการเพิ่ม Realm เข้าไปในโครงสร้างเดิม

- ที่โปรแกรม **Server Manager** ที่เมนูด้านบนขวา คลิกเมนู **Tools** >> **Active Directory Domains and Trusts**

- ที่โปรแกรม Active Directory Domains and Trusts คลิกปุ่มด้านขวาของเมาส์ที่รายการด้านซ้าย รายการ **Active Directory Domains and Trusts** แล้วเลือกเมนู **Properties**

![ภาพประกอบ](images/fig-23.png)

- ที่หน้าต่าง Active Directory Domains and Trusts [ AD.XXX.DOMAIN.XXX ] เพิ่ม Realm ในช่อง **Alternative UPN suffixes**: **uxx.ac.th** แล้วคลิกปุ่ม **Add** และคลิกปุ่ม **OK** เพื่อสิ้นสุด

![ภาพประกอบ](images/fig-24.png)

### 7.5 แก้ไข Realm ให้บัญชีผู้ใช้

โดยปกติบัญชีผู้ใช้ใน Active Directory จะมี Realm ตามชื่อในโครงสร้าง (Forest) เดิม แต่หากต้องการใช้เป็นบัญชีของ eduroam จำเป็นต้องแก้ไข Realm ของบัญชีผู้ใช้ด้วย โดยการเปลี่ยนจาก Realm เดิมไปเป็น Realm ใหม่

- ที่โปรแกรม **Server Manager** ที่เมนูด้านบนขวา คลิกเมนู **Tools** >> **Active Directory Users and Computers**

- ที่โปรแกรม Active Directory Users and Computers คลิกรายการด้านซ้าย **Active Directory Users and Computers** >> **[XXX.DOMAIN.XXX]** >> **Users**

- ในรายการบัญชี ให้คลิกเมาส์ด้านขวาที่บัญชีที่ต้องการแก้ไขข้อมูล แล้วเลือกเมนู Properties

![ภาพประกอบ](images/fig-25.png)

- ที่หน้าต่างคุณสมบัติของผู้ใช้ (User’s Properties) คลิกแท็บ **Account** แล้วเลือก Realm จากรายการหลังบัญชีผู้ใช้ เช่น **@uxx.ac.th** และคลิก **OK** เพื่อสิ้นสุด

![ภาพประกอบ](images/fig-26.png)

### 7.6 เพิ่ม Realm ให้ Active Directory และแก้ไข Realm ให้บัญชีผู้ใช้ทั้งระบบด้วย Script

เพิ่ม Realm (UPN suffix) ให้ Active Directory และแก้ไข Realm ให้บัญชีผู้ใช้ทั้ง OU ด้วยคำสั่ง PowerShell บนเครื่อง Domain Controller (โมดูล ActiveDirectory) แก้ชื่อ OU ให้ตรงกับโครงสร้างของสถาบัน

```
PS C:\> Set-ADForest -Identity (Get-ADForest) -UPNSuffixes @{Add="uxx.ac.th"}
PS C:\> Get-ADUser -Filter * -SearchBase "OU=Users,DC=uxx,DC=local" |
    ForEach-Object { Set-ADUser $_ -UserPrincipalName ($_.SamAccountName + "@uxx.ac.th") }
```

### 7.7 ปรับ site.conf แล้วสร้างไฟล์คุณสมบัติใหม่
```
nano site.conf
--------
BACKEND=nps
NPS_IP=<ip_address_of_nps_server>
NPS_SECRET=<secret_shared_with_nps>
```

```
./script-generate
./script-fix-permissions
freeradius -XC
systemctl restart freeradius
```

สคริปต์จะเติมบล็อก home server ของ NPS ใน `proxy-eduroam.conf` ให้ และปรับ `sites-available/eduroam` ให้ส่งคำขอของ realm ตัวเองไปที่ NPS แทนการตรวจบัญชีในเครื่อง

### 7.8 ทดสอบตรวจสอบบัญชีผู้ใช้จาก Microsoft NPS โดยตรง

```
cd /etc/freeradius/3.0/tool

./rad_eap_test -H 192.168.1.3 -P 1812 -S XXXXXXXXXXXXXXXX \
-u 'user@uxx.ac.th' \
-A 'anonymous@uxx.ac.th' \
-p 'Asdf1234' \
-v -m IEEE8021X \
-s eduroam -e PEAP -2 MSCHAPV2
-------
access-accept; 0
RADIUS message: code=2 (Access-Accept) identifier=8 length=187
   Attribute 27 (Session-Timeout) length=6
  	Value: 600
   Attribute 1 (User-Name) length=21
  	Value: 'user@uxx.ac.th'
   Attribute 79 (EAP-Message) length=6
  	Value: 03080004
   Attribute 80 (Message-Authenticator) length=18
  	Value: 4f334b7622ec20537163ac31c1926d84
```

### 7.9 ทดสอบการทำงานด้วยผู้ใช้จากเครื่อง RADIUS ไปยัง Microsoft NPS

หน้าจอที่ 1

```
systemctl stop freeradius.service
freeradius -X
(stop debugging with CTRL+C)
```

หน้าจอที่ 2

```
cd /etc/freeradius/3.0/tool

./rad_eap_test -H 127.0.0.1 -P 1812 -S testing123 \
-u 'user@uxx.ac.th' \
-A 'anonymous@uxx.ac.th' \
-p 'Asdf1234' \
-v -m IEEE8021X \
-s eduroam -e PEAP -2 MSCHAPV2
-------
access-accept; 0
RADIUS message: code=2 (Access-Accept) identifier=8 length=187
   Attribute 27 (Session-Timeout) length=6
  	Value: 600
   Attribute 1 (User-Name) length=21
  	Value: 'user@uxx.ac.th'
   Attribute 79 (EAP-Message) length=6
  	Value: 03080004
   Attribute 80 (Message-Authenticator) length=18
  	Value: 4f334b7622ec20537163ac31c1926d84
```

### 7.10 สิ่งที่ต้องตรวจสอบและทบทวน หรือหากต้องการปรับแต่งด้วยตนเอง

ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano proxy-eduroam.conf
--------
#
#  home server for local service at NPS
#
home_server nps-uxx-ac-th {
       type = auth
       ipaddr = xxx.xxx.xxx.xxx # 192.168.1.3
       port = 1812
       secret = XXXXXXXXXXXXXXXX
       #src_ipaddr = xxx.xxx.xxx.xxx
       require_message_authenticator = yes
```

```
       status_check = request
       username = "status_check_user" #"check@u00.ac.th"
       password = "don't use"
```

```
       #check_interval = 30
       #check_timeout = 8
```

```
       #revive_interval = 360
```

```
       #response_window = 60
       #response_timeouts = 8
```

```
       #num_answers_to_alive = 3
       #zombie_period = 60
}
```

```
#
#  home server pool for local service at NPS
#
home_server_pool nps-uxx-ac-th {
        type = fail-over
        home_server = nps-uxx-ac-th
}
```

```
#
#  realm for local service at NPS
#
realm nps.uxx.ac.th {
        auth_pool = nps-uxx-ac-th
        nostrip
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

**แก้ไขไฟล์ sites-available/eduroam**


ปรับแก้ในไฟล์เฉพาะจุดที่ต้องแก้ไข

```
cd /etc/freeradius/3.0
```

```
nano sites-available/eduroam
--------
authorize {
	...
	#
	# Change realm to be LOCAL for local user or others to NRO
	if (&Realm && &Realm == "uxx.ac.th") {		# [SITE]
		#
		# If user database is on local (file, LDAP, MySQL),
		# uncomment this block
		#
		#update control {
		#	Proxy-To-Realm := LOCAL
		#}
		#
		# - OR -
		# If user database is on NPS, uncomment this block
		#
		update control {
			Proxy-To-Realm := "nps.uxx.ac.th"	# [SITE]
		}
	}
	...
}
```

> **กรณีมีหลายเครื่อง** ไฟล์ในหัวข้อนี้ต้องเหมือนกันทุกเครื่องของ realm ดูหัวข้อ 8.1

## 8. การติดตั้งขั้นสูง
บทนี้เป็นการติดตั้งเพิ่มเติมจากการติดตั้งปกติ ผู้ที่ติดตั้ง RADIUS server เครื่องเดียวและไม่ต้องการเก็บสถิติ ไม่ต้องอ่านบทนี้

ทุกหัวข้อในบทนี้ต้องติดตั้งตามบทที่ 2 ถึง 7 ให้เสร็จก่อน
### 8.1 realm ที่มีเซิร์ฟเวอร์ RADIUS มากกว่าหนึ่งเครื่อง
ถ้า realm ของสถาบันมีเซิร์ฟเวอร์ RADIUS มากกว่าหนึ่งเครื่อง ทุกเครื่องต้องมีไฟล์คุณสมบัติเหมือนกัน และ **ต้องใช้ใบรับรองใบเดียวกัน** ด้วย

เหตุผลที่ใบรับรองต้องเป็นใบเดียวกัน คืออุปกรณ์ของผู้ใช้จำใบรับรองและชื่อเซิร์ฟเวอร์ที่เคยยอมรับไว้ ถ้าสองเครื่องยื่นใบที่ต่างกัน ผู้ใช้จะถูกถามยืนยันใหม่หรือเชื่อมต่อไม่ได้เมื่อคำขอสลับไปอีกเครื่อง และอาการจะโผล่เฉพาะผู้ใช้บางคนเป็นบางครั้ง ซึ่งหาสาเหตุยากมาก

#### 8.1.1 วิธีที่สั้นที่สุด สำเนาสองอย่างแล้วให้สคริปต์ทำที่เหลือ

เนื่องจาก `./script-generate` สร้างไฟล์คุณสมบัติทั้งหมดจากค่าใน `site.conf` การทำให้สองเครื่องเหมือนกันจึงเหลือเพียงสำเนาสองอย่าง คือ **ไฟล์ `site.conf`** และ **ไดเร็กทอรี่ `certs` ทั้งไดเร็กทอรี่** แล้วรันสคริปต์ที่เครื่องปลายทาง

```
# on radius2
cd /etc/freeradius/3.0
SRC=root@radius1.uxx.ac.th:/etc/freeradius/3.0

scp $SRC/site.conf  .
chmod 600 site.conf
sed -i 's/^CREATE_CERTS=.*/CREATE_CERTS=no/' site.conf

ssh root@radius1.uxx.ac.th "tar cf - -C /etc/freeradius/3.0 certs" | \
    tar xf - -C /etc/freeradius/3.0

./script-generate
./script-fix-permissions
freeradius -XC
```

ห้ามรัน `bash bootstrap` ในไดเร็กทอรี่ `certs` ที่เครื่องที่สอง เพราะจะได้ใบรับรองคนละใบ

เหตุผลที่สำเนาทั้งไดเร็กทอรี่ `certs` ไม่ใช่เฉพาะ `server.pem` กับ `ca.pem` คือ `certs/Makefile` ตัดสินจากเวลาของไฟล์ ถ้าไฟล์ `.cnf` ใหม่กว่าใบรับรอง การรัน `bootstrap` ครั้งถัดไปจะออกใบใหม่ให้โดยไม่มีใครสั่ง

#### 8.1.2 ไฟล์ของสถาบันที่สคริปต์ไม่ได้เขียนให้

สามไฟล์นี้เป็นของสถาบัน สคริปต์สร้างให้ครั้งแรกแล้วไม่เขียนทับอีก จึงต้องสำเนาเองเมื่อมีการแก้

```
# on radius2
scp $SRC/proxy-local.conf   .
scp $SRC/clients-local.conf .
scp $SRC/mods-config/files-eduroam/authorize  mods-config/files-eduroam/

./script-fix-permissions
freeradius -XC
```

ไฟล์ `authorize` จำเป็นเฉพาะเมื่อใช้บัญชีผู้ใช้แบบไฟล์ ส่วนผู้ที่ใช้ LDAP ต้องสำเนา `certs/ldap-ca.pem` ไปด้วย

#### 8.1.3 ตารางไฟล์ที่ต้องเหมือนกัน แยกตามหัวข้อที่สร้างไฟล์นั้น

ใช้เมื่อแก้เพียงบางอย่างแล้วไม่ต้องการรันสคริปต์ใหม่ทั้งหมด

| หัวข้อ | ไฟล์ที่ต้องสำเนา |
|---|---|
| 2.7 เตรียมไฟล์ site.conf | `site.conf` แล้วรัน `./script-generate` ที่เครื่องปลายทาง |
| 2.10 สร้างไฟล์ Certificate | ไดเร็กทอรี่ `certs` ทั้งไดเร็กทอรี่ ด้วย `tar` และ `mods-available/eap-eduroam` |
| 3.5 ลงทะเบียนอุปกรณ์เครือข่ายของสถาบัน | `clients-local.conf` |
| 3.6 สิ่งที่ต้องตรวจสอบและทบทวน | `proxy-eduroam.conf` และ `sites-available/eduroam` |
| 4.4 สิ่งที่ต้องตรวจสอบและทบทวน | `proxy-eduroam.conf` และ `clients-eduroam.conf` |
| 5.8 สิ่งที่ต้องตรวจสอบและทบทวน | `sites-available/eduroam-inner-tunnel` · `mods-available/ldap-eduroam` · `certs/ldap-ca.pem` |
| 6.7 สิ่งที่ต้องตรวจสอบและทบทวน | `sites-available/eduroam-inner-tunnel` · `mods-available/sql-eduroam` · `mods-config/sql/main/mysql/queries-eduroam.conf` |
| 7.10 สิ่งที่ต้องตรวจสอบและทบทวน | `proxy-eduroam.conf` และ `sites-available/eduroam` |
| 8.3 การรับเครื่องให้บริการย่อย | `proxy-local.conf` และ `clients-local.conf` |

ค่าที่ **ไม่ต้อง** ให้เหมือนกันคือ `STATUS_SECRET` เพราะใช้เฉพาะการขอสถิติที่ `127.0.0.1` ของเครื่องตัวเอง และ `CREATE_CERTS` ซึ่งเป็น `yes` ที่เครื่องแรกและ `no` ที่เครื่องอื่น

หลังสำเนาทุกครั้ง ให้รัน `./script-fix-permissions` แล้ว `freeradius -XC` ที่เครื่องปลายทางเสมอ


#### 8.1.4 ทำที่ radius1

ติดตั้งตามคู่มือทุกขั้นตอนตามปกติ ไม่มีอะไรต่างจากการมีเครื่องเดียว สคริปต์ออกใบรับรองให้ในหัวข้อ 2.8 ตามปกติ

เมื่อเสร็จแล้วตรวจว่ามี site.conf และไดเร็กทอรี่ certs ที่มีใบรับรองครบ (ca.pem, ca.key, server.pem)

```
# on radius1
ls -l /etc/freeradius/3.0/site.conf
ls -l /etc/freeradius/3.0/certs
```

#### 8.1.5 ทำที่ radius2

แตกชุดคอนฟิกลง /etc/freeradius/3.0 ด้วยไฟล์ .tar.gz **ไฟล์เดียวกับที่ใช้ที่ radius1** แล้วทำตามคู่มือเหมือนเดิม ยกเว้นสองหัวข้อที่เปลี่ยนไปดังนี้

**แทนหัวข้อ 2.7 เตรียมไฟล์ site.conf** ไม่ต้องกรอก site.conf ใหม่ ให้สำเนาจาก radius1 มาทั้งไฟล์

ไฟล์ site.conf ไม่มีค่าใดที่ผูกกับตัวเครื่อง ไม่มีที่อยู่ไอพีของตัวเองและไม่มีชื่อโฮสต์ จึงใช้ไฟล์เดียวกันได้ทุกเครื่องของ realm ค่าเดียวที่ควรแก้หลังสำเนาคือ `CREATE_CERTS=no`

**แทนหัวข้อ 2.10 สร้างไฟล์ Certificate** ไม่ต้องให้สคริปต์ออกใบรับรองที่ radius2 ให้สำเนาไดเร็กทอรี่ `certs` จาก radius1 มาแทน

>! **ต้องสำเนา `certs` มาก่อนรัน `./script-generate` เสมอ**
>!
>! ถ้ารันสคริปต์ก่อน เครื่องนี้จะได้ CA และใบรับรองคนละใบกับ radius1 ทันที เพราะสคริปต์เห็นว่ายังไม่มี `certs/server.pem` ก็จะออกใบให้
>!
>! ตั้ง `CREATE_CERTS=no` ใน `site.conf` ของเครื่องนี้ไว้อีกชั้นหนึ่ง แล้วสคริปต์จะไม่ออกใบรับรองให้ไม่ว่าลำดับจะสลับหรือไม่

```
# on radius2
cd /etc/freeradius/3.0

scp root@radius1.uxx.ac.th:/etc/freeradius/3.0/site.conf .
chmod 600 site.conf
sed -i 's/^CREATE_CERTS=.*/CREATE_CERTS=no/' site.conf

ssh root@radius1.uxx.ac.th "tar cf - -C /etc/freeradius/3.0 certs" | \
    tar xf - -C /etc/freeradius/3.0

./script-generate
./script-fix-permissions
freeradius -XC
```

สำเนาทั้งไดเร็กทอรี่ certs เพื่อให้ไฟล์ที่ใช้ออกใบรับรอง (ca.key, ไฟล์ .cnf, index.txt, serial และ passwords.mk) ไปอยู่ทุกเครื่องด้วย ต่ออายุใบรับรองที่เครื่องใดก็ได้ และถ้าเผลอรัน bash bootstrap ที่ radius2 ก็จะไม่สร้างใบใหม่

**ต้องสำเนาด้วย tar ตามคำสั่งข้างบน ไม่ใช้ scp ทีละไฟล์** เพราะ tar คงเวลาของไฟล์ไว้ ไฟล์ Makefile ของ certs ตัดสินจากเวลาของไฟล์ ถ้าไฟล์ .cnf ใหม่กว่าใบรับรอง bash bootstrap จะสร้าง CA และใบรับรองเซิร์ฟเวอร์ใบใหม่ทันที ตรวจได้ด้วยคำสั่งนี้ ต้องขึ้นว่า is up to date และไม่มีคำสั่ง openssl

```
cd /etc/freeradius/3.0/certs
make -n ca.pem server.pem
--------
make: 'ca.pem' is up to date.
make: 'server.pem' is up to date.
```

ทุกเครื่องจึงมีกุญแจของ CA ด้วย ./script-fix-permissions ตั้งไฟล์ `*.key`, `*.p12` และ `passwords.mk` ใน certs เป็น 600 อ่านได้เฉพาะ root ตัวเดมอนอ่านเพียง server.pem และ ca.pem

ต้องรัน ./script-fix-permissions หลังสำเนาทุกครั้ง เพราะไฟล์ที่ข้ามเครื่องมาจะมีเจ้าของและสิทธิ์ไม่ถูกต้อง อาการถ้าลืมคือ freeradius เริ่มบริการไม่ได้ และขึ้นข้อความ rlm_eap_tls: Failed initializing SSL context

ส่วน symlink ใน `sites-enabled` และ `mods-enabled` สคริปต์ทำให้เองที่เครื่องนี้แล้วเพราะอ่านค่าจาก `site.conf` ไฟล์เดียวกัน หัวข้อที่เหลือทำตามคู่มือตามปกติทุกข้อ

#### 8.1.6 ตรวจว่าทั้งสองเครื่องใช้ใบเดียวกันจริง

รันคำสั่งเดียวกันนี้ที่ radius1 และที่ radius2 ผลที่ได้ต้องตรงกันทุกตัวอักษร

```
openssl x509 -in /etc/freeradius/3.0/certs/server.pem -noout -fingerprint -sha256
```

**ต้องเทียบด้วยลายนิ้วมือเท่านั้น** ชื่อที่ปรากฏในใบรับรองจะเหมือนกันอยู่แล้วแม้เป็นคนละใบ และ ./script-check ก็จะขึ้นว่าผ่านทั้งสองเครื่อง การดูชื่อหรือดูผลตรวจจึงบอกไม่ได้ว่าเป็นใบเดียวกันหรือไม่

เหตุผลที่ต้องเป็นใบเดียวกันคืออุปกรณ์ของผู้ใช้จำใบรับรองที่เคยยอมรับไว้ ถ้าสองเครื่องใช้คนละใบ ผู้ใช้จะถูกถามยืนยันใหม่หรือเชื่อมต่อไม่ได้เป็นบางครั้ง ซึ่งหาสาเหตุยากมาก

#### 8.1.7 เรื่องที่ต้องทำเพิ่มเมื่อมีหลายเครื่อง

ชุดคอนฟิกต้องเป็นรุ่นเดียวกันทุกเครื่อง เทียบได้ด้วยไฟล์ VERSION

```
cat /etc/freeradius/3.0/VERSION
```

และต้องลงทะเบียนกับผู้ดูแล eduroam-TH **ทุกเครื่อง ไม่ใช่เฉพาะ radius1** เพราะคำขอของผู้ใช้สถาบันที่โรมมิ่งอยู่ที่อื่นจะเข้ามาที่เครื่องใดก็ได้ ถ้าลงทะเบียนไว้เครื่องเดียว ผู้ใช้จะใช้งานไม่ได้เป็นบางครั้ง สิ่งที่ต้องแจ้งคือชื่อ realm และหมายเลขไอพีของทุกเครื่อง

เมื่อต้องเปลี่ยน shared secret หรือเปลี่ยนใบรับรองในภายหลัง ต้องทำให้ตรงกันทุกเครื่องด้วยวิธีเดียวกันนี้ คือแก้ที่ radius1 แล้วสำเนาไป ไม่ใช่แก้แยกทีละเครื่อง

### 8.2 การเก็บบันทึกการเข้าใช้งานลงฐานข้อมูลเพื่อทำสถิติ

หัวข้อนี้ไม่เกี่ยวกับการเลือกแหล่งบัญชีผู้ใช้ในหัวข้อ 3.7 และบทที่ 5 ถึง 7 เปิดใช้ได้ไม่ว่าบัญชีผู้ใช้จะอยู่ในไฟล์ LDAP MySQL หรือ Microsoft NPS และไม่ได้มาแทนการบันทึกลงไฟล์ในหัวข้อ 9.5 ซึ่งยังทำงานอยู่เสมอ

การบันทึกสองแบบนี้ทำคนละหน้าที่ ไฟล์ detail เก็บทุกแอตทริบิวต์ของทุกคำขอ เหมาะกับการไล่ปัญหาและการสืบหาผู้ใช้ที่ใช้งานไม่เหมาะสม แต่ไฟล์ใหญ่และค้นยาก ส่วนตารางในฐานข้อมูลเก็บเฉพาะช่องที่ใช้ทำสถิติ จึงเล็ก ค้นได้ด้วยคำสั่ง SQL และเก็บย้อนหลังได้นานโดยไม่เปลืองพื้นที่

สิ่งที่ได้จากตารางนี้คือการตอบคำถามสามข้อที่ผู้ดูแลระบบมักต้องรายงาน

- บุคลากรของสถาบันไปใช้งาน eduroam ที่สถาบันใดบ้าง มากน้อยเพียงใด
- มีผู้มาเยือนจากสถาบันใดเข้ามาใช้งานเครือข่ายของเราบ้าง
- บุคลากรของสถาบันใช้งานเครือข่ายของตนเองมากน้อยเพียงใด ใครใช้ล่าสุดเมื่อไร และมีบัญชีใดยืนยันตัวตนไม่ผ่านบ่อยผิดปกติ

สิ่งที่ตารางนี้ตอบไม่ได้คือการระบุตัวบุคคลของผู้มาเยือน เพราะตามมาตรฐานของ eduroam ชื่อผู้ใช้ที่ส่งมาถึงเครื่องของเราในชั้นนอกมักเป็นชื่อนิรนาม ส่วนชื่อจริงปรากฏเฉพาะที่สถาบันต้นทางซึ่งเป็นผู้ยืนยันตัวตน สถิติของผู้มาเยือนจึงนับเป็นรายสถาบันและนับจำนวนอุปกรณ์ ไม่ใช่นับรายคน

ค่าปริยายของชุดคอนฟิกนี้คือไม่เปิดการเก็บ สถาบันที่มีผู้ใช้จำนวนมากควรประเมินภาระของฐานข้อมูลก่อนเปิด โดยคำนวณคร่าว ๆ ได้ว่าหนึ่งแถวใช้พื้นที่ประมาณ 200 ไบต์ ยังไม่รวมดัชนี และได้หนึ่งแถวต่อการยืนยันตัวตนหนึ่งครั้ง

ฐานข้อมูลที่ล่มไม่ทำให้ผู้ใช้ยืนยันตัวตนไม่ผ่าน ระหว่างนั้นผู้ใช้ยังใช้งานได้ตามปกติ เพียงแต่ไม่มีแถวบันทึกของช่วงเวลาดังกล่าว

ถ้า realm มีเซิร์ฟเวอร์หลายเครื่อง ต้องทำหัวข้อนี้และตั้ง `ACCESS_LOG` ให้ตรงกันทุกเครื่อง ไม่เช่นนั้นสถิติจะไม่ครบเพราะบางเครื่องไม่บันทึก

#### 8.2.1 ติดตั้งแพคเกจและสร้างตาราง

```
apt install freeradius-mysql mariadb-client -y
```

สร้างตารางในฐานข้อมูลเดียวกับที่ระบุไว้ใน `SQL_DB` ของไฟล์ `site.conf` ตัวอย่างในหัวข้อนี้ใช้ชื่อ `radius` ถ้าตั้งชื่ออื่นให้เปลี่ยนตาม

```
CREATE TABLE eduroam_access (
  id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  access_time     DATETIME     NOT NULL,
  direction       ENUM('local','roaming','visitor')      NOT NULL,
  result          ENUM('Access-Accept','Access-Reject')  NOT NULL,
  outer_user      VARCHAR(253) NOT NULL DEFAULT '',
  inner_user      VARCHAR(253) NOT NULL DEFAULT '',
  realm           VARCHAR(253) NOT NULL DEFAULT '',
  src_ip          VARCHAR(45)  NOT NULL DEFAULT '',
  operator_name   VARCHAR(253) NOT NULL DEFAULT '',
  calling_station VARCHAR(64)  NOT NULL DEFAULT '',
  called_station  VARCHAR(253) NOT NULL DEFAULT '',
  PRIMARY KEY (id),
  KEY k_time     (access_time),
  KEY k_dir_time (direction, access_time),
  KEY k_inner    (inner_user, access_time),
  KEY k_realm    (realm, access_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

แล้วให้สิทธิ์บัญชีที่ freeradius ใช้ ซึ่งคือ `SQL_LOGIN` ใน `site.conf` host ในคำสั่งต้องตรงกับค่า `SQL_SERVER` ตามหัวข้อ 6.1 ตัวอย่างใช้ `127.0.0.1` ถ้าใช้ `SQL_SERVER=localhost` ให้เปลี่ยนเป็น `localhost` ถ้าฐานข้อมูลอยู่คนละเครื่อง ให้เปลี่ยนเป็นที่อยู่ของ RADIUS Server สิทธิ์ INSERT ใช้บันทึก ส่วน SELECT ใช้กับ `script-check`

```
CREATE USER IF NOT EXISTS 'radius'@'127.0.0.1' IDENTIFIED BY '<password_of_database_user>';
GRANT SELECT, INSERT ON radius.eduroam_access TO 'radius'@'127.0.0.1';
```

ความหมายของช่อง `direction` คือประเภทของการเข้าใช้งาน ซึ่ง RADIUS Server เป็นผู้ตัดสินให้เองจากที่มาของคำขอและ realm ของผู้ใช้

| ค่า | หมายความว่า |
|---|---|
| local | บุคลากรของสถาบันใช้งานเครือข่ายของสถาบันเอง |
| roaming | บุคลากรของสถาบันไปใช้งานที่สถาบันอื่น |
| visitor | ผู้มาเยือนจากสถาบันอื่นเข้ามาใช้งานเครือข่ายของสถาบัน |

ช่อง `operator_name` คือรหัสของสถาบันที่บุคลากรไปใช้งาน ใช้กับแถวประเภท `roaming` ส่วนช่อง `realm` คือสถาบันต้นทางของผู้มาเยือน ใช้กับแถวประเภท `visitor`

ช่อง `outer_user` คือชื่อชั้นนอกซึ่งมักเป็นชื่อนิรนาม ส่วน `inner_user` คือชื่อจริงที่ใช้ยืนยันตัวตน มีค่าเมื่อ RADIUS Server เครื่องนี้เป็นผู้ตรวจรหัสผ่านเอง จึงว่างเสมอในแถวประเภท `visitor` และอาจว่างเมื่อส่งต่อไปตรวจที่ Microsoft NPS หรือเซิร์ฟเวอร์ของ Sub-Realm

ถ้าเปิดใช้ `persist_dir` ในส่วน cache ของ `mods-available/eap-eduroam` (ค่าปริยายไม่เปิด) การเชื่อมต่อซ้ำของอุปกรณ์เดิมจะไม่ตรวจรหัสผ่านใหม่ แถวของการเชื่อมต่อซ้ำจึงไม่มี `inner_user` และสถิติรายคนจะต่ำกว่าจริง

ชื่อผู้ใช้ที่ไม่มี realm หรือพิมพ์ realm ผิดจากเครือข่ายของสถาบัน จะถูกบันทึกเป็น `visitor` ที่ผลเป็น Access-Reject เพราะระบุสถาบันไม่ได้

#### 8.2.2 กรอกค่าใน site.conf

```
ACCESS_LOG=sql
```

ถ้า site.conf มาจากรุ่นก่อน 2026-12-15 จะยังไม่มีบรรทัดนี้ ให้เพิ่มเอง

ถ้า `BACKEND` ไม่มี `sql` ต้องกรอกชุดค่าของฐานข้อมูลเพิ่มด้วย เพราะเดิมค่าเหล่านี้ใช้เฉพาะตอนที่บัญชีผู้ใช้อยู่ใน MySQL

```
SQL_SERVER=127.0.0.1
SQL_LOGIN=<database_user>
SQL_PASSWORD=<password_of_database_user>
SQL_DB=radius
```

#### 8.2.3 รันสคริปต์ซ้ำ

```
cd /etc/freeradius/3.0
./script-generate
./script-fix-permissions
freeradius -XC
systemctl restart freeradius
```

สคริปต์จะเขียนไฟล์ `eduroam-access.conf` ให้ใหม่ เปิดโมดูล `sql-eduroam` ให้ และใส่คำสั่งบันทึกลงใน `mods-config/sql/main/mysql/queries-eduroam.conf` ให้เอง ไม่ต้องแก้ไฟล์เหล่านี้ด้วยมือ การเปิดโมดูลนี้ใช้เพื่อบันทึกเท่านั้น ไม่ได้ทำให้ระบบไปค้นบัญชีผู้ใช้ใน MySQL

> **หมายเหตุ** ไฟล์ `eduroam-access.conf` เป็นไฟล์ที่สคริปต์เขียนทั้งไฟล์ ถ้าแก้ด้วยมือ สคริปต์จะหยุดทำงานในครั้งถัดไป การปรับเปลี่ยนใด ๆ ให้ทำที่ `site.conf` แล้วรันสคริปต์ซ้ำ

#### 8.2.4 ตรวจว่าบันทึกจริง

ยิงทดสอบหนึ่งครั้งตามหัวข้อ 3.4 ทั้งแบบรหัสผ่านถูกและรหัสผ่านผิด แล้วตรวจ

```
./script-check
mysql radius -e "SELECT access_time, direction, result, \
  inner_user, realm FROM eduroam_access ORDER BY id DESC LIMIT 5;"
```

ควรเห็นทั้งแถวที่ผ่านและแถวที่ถูกปฏิเสธตรงกับการทดสอบที่เพิ่งยิงไป และ `script-check` ควรรายงานจำนวนแถวกับวันที่ของแถวล่าสุด ถ้าไม่มีแถวใหม่ ให้ดูข้อความที่ขึ้นต้นด้วย rlm_sql ใน /var/log/freeradius/radius.log

อักขระพิเศษในชื่อ SSID หรือชื่อผู้ใช้จะถูกเก็บเป็นรหัส เช่น `'` เก็บเป็น `=27` เพื่อป้องกันการแทรกคำสั่ง SQL

#### 8.2.5 คำสั่งค้นสำหรับสถิติสามแบบ

เปลี่ยนวันที่ในตัวอย่างเป็นช่วงเวลาที่ต้องการ

```
-- our staff visiting other institutions, by institution visited
SELECT operator_name, COUNT(*) AS attempts, COUNT(DISTINCT inner_user) AS users
FROM eduroam_access
WHERE direction = 'roaming' AND result = 'Access-Accept'
  AND access_time >= '2026-12-01' AND access_time < '2027-01-01'
GROUP BY operator_name ORDER BY attempts DESC;

-- guests on our network, by home institution
SELECT realm, COUNT(*) AS attempts, COUNT(DISTINCT calling_station) AS devices
FROM eduroam_access
WHERE direction = 'visitor' AND result = 'Access-Accept'
  AND access_time >= '2026-12-01' AND access_time < '2027-01-01'
GROUP BY realm ORDER BY attempts DESC;

-- our staff on our own network, per person
SELECT inner_user, COUNT(*) AS attempts, MAX(access_time) AS last_seen
FROM eduroam_access
WHERE direction = 'local' AND result = 'Access-Accept'
  AND access_time >= '2026-12-01' AND access_time < '2027-01-01'
GROUP BY inner_user ORDER BY attempts DESC;
```

คำสั่งที่ใช้บ่อยอีกคำสั่งหนึ่งคือการหาบัญชีที่ยืนยันตัวตนไม่ผ่านบ่อยผิดปกติ ซึ่งมักมาจากอุปกรณ์ที่ยังจำรหัสผ่านเก่าไว้

```
SELECT inner_user, calling_station, COUNT(*) AS failures
FROM eduroam_access
WHERE result = 'Access-Reject' AND direction <> 'visitor'
  AND access_time >= '2026-12-01'
GROUP BY inner_user, calling_station
HAVING failures >= 10 ORDER BY failures DESC;
```

#### 8.2.6 นโยบายการเก็บข้อมูล

ตารางนี้โตขึ้นเรื่อย ๆ จึงควรกำหนดระยะเก็บตามนโยบายของสถาบันแล้วลบส่วนที่เกินตามรอบ เช่นเก็บย้อนหลังสามปี ใช้บัญชีผู้ดูแลฐานข้อมูล เพราะบัญชีของ freeradius ไม่มีสิทธิ์ลบ

```
DELETE FROM eduroam_access WHERE access_time < NOW() - INTERVAL 3 YEAR;
```

สถาบันที่มีผู้ใช้จำนวนมากและต้องการเก็บย้อนหลังนาน ควรศึกษาการแบ่ง partition ของตารางตามเดือน และการสรุปข้อมูลลงตารางสรุปเพิ่มเติม ซึ่งอยู่นอกขอบเขตของคู่มือนี้

ส่วนไฟล์ detail ในหัวข้อ 9.5 ยังต้องตั้ง logrotate หรือลบไฟล์เก่าตามเดิม การเปิดการเก็บลงฐานข้อมูลไม่ได้ลดการเขียนไฟล์เหล่านั้น

#### 8.2.7 ปิดการเก็บ

ตั้ง `ACCESS_LOG=none` ใน `site.conf` แล้วรันสคริปต์ซ้ำ ถ้าไม่ได้ใช้บัญชีผู้ใช้จาก MySQL ให้ปิดโมดูลด้วย `rm mods-enabled/sql-eduroam` แล้วรีสตาร์ตบริการ ข้อมูลเดิมในตารางยังอยู่ ถ้าต้องการลบตารางด้วยให้ `DROP TABLE eduroam_access` เอง สคริปต์ไม่แตะฐานข้อมูล

#### 8.2.8 อัปเกรดตารางที่สร้างด้วยรุ่นก่อน 2026-12-19b

ตั้งแต่รุ่น 2026-12-19b ค่าในช่อง `direction` เปลี่ยนจาก `roam-out` เป็น `roaming` และจาก `roam-in` เป็น `visitor` ส่วน `local` คงเดิม สถาบันที่สร้างตารางด้วยรุ่นก่อนหน้าต้องปรับตารางตามสามขั้นนี้ ใช้บัญชีผู้ดูแลฐานข้อมูล และถ้าใช้ฐานข้อมูลแบบ replication ให้รันที่เครื่องเดียว

ขั้นที่หนึ่ง ก่อนอัปเกรดชุดคอนฟิก ให้ขยายช่องให้รับทั้งค่าเก่าและค่าใหม่

```
ALTER TABLE eduroam_access
  MODIFY direction ENUM('local','roam-out','roam-in','roaming','visitor') NOT NULL;
```

ขั้นที่สอง อัปเกรดชุดคอนฟิกตามหัวข้อ 9.12 ให้ครบทุกเครื่อง แล้วแปลงแถวเก่า คำสั่งนี้รันซ้ำได้

```
UPDATE eduroam_access SET direction = 'roaming' WHERE direction = 'roam-out';
UPDATE eduroam_access SET direction = 'visitor' WHERE direction = 'roam-in';
SELECT direction, COUNT(*) FROM eduroam_access GROUP BY direction;
```

ขั้นที่สาม เมื่อผลของคำสั่งสุดท้ายไม่มี `roam-out` และ `roam-in` เหลือแล้ว ให้หดช่องกลับเหลือสามค่า

```
ALTER TABLE eduroam_access
  MODIFY direction ENUM('local','roaming','visitor') NOT NULL;
```

>! **ห้ามทำขั้นที่สามก่อนอัปเกรดชุดคอนฟิกครบทุกเครื่อง** เครื่องที่ยังเป็นรุ่นเก่าจะบันทึกค่าเก่าซึ่งตารางไม่รับแล้ว และเพราะชุดคอนฟิกตั้งให้การยืนยันตัวตนไม่ล้มเมื่อฐานข้อมูลมีปัญหา ผู้ใช้จึงยังเข้าใช้งานได้ตามปกติ แต่แถวนั้นหายไปโดยไม่มีอะไรเตือน นอกจากข้อความใน `radius.log`

### 8.3 การรับเครื่องให้บริการย่อย (Sub-Realm) ของสถาบัน
หัวข้อนี้ว่าด้วยการตั้งค่า **ฝั่ง realm หลัก** เพื่อรับคำขอจากเครื่องให้บริการย่อยของสถาบัน เช่นคณะหรือหน่วยงานที่มี RADIUS server ของตัวเองและมี realm ย่อยเป็นของตัวเอง

ส่วนการติดตั้งเครื่องให้บริการย่อยเอง อยู่ในคู่มือการติดตั้ง RADIUS server สำหรับเครื่องให้บริการย่อย (Sub-Realm) ซึ่งเป็นอีกเล่มหนึ่ง

ค่าที่ต้องเพิ่มที่ฝั่ง realm หลักมีสองจุด และ **ทั้งสองจุดอยู่ในไฟล์ของสถาบันที่สคริปต์ไม่เขียนทับ** จึงรัน `./script-generate` ซ้ำได้ตามปกติตลอดไปโดยที่ค่าที่เพิ่มไว้ไม่หาย

**จุดที่หนึ่ง** เพิ่มบล็อก `home_server` `home_server_pool` และ `realm` ของ sub-realm ลงใน `proxy-local.conf`

```
cd /etc/freeradius/3.0
nano proxy-local.conf
```

**จุดที่สอง** เพิ่มรายการไคลเอนต์ของเครื่องให้บริการย่อยลงใน `clients-local.conf` โดยใช้ shared secret ค่าเดียวกับที่ตั้งไว้ในจุดที่หนึ่ง

```
nano clients-local.conf
```

ทั้งสองไฟล์มีตัวอย่างที่ใส่ realm จริงของสถาบันไว้ให้แล้ว คัดลอกแล้วเอาเครื่องหมาย `#` ออก จากนั้นกรอกที่อยู่และ secret

```
./script-fix-permissions
freeradius -XC
systemctl restart freeradius
```

ถ้าผู้ใช้ของ sub-realm ยืนยันตัวตนไม่ผ่านและใน `freeradius -X` ขึ้นข้อความ `Unknown sub-realm` ให้ตรวจว่าชื่อ realm ใน `proxy-local.conf` สะกดตรงกับที่เครื่องให้บริการย่อยส่งมาจริง

### 8.4 ใช้บัญชีผู้ใช้จากหลายแหล่งพร้อมกัน

สถาบันที่มีบัญชีผู้ใช้กระจายอยู่หลายที่ เช่น บุคลากรอยู่ใน LDAP ส่วนบัญชีของแขกหรือบัญชีชั่วคราวอยู่ใน MySQL ตั้งให้ค้นหลายแหล่งตามลำดับได้ โดยไม่ต้องรวมข้อมูลเข้าด้วยกันก่อน

**ใส่ทุกแหล่งที่ใช้ลงใน `BACKEND` คั่นด้วยจุลภาค แล้วรันสคริปต์ เท่านั้น**

```
nano /etc/freeradius/3.0/site.conf
--------
BACKEND=files,sql
```

```
cd /etc/freeradius/3.0
./script-generate
./script-fix-permissions
freeradius -XC
```

สคริปต์เปิดบล็อกของแหล่งที่ระบุใน `sites-available/eduroam-inner-tunnel` ปิดบล็อกของแหล่งที่ไม่ได้ระบุ และทำ symlink ของโมดูลให้ครบ **ไม่ต้องแก้ไฟล์ inner tunnel ด้วยมือ** เพราะถ้าแก้ไว้ สคริปต์จะปรับกลับให้ตรงกับ `BACKEND` ในการรันครั้งถัดไป

ผลที่ได้ในไฟล์ inner tunnel เมื่อตั้ง `BACKEND=files,sql`

```
nano sites-available/eduroam-inner-tunnel
--------
		group {
			#
			#  Read the 'users-eduroam' file.
			files-eduroam {
				# return if match
				ok = return
				updated = return
			}

			#
			#  for MySQL or sql module.
			sql-eduroam {
				# return if match
				ok = return
				updated = return
			}

			#
			#  for LDAP module.
			#ldap-eduroam {
			#	# return if match
			#	ok = return
			#	updated = return
			#}

			#
			# return reject if not match any modules.
			notfound = reject
		}
```

**ลำดับการค้นตายตัวเป็น `files` แล้ว `sql` แล้ว `ldap` เสมอ** ไม่ว่าจะเขียนเรียงกันอย่างไรใน `BACKEND` เพราะแหล่งที่อยู่ในเครื่องนี้ตอบเร็วกว่าแหล่งที่อยู่ข้ามเครื่อง ถ้า LDAP server ช้าหรือไม่ตอบ ผู้ใช้ที่พบในแหล่งก่อนหน้าจะไม่ได้รับผลกระทบ

สคริปต์พิมพ์ลำดับที่ใช้จริงออกมาในขั้นที่ 1 ของรายงาน จึงตรวจได้ทันทีว่าระบบเข้าใจตรงกับที่ตั้งใจ

```
[1/7] Reading site.conf
      accounts from   files, sql (searched in this order)
```

แหล่งแรกที่พบบัญชีจะหยุดการค้น แหล่งที่เหลือไม่ถูกถาม ถ้าไม่พบในแหล่งใดเลยจึงปฏิเสธ

>! **ทุกแหล่งที่ใส่ใน `BACKEND` ต้องกรอกค่าใน `site.conf` ให้ครบ**
>!
>! LDAP ต้องมี `LDAP_SERVER` `LDAP_IDENTITY` `LDAP_PASSWORD` และ `LDAP_BASEDN` ส่วน MySQL ต้องมี `SQL_LOGIN` และ `SQL_PASSWORD` โดย `SQL_SERVER` กับ `SQL_DB` มีค่าตั้งต้นมาให้แล้วจึงไม่นับ
>!
>! **กรอกค่าของแหล่งใดไว้ไม่ครบหมวด สคริปต์จะหยุดทำงาน แม้ยังไม่ได้ใส่แหล่งนั้นใน `BACKEND` ก็ตาม** เพราะค่าที่กรอกไว้จะถูกนำไปเขียนลงไฟล์โมดูลเสมอ การกรอกไม่ครบจึงได้ไฟล์โมดูลที่ชี้ไปไม่ครบ ซึ่งจะหาสาเหตุยากเมื่อเปิดใช้ภายหลัง
>!
>! ถ้ายังไม่ต้องการใช้แหล่งนั้น **ให้ลบค่าที่กรอกไว้ออกให้หมดทั้งหมวด** อย่าเหลือไว้บางช่อง

**ติดตั้งแพคเกจของแหล่งที่เพิ่มเข้ามาให้ครบก่อน** ไม่เช่นนั้น `freeradius -XC` จะไม่ผ่าน เพราะโมดูลที่เปิดใช้หาไลบรารีไม่เจอ

```
apt-get install freeradius-mysql
apt-get install freeradius-ldap
```

กรณี LDAP ต้องมีไฟล์ `certs/ldap-ca.pem` ซึ่งเป็นใบรับรองของ CA ที่ออกให้ LDAP server ด้วย ตามหัวข้อ 5.4

>! **ห้ามใช้ `ldap-eduroam` ชี้ไปที่ Active Directory ในการค้นหลายแหล่ง**
>!
>! AD ไม่ยอมให้อ่านรหัสผ่านออกมาทาง LDAP เพราะแอททริบิวต์ `unicodePwd` เขียนได้อย่างเดียว อ่านไม่ได้ โมดูลจึงพบบัญชีแต่ไม่ได้รหัสผ่านมาด้วย
>!
>! ผลคือโมดูลหยุดการค้นทันทีเพราะถือว่าพบบัญชีแล้ว **แหล่งถัดไปจะไม่ถูกค้นเลย** จากนั้นขั้นยืนยันตัวตนไม่มีรหัสผ่านให้เทียบ จึงปฏิเสธด้วยข้อความ `FAILED: No NT/LM-Password` ทั้งที่บัญชีมีอยู่จริงและผู้ใช้กรอกรหัสผ่านถูก อาการนี้วินิจฉัยยาก เพราะดูเหมือนรหัสผ่านผิด ไม่เหมือนคอนฟิกผิด
>!
>! **ถ้าบัญชีผู้ใช้อยู่ใน Active Directory ให้ใช้ Microsoft NPS ตามบทที่ 7 แทน** ซึ่งเป็นวิธีที่ไมโครซอฟท์รองรับ และเป็นเหตุผลที่บทที่ 7 มีอยู่ ทั้งนี้ `nps` ใส่ร่วมกับแหล่งอื่นใน `BACKEND` ไม่ได้ ดูหัวข้อ 3.7

## 9. การตรวจวิเคราะห์และการบำรุงรักษา

การทำงานของ RADIUS Server นั้น จะมีการรับข้อมูลการร้องขอการเข้าถึง (Access-Request) จากภายนอก และส่งต่อเป็นลำดับขั้นการทำงานตามลำดับที่ประกาศไว้ในไฟล์คุณสมบัติ โดยลำดับขั้นสำคัญจะอยู่ในไฟล์ไซต์ที่ประกาศใช้ ประกอบด้วยไฟล์ sites-enabled/eduroam และไฟล์ sites-enabled/eduroam-inner-tunnel

เมื่อ RADIUS Server ได้รับการร้องขอ จะนำข้อมูลการร้องขอเข้าไปประมวลผลตามขั้นตอนในไฟล์ sites-enabled/eduroam เป็นไฟล์แรก และอาจส่งต่อไปยังการประมวลผลภายในในไฟล์ sites-enabled/eduroam-inner-tunnel หรือส่งต่อไปยัง RADIUS Server เครื่องถัดไป

### 9.1 การเขียนภาษา unlang ใช้ใน RADIUS Server

ผู้ใช้สามารถเขียนภาษา unlang เพื่อประมวลผลข้อมูลและตัดสินใจการทำงานได้  เช่น เขียนเพื่อการตรวจสอบรูปแบบบัญชีผู้ใช้ให้เหมาะสม หรือเป็นไปตามกฎของการใช้บริการ eduroam เป็นต้น

รูปแบบของภาษา unlang จะใกล้เคียงกับภาษา C สามารถเขียนให้มีการตรวจสอบค่าหรือตัวแปร กำหนดเส้นทางการทำงานตามรูปแบบของภาษาโปรแกรม และกำหนดผลการทำงาน สามารถเขียนภาษา unlang ได้ในส่วนการประมวลข้อมูล เช่น authrize {}, authenticate {} เป็นต้น

ตัวแปรของภาษา unlang จะเป็นตัวแปรภายใน ไม่สามารถประกาศขึ้นเองได้ ตัวแปรที่เกิดขึ้น จะขึ้นกับ 3 ส่วนคือ ส่วนของการทำงานของโมดูล จากการกำหนดเป็น Attribute ในไฟล์ dictionary และสิ่งที่ลูกข่ายส่งเข้ามาขณะร้องขอบริการ

การกำหนดค่าให้ตัวแปร ใช้ใน section ชื่อ update ใน 3 ตำแหน่ง control, request และ response ตัวอย่าง เช่น

```
update request {
	User-Name := "login_name"
}
update control {
	Proxy-To-Realm := "LOCAL"
}
update response {
	Operator-Name := "1abc.ac.th"
}
```

การอ้างถึงตัวแปร ใช้รูปแบบ %{Variable-Name} เช่น ไม่ต้องดำเนินการใน section ใดๆ เช่น

```
if(&User-Name =~ /rmuti.ac.th$/ ) {
reject
}
```

ตัวกระทำในภาษา unlang มีเช่นเดียวกับโปรแกรมภาษา C แต่มีความยืดหยุ่นกว่า เช่น

การเปรียบเทียบ

```
(!foo) 		Negation
(foo || bar) Or
(foo && bar) And
(foo == bar)  Equal
(foo != bar)  Not equal
(foo =~ bar) Regular expression (match)
(foo !~ bar) Negate regular expression (not match)
(foo < bar)  Less than
(foo > bar)  More than
```

การกำหนดค่า

foo = “value” Add the attribute to the list, if and only if an attribute of the same name is not already present in that list.

foo := “value” Add the attribute to the list. If any attribute of the same name is already present in that list, its value is replaced with the value of the current attribute.

foo += “value” Add the attribute to the tail of the list, even if attributes of the same name are already present in the list. When the right hand side of the expression resolves to multiple values, it means add all values to the tail of the list.

ตัวอย่างตัวแปรที่มักมีการอ้างถึง สามารถดูได้จากการรันโปรแกรมแบบ Debug เช่น

การร้องขอ (Request)

```
Received Access-Request Id 0 from 127.0.0.1:59868 to ...
    	User-Name = 'user@rmuti.ac.th'
    	NAS-IP-Address = 127.0.0.1
    	Calling-Station-Id = '70-6F-6C-69-73-68'
    	Framed-MTU = 1400
    	NAS-Port-Type = Wireless-802.11
```

การตอบกลับ (Response)

```
Sending Access-Challenge Id 0 from 127.0.0.1:1812 to ...
    	EAP-Message = 0x010100061920
    	Message-Authenticator = 0x000000000000000000...
```

```
Sending Access-Accept Id 9 from 127.0.0.1:1812 to ...
    	User-Name := 'user@rmuti.ac.th'
    	EAP-Message = 0x03090004
    	Message-Authenticator = 0x000000000000000000...
```

การกำหนดเส้นทางการไหลของโปรแกรม สามารถใช้การกระทำแบบเลือกทางพื้นฐาน คือ if else elseif ได้ เช่น

```
if(&User-Name =~ /rmuti.ac.th$/ ) {
update control {
Proxy-To-Realm := LOCAL
}
}
else {
update request {
Realm := "eduroam"
}
}
```

### 9.2 การคัดกรองบัญชีผู้ใช้ที่ไม่เหมาะสม

ไฟล์ eduroam-realm-checks.conf ฉบับปัจจุบันแบ่งเป็นสามหมวด

หมวดที่หนึ่ง ความถูกต้องเชิงโครงสร้างของ NAI ใช้กับคำขอทุกทิศทาง ครอบคลุมกรณีไม่มี realm รวมถึงรูปแบบ DOMAIN\user ของวินโดวส์ กรณีมีเครื่องหมาย @ มากกว่าหนึ่งตัว และกรณี realm เป็นหมายเลขไอพี

หมวดที่สอง ชื่อที่ใช้บนอินเทอร์เน็ตไม่ได้ เช่นลงท้ายด้วย .local หรือ .lan และค่าตัวอย่างที่ลืมแก้ เช่น example.com ใช้กับทุกทิศทางเช่นกัน

หมวดที่สาม โดเมนอีเมลส่วนตัว เช่น gmail.com และ hotmail.com ใช้เฉพาะคำขอที่ realm ไม่ใช่ของสถาบันนี้ คือขาที่กำลังจะส่งออกไปที่ NRO ในบทบาท SP

เหตุที่หมวดที่สามต้องกั้นด้วยเงื่อนไข เพราะ virtual server ชื่อ eduroam รับคำขอทั้งจากอุปกรณ์เครือข่ายของสถาบันเอง และจาก NRO ซึ่งเป็นคำขอของผู้ใช้สถาบันนี้ที่โรมมิ่งอยู่ที่อื่น การคัดกรองรายชื่อโดเมนจึงต้องไม่แตะขาหลัง เพื่อไม่ให้ปฏิเสธผู้ใช้ของตัวเอง

ฉบับก่อนหน้านี้ปฏิเสธทุก realm ที่ลงท้ายด้วย .com และ .co ตามด้วยสองตัวอักษร โดยขึ้นข้อความว่าดูเหมือนโดเมน Gmail กฎนั้นกว้างเกินเจตนา มันปฏิเสธผู้มาเยือนที่ถูกต้องซึ่ง realm ลงท้ายด้วย .com .co.uk .co.jp หรือ .co.th ที่มีอยู่จริงในสมาชิก eduroam ทั่วโลก จึงเปลี่ยนเป็นรายชื่อโดเมนที่ระบุชัดแทน

ถ้าพบว่ามีโดเมนที่ควรเพิ่มหรือควรถอด ให้แจ้งผู้ดูแล eduroam-TH เพื่อปรับในชุดคอนฟิกรุ่นถัดไป ไม่ควรแก้เฉพาะเครื่องของตัวเอง เพราะการแก้เองจะหายเมื่ออัปเกรด

ในกิ่งที่ส่งคำขอออกไปที่ NRO มีด่านกันลูป ซึ่งปฏิเสธกรณีคำขอของ realm ภายนอกเข้ามาจาก NRO เอง ตามปกติ NRO ไม่ส่งคำขอแบบนั้นมาให้สถาบัน แต่กันไว้เพราะลูประหว่างสองฝ่ายเป็นอาการที่หาสาเหตุยากที่สุดอย่างหนึ่ง

เพื่อคัดกรองบัญชีที่ผิดปกติ จำเป็นต้องเขียนภาษา unlange เพิ่มเข้าไปในไซต์ ตัวอย่างชื่อบัญชีที่ไม่เหมาะสม คือ บัญชีที่ไม่มี realm หรือไม่มี @xxxx หรือบัญชีที่เกิดจากการทำงานโดยอัตโนมัติของบางระบบปฏิบัติการ เช่น 3gppnetwork.org เป็นต้น

ในการติดตั้งนี้ ได้มีการเขียนภาษา unlang เพื่อคัดกรองบัญชีที่ไม่เหมาะสมตามที่ได้รวบรวมไว้แล้ว ไว้ในไฟล์ eduroam-realm-checks.conf และได้นำไฟล์นี้ไปประกอบเป็นส่วนหนึ่งของไฟล์ไซต์ sites-enabled/eduroam

```
sites-enabled/eduroam
--------
authorize {
$INCLUDE ${confdir}/eduroam-realm-checks.conf
}
```

### 9.3 การกำหนดเครือข่ายให้เหมาะสมกับผู้ใช้ที่ต่างกัน

หากต้องการผู้ใช้ต่างการถูกทำให้เชื่อมต่อเข้ากับเครือข่ายที่ต่างกัน สามารถทำได้โดยการส่งข้อมูลหมายเลข VLAN จาก RADIUS Server ไปยัง Wireless Controller (WLC) หรือ Access Point (AP) ได้ ทั้งนี้ ที่ WLC หรือ AP จะต้องประกาศ VLAN ด้วยหมายเลขที่ตรงกับที่ตอบกลับโดย RADIUS Server ตัวอย่างเช่น ต้องการแยกระหว่างอาจารย์ (User-Name: txxxxxx) กับนักศึกษา (User-Name: sxxxxxx) ให้ใช้เครือข่ายที่ต่างกันดังผังเครือข่าย

```
                                 +-- Teacher
+---------------+    +-----------+ VID:100 for Teachers .++.
| RADIUS Server |----| L2 device |======================|AP|
+---------------+    +-----------+ VID:200 for Students +--+
                                 +-- Student

sites-enabled/eduroam
--------
post-auth {
    if (&reply:User-Name =~ /^t/) {
        update reply {
            Tunnel-Type := VLAN
            Tunnel-Medium-Type := IEEE-802
            Tunnel-Private-Group-Id := "100"
        }
    }
    elsif (&reply:User-Name =~ /^s/) {
        update reply {
            Tunnel-Type := VLAN
            Tunnel-Medium-Type := IEEE-802
            Tunnel-Private-Group-Id := "200"
        }
    }
    ...
}
```

/^t/ คือชื่อที่ขึ้นต้นด้วย t (ตัวอย่างเดิม /^t*/ แปลว่า t ศูนย์ตัวขึ้นไป ซึ่งตรงกับทุกชื่อ) ใช้ &reply:User-Name ซึ่งเป็นชื่อภายใน (ชื่อจริง) ที่ eduroam-inner-tunnel ส่งกลับมา จึงทำงานได้แม้ผู้ใช้ตั้ง outer identity เป็น anonymous@uxx.ac.th ผู้ใช้ที่ไม่ตรงทั้งสองเงื่อนไขไม่ได้รับ VLAN และใช้ VLAN ตั้งต้นของ SSID

eduroam-inner-tunnel ส่งชื่อภายในกลับใน Access-Accept ไปยังผู้ให้บริการปลายทาง (SP) เพื่อให้ SP ติดตามการใช้งานที่ผิดนโยบายได้ ถ้าสถาบันไม่ต้องการเปิดเผยชื่อจริงกับ SP ให้ลบบล็อก update outer.reply { User-Name = ... } ใน post-auth ของ eduroam-inner-tunnel (การกำหนด VLAN ตามตัวอย่างนี้จะใช้ไม่ได้)

### 9.4 การดูกิจกรรมการทำงานของโปรแกรมโดยละเอียด (Full debugging)

การตรวจสอบการทำงานของโปรแกรม RADIUS Server ว่าทำงานอย่างถูกต้องหรือไม่นั้น วิธีที่ดีที่สุดคือการสั่งรันโปรแกรมแบบ full debugging โปรแกรมจะพิมพ์ผลการทำงาน หรือกิจกรรมที่เกิดขึ้นโดยละเอียดออกทางจอภาพ ในเครื่องหนึ่งเครื่องจะสามารถรันโปรแกรม RADIUS Server ได้เพียงหนึ่งโปรแกรม ดังนั้น หากจะรันโปรแกรมแบบ full debugging จะต้องปิดโปรแกรมเดิมก่อน และสิ้นสุดด้วยการพิมพ์ CTRL+C การดำเนินการเป็นดังนี้

```
systemctl stop freeradius.service
freeradius -X
```

หรือการบันทึกผลการทำงานไว้ในไฟล์

```
freeradius -X | tee /root/radius-debug.txt
grep "^(32)" /root/radius-debug.txt    # request number 32 only
```

รหัสผ่านของผู้ใช้แสดงเป็น `<<< secret >>>` ถ้าจำเป็นต้องดูค่าจริงเพื่อแก้ปัญหา ให้ใช้ `freeradius -Xx` กับบัญชีทดสอบเท่านั้น

> **ข้อควรระวัง** ให้ถือว่าผลของ `freeradius -X` เป็นความลับ ไม่ส่งให้ผู้อื่นทั้งไฟล์ และลบเมื่อใช้เสร็จ เพราะยังมี NT hash ของผู้ใช้ในบรรทัดที่ `cache-eduroam` เก็บผลการค้นบัญชี ซึ่งใช้ยืนยันตัวตนแบบ MSCHAPv2 ได้เหมือนรหัสผ่าน

ลำดับที่ควรดูในแต่ละคำขอ (ตัวเลขในวงเล็บคือหมายเลขคำขอ ใช้ค้นทุกบรรทัดของคำขอเดียวกัน)

| บรรทัดที่เห็น | ความหมาย |
| --- | --- |
| Listening on auth address * port 1812 bound to server eduroam ... Ready to process requests | เริ่มทำงานแล้ว รายการ Listening บอกทุกพอร์ตที่เปิด |
| (32) Received Access-Request Id 7 from 127.0.0.1:57000 to 127.0.0.1:1812 | คำขอเข้ามาจากเครื่องใด |
| (32) User-Name = "eduroam@uxx.ac.th" | outer identity |
| (32) suffix: Found realm "uxx.ac.th" | realm ที่พบ และจะถูกส่งไปที่ใด |
| (32) files-eduroam: users: Matched entry eduroam at line 14 | พบผู้ใช้ในแหล่งบัญชีใด |
| (32) mschap: ERROR: MS-CHAP2-Response is incorrect | รหัสผ่านผิด |
| (32) Using Post-Auth-Type Reject | ผลสุดท้ายเป็นการปฏิเสธ |

ตัวอย่างจริงของการปฏิเสธเพราะรหัสผ่านผิด (freeradius 3.2.7)

```
(32) eap-eduroam: Calling submodule eap_mschapv2 to process data
(32) eap_mschapv2:   Auth-Type MS-CHAP {
(32) mschap: Found Cleartext-Password, hashing to create NT-Password
(32) mschap: Client is using MS-CHAPv2
(32) mschap: ERROR: MS-CHAP2-Response is incorrect
(32) eap_mschapv2:     [mschap] = reject
(32)       [eap-eduroam] = reject
(32)   Using Post-Auth-Type Reject
```

### 9.5 การบันทึกกิจกรรมใน Log

คุณสมบัติเกี่ยวกับการบันทึกกิจกรรมการทำงานที่กำหนดไว้การติดตั้งนี้ ใช้ไฟล์โมดูลเดิม และมีตำแหน่งการบันทึกตามค่าดั้งเดิมของ RADIUS Server ประกอบด้วย

```
sites-enabled/eduroam
--------
authorize {
# get request from local user and NRO (as IdP and SP)
# config: ${configdir}/(modules or mods-enabled)/detail.log
# log: ${logdir}/radacct/<client_ip>/auth-detail-<date>
auth_log
}
accounting {
# accounting request from local user and NRO (as IdP
# and SP)
# config: ${configdir}/(modules or mods-enabled)/detail
# log: ${logdir}/radacct/<client_ip>/detail-<date>
detail
}
post-auth {
# get result after authentication process (as IdP)
# config: ${configdir}/(modules or mods-enabled)/detail.log
# log: ${logdir}/radacct/<client_ip>/reply-detail-<date>
reply_log
    Post-Auth-Type REJECT {
    # an Access-Reject does not run the main body of post-auth
    reply_log
    }
}
pre-proxy {
# process and forward request to NRO (as SP)
# config: ${configdir}/(modules or mods-enabled)/detail.log
# log: ${logdir}/radacct/<client_ip>/pre-proxy-detail-<date>
pre_proxy_log
}
post-proxy {
# get response from NRO (as SP)
# config: ${configdir}/(modules or mods-enabled)/detail.log
# log: ${logdir}/radacct/<client_ip>/post-proxy-detail-<date>
post_proxy_log
}
```

คำสั่ง `reply_log` ปรากฏสองจุดในบล็อก `post-auth` เพราะเมื่อผลเป็น Access-Reject เซิร์ฟเวอร์จะทำงานเฉพาะบล็อกย่อย `Post-Auth-Type REJECT` ไม่ทำงานในเนื้อหาหลัก ถ้ามีจุดเดียวไฟล์ reply-detail จะมีแต่รายการที่ยืนยันตัวตนผ่าน ไม่มีรายการที่ถูกปฏิเสธ ซึ่งเป็นรายการที่ต้องใช้บ่อยที่สุดเวลาไล่ปัญหาว่าทำไมผู้ใช้เข้าใช้งานไม่ได้ ไฟล์ `sites-available/eduroam-inner-tunnel` ก็ใส่ไว้สองจุดด้วยเหตุผลเดียวกัน

ตำแหน่ง ${logdir} บน Debian คือ /var/log/freeradius ข้อความของโปรแกรมอยู่ในไฟล์ radius.log ส่วนไฟล์ detail อยู่ใน radacct/<ip ของไคลเอนต์>/ และโตขึ้นทุกวัน ควรตั้ง logrotate หรือลบไฟล์เก่าตามนโยบายเก็บข้อมูลของสถาบัน

ตัวอย่างเนื้อหาในไฟล์ auth-detail

```
Fri Oct 23 22:39:14 2015
    	Packet-Type = Access-Request
    	User-Name = "eduroam@rmuti.ac.th"
    	NAS-IP-Address = 127.0.0.1
    	Calling-Station-Id = "70-6F-6C-69-73-68"
    	Stripped-User-Name = "eduroam"
    	NAS-Port-Type = Wireless-802.11
    	Realm = "rmuti.ac.th"
```

ตัวอย่างเนื้อหาในไฟล์ reply-detail

```
Sat Oct 24 02:01:00 2015
    	Packet-Type = Access-Accept
    	Session-Timeout = 600
    	User-Name = "eduroam@rmuti.ac.th"
```

ตัวอย่างเนื้อหาในไฟล์ pre-proxy-detail

```
Sat Oct 24 00:05:49 2015
    	Packet-Type = Access-Request
    	User-Name = "eduroam@rmuti.ac.th"
     NAS-IP-Address = 127.0.0.1
    	Calling-Station-Id = "70-6F-6C-69-73-68"
    	Realm = "eduroam"
     Proxy-State = 0x30
```

ตัวอย่างเนื้อหาในไฟล์ post-proxy-detail

```
Mon Oct 26 15:33:43 2015
    	Packet-Type = Access-Accept
    	Session-Timeout = 600
	User-Name = "eduroam@rmuti.ac.th"
    	Proxy-State = 0x39
```

### 9.6 ข้อความผิดพลาดที่พบบ่อยและวิธีแก้

ข้อความต่อไปนี้พบจริงระหว่างทดสอบคู่มือกับ freeradius 3.2.7 บน Debian 13 ดูได้จากผล freeradius -XC หรือ freeradius -X

| ข้อความ | สาเหตุ | วิธีแก้ |
| --- | --- | --- |
| EOF reached without closing brace for section server | วงเล็บ { } ไม่ครบในไฟล์ที่ระบุ | ไล่วงเล็บในไฟล์และบรรทัดที่แจ้ง |
| Unknown module rcode 'update' | เขียน update = return | ใช้ updated = return |
| Failed to parse "sql-" subsection | มีช่องว่างในชื่อโมดูล sql- eduroam | ใช้ sql-eduroam |
| No Auth-Type found: rejecting the user (TTLS/MSCHAPv2) | ไม่มี mschap ใน authorize ของ inner-tunnel | ใช้ชุดไฟล์รุ่น 2026-12 |
| WARNING: Outer and inner identities are the same | ผู้ใช้ไม่ได้ตั้ง outer identity นิรนาม | แนะนำ anonymous@<realm> (ไม่ใช่ข้อผิดพลาด) |
| Your User-Name is invalid (no realm) | ชื่อผู้ใช้ไม่มี @realm | ใส่ realm |
| Your realm is invalid (looks like a Gmail domain) | realm ลงท้าย .com หรือ .co.xx | ใช้ realm ของสถาบัน |
| Unknown sub-realm - zzz.uxx.ac.th | Sub-realm ไม่ได้ประกาศใน proxy-local.conf | เพิ่ม home_server, pool และ realm ตามหัวข้อ 8.3 |
| Could not start TLS: Connect error (ldap) | ca_file ไม่ใช่ CA ของ LDAP server | ใช้ CA ที่ถูกต้อง |
| hostname does not match name in peer certificate (ldap) | server ไม่ตรงกับชื่อในใบรับรองของ LDAP server | ใช้ชื่อเครื่องตามใบรับรอง |
| TH:invalid type in 'policy' configuration (bootstrap) | แก้ countryName = match ในส่วน [policy_match] | แก้เฉพาะส่วน [certificate_authority], [server], [client] |

### 9.7 สถิติการทำงานจาก status server

ไซต์ eduroam-status เปิดพอร์ต 18121 ที่ 127.0.0.1 สำหรับขอสถิติการทำงาน ใช้ secret ที่ตั้งไว้ในไฟล์ sites-available/eduroam-status

ไซต์นี้เปิดใช้เฉพาะเมื่อกรอก `STATUS_SECRET` ไว้ใน `site.conf` ตามหัวข้อ 2.7 ถ้ายังไม่ได้กรอก ให้กรอกแล้วรัน `./script-generate` กับ `./script-fix-permissions` อีกครั้ง แล้วรีสตาร์ตบริการ

```
grep secret /etc/freeradius/3.0/sites-available/eduroam-status

echo "Message-Authenticator = 0x00, FreeRADIUS-Statistics-Type = 1, Response-Packet-Type = Access-Accept" | \
  radclient -x 127.0.0.1:18121 status <STATUS-SECRET>
--------
FreeRADIUS-Total-Access-Requests = 70
FreeRADIUS-Total-Access-Accepts = 6
FreeRADIUS-Total-Access-Rejects = 7
FreeRADIUS-Total-Access-Challenges = 57
FreeRADIUS-Total-Auth-Dropped-Requests = 0
```

การยืนยันตัวตนแบบ EAP หนึ่งครั้งใช้ Access-Challenge หลายรอบ จึงเห็น Challenges มากกว่า Accepts หลายเท่าเป็นเรื่องปกติ ค่าที่ควรเฝ้าดูคือ Rejects ที่เพิ่มเร็วผิดปกติ (รหัสผ่านผิดหรือถูกโจมตี) และ Dropped, Malformed, Invalid ที่ไม่เป็น 0 (ไคลเอนต์ตั้ง secret ผิดหรือส่งแพคเก็ตเสีย)

### 9.8 ทดสอบเส้นทางโดยไม่ต้องมีเครื่องปลายทาง

ใช้ตรวจว่า realm ใดถูกส่งไปที่ใด โดยไม่ส่งคำขอออกนอกเครื่อง สร้างไซต์จำลองที่ตอบกลับพร้อมข้อความบอกตัวเอง แล้วชี้ home server ไปที่ไซต์นั้นชั่วคราว (ipaddr = 127.0.0.1 port = 11813)

```
server stub-sub {
    listen {
        type = auth
        ipaddr = 127.0.0.1
        port = 11813
    }
    authorize {
        update reply {
            Reply-Message := "reached-SUB"
        }
        reject
    }
}

radtest -t pap someone@abc.uxx.ac.th x 127.0.0.1 0 testing123
--------
Received Access-Reject ... Reply-Message = "reached-SUB"
```

ใช้ radtest แบบ PAP ได้เฉพาะการตรวจเส้นทาง ผู้ใช้ภายในสถาบันจะได้ Access-Reject เพราะไซต์ eduroam รับเฉพาะ EAP ซึ่งเป็นปกติ ลบไซต์จำลองและคืนค่า home server ทุกครั้งหลังทดสอบ

### 9.9 ความหมายของรหัสผลตรวจ

script-check รายงานเป็นภาษาอังกฤษ เพื่อให้ส่งต่อให้ผู้ดูแล eduroam-TH หรือผู้ผลิตอุปกรณ์ได้ทันทีโดยไม่ต้องแปล และเพื่อไม่ให้ตัวอักษรเพี้ยนบนหน้าจอที่ไม่รองรับภาษาไทย ทุกบรรทัดจะขึ้นต้นด้วยรหัสของรายการตรวจ ใช้รหัสนั้นเปิดหาคำอธิบายในตารางนี้

ผลมีสี่แบบ PASS คือผ่าน FAIL คือไม่ผ่าน ต้องแก้ WARN คือข้อสังเกต ยังเปิดใช้งานได้แต่ควรดู และ SKIP คือข้ามไป เพราะไม่ได้สั่งตรวจหรือขาดข้อมูลที่จะตรวจ

| รหัส | ตรวจอะไร | ถ้าไม่ผ่าน |
|---|---|---|
| tmpl.version | รุ่นของชุดคอนฟิกที่ติดตั้งอยู่ | ไม่พบไฟล์ VERSION ให้ติดตั้งชุดคอนฟิกใหม่ให้ครบ |
| conf.syntax | ไวยากรณ์คอนฟิกด้วย freeradius -XC | อ่านข้อความที่ -XC แจ้ง แล้วแก้ไฟล์ตามที่ระบุ |
| conf.radiusd_include | radiusd.conf มีบรรทัด $INCLUDE ของ eduroam ครบทั้งสองบรรทัด ถ้าขาด freeradius จะไม่อ่านไฟล์ของ eduroam โดยที่ freeradius -XC ยังผ่าน | รัน ./script-generate ใหม่ |
| conf.hide_passwords | freeradius -X ไม่แสดงรหัสผ่านของผู้ใช้ ตรวจ suppress_secrets ใน radiusd.conf และสามบรรทัดในไฟล์ dictionary ถ้าขาดจะขึ้น WARN | รัน ./script-generate ใหม่ ถ้าตั้ง suppress_secrets = no ไว้เอง ให้แก้เป็น yes |
| conf.realm.consistent | realm ของสถาบันตรงกันครบทุกจุดในคอนฟิก | แก้ค่าที่ site.conf แล้วรัน ./script-generate ใหม่ |
| conf.realm.certs | อีเมลในไฟล์ใบรับรองลงท้ายด้วย realm ของสถาบัน | แก้ ORG_EMAIL ใน site.conf แล้วรัน ./script-generate ใหม่ |
| conf.operator_name | Operator-Name เป็นเลข 1 ติดกับ realm | แก้ค่าที่ site.conf แล้วรัน ./script-generate ใหม่ |
| conf.nro.both | ตั้ง nro1 และ nro2 ไว้ครบทั้งคู่ | ถ้าขาดเครื่องใด ให้ติดตั้งชุดคอนฟิกใหม่ให้ครบ |
| conf.nro.pool | ชนิดของ pool เป็น keyed-balance | ห้ามใช้ load-balance ให้รัน ./script-generate ใหม่ |
| conf.nro.balance_key | ตั้ง Load-Balance-Key ในส่วน pre-proxy แล้ว | รัน ./script-generate ใหม่ |
| conf.secret.nro | secret ที่ใช้กับ NRO ตรงกันครบทั้งสี่จุด | แก้ NRO_SECRET ใน site.conf แล้วรัน ./script-generate ใหม่ |
| conf.family | มี NRO อย่างน้อยสองเครื่องที่ใช้ที่อยู่แบบเดียวกับ listen (IPv4 หรือ IPv6) มีเครื่องเดียวขึ้น WARN ไม่มีเลยขึ้น FAIL ส่วนเครื่อง Sub-Realm มีเครื่องของ realm หลักเครื่องเดียวก็ผ่าน | แก้ ADDRESS_FAMILY ใน site.conf แล้วรัน ./script-generate ใหม่ |
| conf.parent | เฉพาะ ROLE=sub เครื่องของ realm หลักตั้งไว้ครบทุกจุดและใช้ที่อยู่เดียวกัน | แก้ PARENT_IP ใน site.conf แล้วรัน ./script-generate ใหม่ |
| conf.secret.parent | เฉพาะ ROLE=sub secret ที่ใช้กับ realm หลักตรงกันทั้งสองไฟล์ | แก้ PARENT_SECRET ใน site.conf แล้วรัน ./script-generate ใหม่ |
| conf.proxy_local | มีไฟล์ proxy-local.conf และถูกเรียกจาก proxy-eduroam.conf | รัน ./script-generate ใหม่ |
| conf.sites_enabled | เปิดไซต์ของ eduroam ครบตาม site.conf และไม่มีไซต์ default กับ inner-tunnel ของแพคเกจค้างอยู่ | รัน ./script-generate ใหม่ แล้วอ่านคำเตือนถ้ามี |
| conf.mods_enabled | เปิดโมดูลที่ต้องใช้ครบตาม site.conf | รัน ./script-generate ใหม่ แล้วอ่านคำเตือนถ้ามี |
| conf.backend_sql | เมื่อ BACKEND มี sql โมดูล sql-eduroam เปิดอยู่และถูกเรียกใน inner-tunnel | รัน ./script-generate ใหม่ |
| conf.backend_ldap | เมื่อ BACKEND มี ldap โมดูล ldap-eduroam เปิดอยู่และถูกเรียกใน inner-tunnel | รัน ./script-generate ใหม่ |
| conf.upstream_name | RADIUS Server รู้จักคำขอที่มาจาก NRO หรือ realm หลัก ด้วย shortname ใน clients-eduroam.conf และไม่มีไคลเอนต์อื่นใช้ชื่อซ้ำ | รัน ./script-generate ใหม่ ถ้ามีไคลเอนต์ใน clients-local.conf หรือ clients.conf ใช้ชื่อซ้ำ ให้เปลี่ยนชื่อ |
| conf.access_log | ค่า ACCESS_LOG เป็น none หรือ sql | แก้ ACCESS_LOG ใน site.conf แล้วรัน ./script-generate ใหม่ |
| conf.access_include | sites-available/eduroam เรียก eduroam-access.conf ครบสองจุด | รัน ./script-generate ใหม่ ถ้าขาดจุดใดจะไม่มีบันทึกของรายการที่ผ่านหรือที่ถูกปฏิเสธ |
| conf.access_sql_once | บันทึกหนึ่งแถวต่อการยืนยันตัวตนหนึ่งครั้ง และเป็น realm ของสถาบัน | ลบการเรียก sql-eduroam ที่เพิ่มเองในส่วน post-auth แล้วรัน ./script-generate ใหม่ |
| sql.access_query | คำสั่งบันทึกไม่มีรหัสผ่านของผู้ใช้ | รัน ./script-generate ใหม่ ห้ามเพิ่มคอลัมน์รหัสผ่านเอง |
| sql.access_table | ตาราง eduroam_access มีอยู่และครบ | สร้างตารางและให้สิทธิ์ตามหัวข้อ 8.2.1 |
| sql.access_rows | จำนวนแถวและเวลาของแถวล่าสุด | เป็นข้อมูลประกอบ ไม่มีเกณฑ์ตก |
| cert.present | มีไฟล์ใบรับรองของเซิร์ฟเวอร์ | รัน ./script-generate ใหม่ หรือสำเนา certs จากเครื่องแรกตามหัวข้อ 8.1.5 |
| cert.expiry | วันหมดอายุของใบรับรอง | เหลือไม่ถึง 60 วันให้เตรียมออกใบใหม่ หมดอายุแล้วผู้ใช้ทั้ง realm จะเชื่อมต่อไม่ได้ |
| cert.chain | ใบรับรองเซิร์ฟเวอร์ออกโดย CA ที่ตั้งไว้ | สร้างใบรับรองใหม่ทั้งชุดจาก CA เดียวกัน |
| cert.key.password | รหัสผ่านกุญแจตรงกับกุญแจจริง | ถ้าไม่ตรง ผู้ใช้ทั้ง realm จะเชื่อมต่อไม่ได้ ให้ตรวจ SERVER_KEY_PASSWORD ใน site.conf |
| sec.testuser.removed | ไม่มีบัญชีทดสอบค้างอยู่ในไฟล์ users | ลบบัญชีที่รายงานระบุออกจาก mods-config/files-eduroam/authorize |
| sec.localhost.disabled | ไม่มี client ที่ยังใช้ secret ตัวอย่าง | เปลี่ยน secret หรือปิด client นั้นใน clients.conf |
| sec.key.permissions | สิทธิ์ของไฟล์กุญแจส่วนตัว | รัน ./script-fix-permissions |
| sec.siteconf.permissions | สิทธิ์ของไฟล์ site.conf เป็น 600 | รัน chmod 600 site.conf |
| nro.reachable.nro1 | nro1 ตอบ Status-Server | ตรวจกฎไฟร์วอลล์ขาออก UDP/1812 และ secret ที่ตั้งไว้ |
| nro.reachable.nro2 | nro2 ตอบ Status-Server | ก่อนวัน cut-off การไม่ตอบเป็นเรื่องปกติ ยังไม่ต้องทำอะไร |
| parent.reachable | เฉพาะ ROLE=sub เครื่องของ realm หลักตอบ Status-Server | ตรวจไฟร์วอลล์ขาออก UDP/1812 และ secret และให้ผู้ดูแล realm หลักตรวจว่าประกาศเครื่องนี้ใน clients-local.conf แล้ว |
| idp.eap.peap | ยืนยันตัวตนจริงด้วย PEAP | ตรวจแหล่งข้อมูลบัญชีผู้ใช้ และดูบรรทัดที่รายงานแจ้ง |
| idp.eap.ttls | ยืนยันตัวตนจริงด้วย TTLS | ตรวจแหล่งข้อมูลบัญชีผู้ใช้ และดูบรรทัดที่รายงานแจ้ง |

รหัสชุดนี้ใช้คำเดียวกับ IdP Probe ของ eduroam-mon เพื่อให้ผู้ดูแลของสถาบันกับศูนย์กลางเรียกสิ่งเดียวกันด้วยคำเดียวกันเวลาคุยกัน

### 9.10 ใบรับรอง

ดูวันหมดอายุด้วย ./script-check รายการ cert.expiry ซึ่งขึ้นข้อสังเกตเมื่อเหลืออายุไม่ถึง 60 วัน และขึ้นว่าไม่ผ่านเมื่อหมดอายุแล้ว

ควรทำบัญชีคุมที่ระบุผู้ออกใบรับรอง วันหมดอายุ และผู้รับผิดชอบการต่ออายุ เพราะอุปกรณ์ของผู้ใช้ตรวจสอบใบรับรองก่อนส่งรหัสผ่าน ใบรับรองที่หมดอายุทำให้ผู้ใช้ทั้ง realm เชื่อมต่อไม่ได้พร้อมกัน

การเปลี่ยน CA มีผลกับอุปกรณ์ของผู้ใช้ที่ติดตั้ง CA เดิมไว้ ซึ่งจะใช้งานไม่ได้จนกว่าจะติดตั้ง CA ใหม่ จึงต้องวางแผนแจ้งผู้ใช้ล่วงหน้า ส่วนการต่ออายุใบรับรองเซิร์ฟเวอร์ภายใต้ CA เดิมไม่กระทบผู้ใช้

ถ้า realm มีเซิร์ฟเวอร์หลายเครื่อง ต้องเปลี่ยนให้ตรงกันทุกเครื่อง ตามเหตุผลในหัวข้อ 2.10 สร้างไฟล์ Certificate ต่ออายุที่เครื่องใดก็ได้เพราะทุกเครื่องมีไดเร็กทอรี่ certs ครบ แล้วสำเนาทั้งไดเร็กทอรี่ certs ไปเครื่องอื่นด้วย tar แบบเดียวกับหัวข้อ 8.1.1 และรีสตาร์ตบริการทุกเครื่อง

### 9.11 การเปลี่ยน secret

shared secret กับ NRO เปลี่ยนที่ site.conf ช่อง NRO_SECRET แล้วรัน ./script-generate ซึ่งกระจายให้ครบทั้งสี่จุดเอง ต้องนัดเวลากับผู้ดูแล eduroam-TH เพราะต้องเปลี่ยนพร้อมกันทั้งสองฝ่าย ระหว่างที่ค่าไม่ตรงกัน การยืนยันตัวตนข้ามสถาบันจะใช้งานไม่ได้

secret ของอุปกรณ์เครือข่ายของสถาบันเปลี่ยนที่ clients-local.conf และต้องเปลี่ยนที่ตัวอุปกรณ์ด้วย

หลังเปลี่ยนทุกครั้งให้รัน ./script-fix-permissions แล้ว freeradius -XC แล้ว ./script-check

### 9.12 การอัปเกรดชุดคอนฟิกรุ่นใหม่

```
cd /etc/freeradius/3.0
tar czf /root/freeradius-backup-$(date +%F-%H%M).tgz /etc/freeradius

VER=<new_version>
BASE=https://github.com/prakai/eduroam-th-radius/releases/download/$VER
wget $BASE/$VER-freeradius-3-debian-eduroam.tar.gz
wget $BASE/SHA256SUMS -O SHA256SUMS
sha256sum -c SHA256SUMS

tar vxfz $VER-freeradius-3-debian-eduroam.tar.gz

./script-generate
./script-fix-permissions
freeradius -XC
./script-check
```

>! **ก่อนรันสคริปต์หลังแตกชุดใหม่ ให้ตรวจสี่เรื่องนี้**
>!
>! **หนึ่ง** ตรวจว่า `BACKEND` ใน `site.conf` มีครบทุกแหล่งที่สถาบันใช้อยู่ คั่นด้วยจุลภาคตามหัวข้อ 8.4 **เครื่องที่เคยเปิดบล็อกในไฟล์ inner tunnel ด้วยมือไว้ต้องตรวจข้อนี้ก่อนเสมอ** เพราะตั้งแต่รุ่น 2026-12-16d สคริปต์ปิดบล็อกของแหล่งที่ไม่ได้อยู่ใน `BACKEND` ให้ ถ้าไม่ใส่ไว้ ผู้ใช้ที่อยู่ในแหล่งนั้นจะยืนยันตัวตนไม่ได้ทันทีที่รันสคริปต์
>!
>! **สอง** เครื่องที่เปิดใช้ไซต์ `eduroam-status` ไว้ ต้องกรอก `STATUS_SECRET` ใน `site.conf` ก่อนรันสคริปต์
>!
>! **สาม** ตั้งแต่รุ่น 2026-12-16a เป็นต้นไป สถาบันที่เปิดทั้ง LDAP และ MySQL จะค้น MySQL ก่อน LDAP ซึ่งสลับจากลำดับเดิม ผู้ใช้ที่มีบัญชีอยู่ทั้งสองแหล่งต้องใช้รหัสผ่านของ MySQL และจะได้ค่าตอบกลับจาก MySQL แทน ถ้ารหัสผ่านสองแหล่งไม่ตรงกัน รหัสผ่านเดิมจาก LDAP จะถูกปฏิเสธ
>!
>! **สี่** เครื่องที่เก็บบันทึกการเข้าใช้งานลงฐานข้อมูล (`ACCESS_LOG=sql`) และอัปเกรดจากรุ่นก่อน 2026-12-19b ต้องขยายตาราง `eduroam_access` ตามขั้นที่หนึ่งของหัวข้อ 8.2.8 ก่อนรันสคริปต์ ไม่เช่นนั้นแถวที่บันทึกด้วยค่าใหม่จะหายเงียบ

การอัปเกรดทับต้นฉบับของชุดคอนฟิก แต่ไม่ทับไฟล์ของสถาบันสี่ไฟล์ คือ `site.conf` · `proxy-local.conf` · `clients-local.conf` และ `mods-config/files-eduroam/authorize` จึงไม่ต้องกรอกค่าใหม่และรายการที่เพิ่มไว้เองไม่หาย

หลังอัปเกรดให้เทียบ site.conf.example รุ่นใหม่กับ site.conf ของตัวเอง เพื่อดูว่ามีค่าใหม่ที่ต้องกรอกเพิ่มหรือไม่

## 10. ภาคผนวก สำหรับผู้จัดอบรม

### 10.1 การจัดสภาพแวดล้อมแล็บ

แล็บต้องมี NRO จำลองสองเครื่อง ไม่ใช่เครื่องเดียว เพราะชุดคอนฟิกตั้ง keyed-balance ไปที่สองเครื่อง ถ้ามี NRO จำลองเครื่องเดียว ผู้เข้าอบรมจะทดสอบการกระจายภาระและการทำงานต่อเมื่อเครื่องหนึ่งล่มไม่ได้เลย และจะไม่เห็นว่าทำไมต้องลงทะเบียน client สองรายการ

ไม่ต้องจำลองการส่งต่อขาออกของ nro2 ผ่าน nro1 ซึ่งเป็นงานชั่วคราวเฉพาะช่วง cut-off และฝั่งสถาบันไม่ต้องรู้เรื่องนั้นเลย สถาบันตั้ง home server สองเครื่องตามปกติ

### 10.2 จำลอง wireless controller โดยไม่ต้องมีอุปกรณ์

แล็บไม่มี wireless controller ให้ใช้ แต่ทดสอบการลงทะเบียน client ได้ครบวงจร โดยให้ผู้เข้าอบรมเพิ่ม client ใน clients-local.conf ด้วยที่อยู่ไอพีของ VM ตัวเอง ไม่ใช่ 127.0.0.1 แล้วยิงทดสอบจากที่อยู่นั้น

```
cd /etc/freeradius/3.0/tool

./rad_eap_test -H <ip_address_of_your_own_vm> -P 1812 -S <the_secret_you_just_set> \
  -u 'user@uxx.ac.th' \
  -A 'anonymous@uxx.ac.th' \
  -p '<password>' \
  -v -m IEEE8021X \
  -s eduroam -e PEAP -2 MSCHAPV2
```

คำขอจะเข้ามาด้วยที่อยู่ต้นทางเป็นที่อยู่ของ VM ซึ่งตรงกับ client ที่เพิ่งเพิ่ม เท่ากับจำลองการลงทะเบียน wireless controller ได้ครบ ให้ลองทำพังสองกรณีด้วย คือกรณี secret ไม่ตรง และกรณีลืมลงทะเบียน client เพื่อให้เห็นความต่างของอาการ

### 10.3 แบบฝึกหัดพังของจริง

ให้ผู้สอนทำพังทีละอย่าง แล้วให้ผู้เข้าอบรมใช้ ./script-check หาและซ่อมเอง

| กรณี | ทำพังด้วยการ | รายการที่ควรขึ้นว่าไม่ผ่าน |
| --- | --- | --- |
| 1 | เปลี่ยน private_key_password ใน mods-available/eap-eduroam ให้ผิด | cert.key.password และ conf.syntax |
| 2 | เปลี่ยน secret ของ eduroam-th-2 ให้ไม่ตรงกับ eduroam-th-1 | conf.secret.nro |
| 3 | ถอดเลข 1 ออกจาก Operator-Name | conf.operator_name |
| 4 | เปลี่ยน pool เป็น load-balance และถอด Load-Balance-Key ออก | conf.nro.pool |

แบบฝึกหัดนี้สำคัญกว่าการอธิบายโครงสร้างเปล่า ๆ เพราะเป็นสิ่งที่ตัดสินว่าสถาบันจะโทรหาผู้ดูแลหรือซ่อมเองได้

### 10.4 การจัดสรรเวลา

สคริปต์คืนเวลาจากช่วงพิมพ์คอนฟิกและตามหา typo มาให้ ให้นำเวลาที่ได้คืนไปลงกับสองเรื่อง คือการอ่านผลของ freeradius -X ซึ่งเป็นทักษะที่ไม่มีเครื่องมือแทนได้ และแบบฝึกหัดพังของจริงข้างบน

## อ้างอิง

- https://www.eduroam.us/node/89

- http://freeradius.org/radiusd/man/unlang.html
