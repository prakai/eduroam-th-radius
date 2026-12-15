# คู่มือการตั้งค่า Wireless Controller ร่วมกับ RADIUS Server สำหรับบริการ eduroam

## 1. บทนำ

คู่มือเล่มนี้ว่าด้วยการตั้งค่าอุปกรณ์ Wireless Controller ให้ทำงานร่วมกับ RADIUS server ของบริการ eduroam ที่ติดตั้งไว้แล้ว แยกออกมาเป็นอีกเล่มหนึ่งเพราะขั้นตอนต่างกันไปตามยี่ห้อและรุ่นของอุปกรณ์ ขณะที่ผู้ติดตั้งแต่ละแห่งใช้เพียงยี่ห้อที่ตนมีอยู่

การตั้งค่าฝั่ง RADIUS server ไม่อยู่ในเล่มนี้ ทั้งการลงทะเบียนอุปกรณ์เป็นไคลเอนต์ในไฟล์ clients-local.conf การตั้ง shared secret และการทดสอบ ให้ดูคู่มือการติดตั้ง RADIUS server สำหรับบริการ eduroam ซึ่งเป็นเล่มหลัก

ก่อนเริ่มตั้งค่าอุปกรณ์ ต้องลงทะเบียนอุปกรณ์เป็นไคลเอนต์ของ RADIUS server และกำหนด shared secret ไว้ก่อน มิฉะนั้นอุปกรณ์จะส่งคำขอไปแล้วไม่ได้รับคำตอบใด ๆ กลับมา โดยไม่มีข้อความแจ้งว่าเพราะอะไร

ค่าที่ต้องใช้ร่วมกันระหว่างอุปกรณ์กับ RADIUS server มีสามค่า คือหมายเลขไอพีของ RADIUS server · shared secret ที่ตั้งไว้ตรงกันทั้งสองฝั่ง · และพอร์ต 1812 สำหรับการยืนยันตัวตนกับ 1813 สำหรับ accounting

## 2. Cisco Wireless Controller

1.  Add/Edit RADIUS profile

```
SECURITY > AAA > RADIUS > Authentication > [New…] or Edit
Server IP Address(Ipv4/Ipv6): <radius_server_ip_address>
Shared Secret Format: ASCII
Shared Secret: <secret_shared_with _radius_server>
Confirm Shared Secret: <secret_shared_with _radius_server>
Key Wrap: [ ]
Port Number: 1812
Server Status: Enabled
Network User: [/] Enable
```

![ภาพประกอบ](images/fig-27.png)

![ภาพประกอบ](images/fig-28.png)

```
SECURITY > AAA > RADIUS > Accounting > [New…] or Edit
Server IP Address(Ipv4/Ipv6): <radius_server_ip_address>
Shared Secret Format:  ASCII
Shared Secret: <secret_shared_with _radius_server>
Confirm Shared Secret: <secret_shared_with _radius_server>
Port Number: 1813
Server Status: Enabled
Network User: [/] Enable
```

![ภาพประกอบ](images/fig-29.png)

![ภาพประกอบ](images/fig-30.png)

2.  Add/Edit Wireless LAN profile

```
WLANs > WLANs > WLANs > [Create new…] or Edit
Type: [WLAN]
Profile Name: <wlan_profile>
SSID: <wlan_ssid>
```

![ภาพประกอบ](images/fig-31.png)

![ภาพประกอบ](images/fig-32.png)

```
WLANs > WLANs > WLANs > [wlan_profile] > Security > Layer 2
Layer 2 Security: WPA+WPA2

WPA+WPA2 Parameters
WPA Policy: [ ]
WPA2 Policy-AES: [/]

Authentication Key Management
802.1X: [/] Enable
```

![ภาพประกอบ](images/fig-33.png)

![ภาพประกอบ](images/fig-34.png)

```
WLANs > WLANs > WLANs > [wlan_profile] > Security > AAA Server
   	Authentication Servers Accounting Servers
     [/] Enabled      	 [/] Enabled
Server 1    [auth_radius_ip:port]
            [acct_radius_ip:port]

Radius Server Accounting
Interim Update: [/]
```

![ภาพประกอบ](images/fig-35.png)

![ภาพประกอบ](images/fig-36.png)

## 3. Aruba Wireless Controller

1.  Create RADIUS Server profile

Configuration > Security > Authentication > Servers > RADIUS Server

![ภาพประกอบ](images/fig-37.png)

2.  Edit RADIUS Server profile

Configuration > Security > Authentication > Servers > RADIUS Server > eduroam

![ภาพประกอบ](images/fig-38.png)

3.  Create Server Group profile

Configuration > Security > Authentication > Servers > Server Group

![ภาพประกอบ](images/fig-39.png)

4.  Add RADIUS to Server Group profile

Configuration > Security > Authentication > Servers > Server Group > eduroam

![ภาพประกอบ](images/fig-40.png)

5.  Create L2 Authentication profile

Configuration > Security > Authentication > L2 Authentication > 802.1X Authenticaion Profiles

![ภาพประกอบ](images/fig-41.png)

6.  Edit L2 Authentication profile

Configuration > Security > Authentication > L2 Authentication > 802.1X Authenticaion Profiles > eduroam

![ภาพประกอบ](images/fig-42.png)

7.  Create AAA Authentication profile

Configuration > Security > Authentication > AAA Authentication

![ภาพประกอบ](images/fig-43.png)

![ภาพประกอบ](images/fig-44.png)

![ภาพประกอบ](images/fig-45.png)

![ภาพประกอบ](images/fig-46.png)

8.  Modify Advanced Authentication

Configuration > Security > Authentication > Advanced

![ภาพประกอบ](images/fig-47.png)

9.  Modify AP Configuration

Configuration > Wireless > AP Configuration > AP Group

![ภาพประกอบ](images/fig-48.png)

![ภาพประกอบ](images/fig-49.png)

![ภาพประกอบ](images/fig-50.png)

![ภาพประกอบ](images/fig-51.png)
