#!/bin/sh
#
# make-dist.sh -- แพ็กไฟล์สำหรับแจกสถาบันสมาชิก พร้อม sha256
#
# ผลลัพธ์อยู่ใน dist/
#   <ปีเดือน>-freeradius-3-debian-eduroam.tar.gz   ชุดคอนฟิก
#   <ปีเดือน>-freeradius-test-tool.tar.gz          เครื่องมือทดสอบ
#   SHA256SUMS                                     ค่าตรวจสอบ
#
# ไฟล์ในแพ็กเป็นของ root:root และ **ไม่มีรายการไดเร็กทอรี่ในไฟล์**
# เพื่อให้แตกทับ /etc/freeradius/3.0 ได้โดยไม่เปลี่ยนเจ้าของไดเร็กทอรี่เดิม
#
# ชุดคอนฟิกแตกลงที่ /etc/freeradius/3.0 โดยตรง ไม่มีไดเร็กทอรี่ครอบ
# เครื่องมือทดสอบแตกเป็นไดเร็กทอรี่ tool/
#
set -eu

cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

# เลขรุ่นคือวันที่ออกชุดคอนฟิก ใช้เป็นทั้งชื่อไฟล์และชื่อ tag ของ release
PREFIX=$(awk -F= '/^TEMPLATE_VERSION=/{print $2}' template/VERSION | tr -d ' ')

# ลบเฉพาะไฟล์ ไม่ลบโฟลเดอร์ เพราะ Google Drive จะล็อกชื่อโฟลเดอร์ที่เพิ่งลบ
mkdir -p dist
rm -f dist/*.tar.gz dist/SHA256SUMS

# ชุดคอนฟิก -- ไม่เก็บไฟล์ที่ตัวสร้างสร้างขึ้น และไม่เก็บความลับ
tar czf "dist/${PREFIX}-freeradius-3-debian-eduroam.tar.gz" \
	--owner=root:0 --group=root:0 --numeric-owner \
	--no-recursion --exclude-vcs \
	-C template \
	$(cd template && find . -type f \
		! -name 'site.conf' \
		! -name '*.pem' ! -name '*.key' \
		! -path './proxy-eduroam.conf' \
		! -path './clients-eduroam.conf' \
		! -path './sites-available/eduroam' \
		| sed 's|^\./||' | sort)

tar czf "dist/${PREFIX}-freeradius-test-tool.tar.gz" \
	--owner=root:0 --group=root:0 --numeric-owner \
	--no-recursion \
	-C test-tool \
	$(cd test-tool && find . -type f | sed 's|^\./||' | sort)

cd dist
sha256sum *.tar.gz > SHA256SUMS
cd ..

echo "แพ็กเรียบร้อย รุ่น $PREFIX"
ls -l dist
echo ""
cat dist/SHA256SUMS
