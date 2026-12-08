# Transkripsi Perintah & Konfigurasi — Jobsheet VoIP SMK Wikrama

Ditranskripsi 19 Nov 2026 dari tangkapan layar di dalam kedua jobsheet (Dede Mulyana, SMK Wikrama Bogor, 2022/2023), karena markitdown tidak membaca teks di dalam gambar. Dari 119 gambar, 26 berisi perintah, konfigurasi, atau topologi; sisanya tangkapan layar wizard instalasi Debian, VMware, dan Zoiper.

---

## A. Jobsheet Simulasi VoIP (Cisco Packet Tracer)

**Topologi** (gambar `sim_001`): Router 2811 (Router0) — Switch 2960-24TT (Switch0) — 5 IP Phone 7960 (IP Phone0–4). Network 10.11.12.0/24. Label di gambar menulis "Cisco Packet Tracer 7.2", sedangkan teks jobsheet menulis 8.0.1.

**1. IP router** (`sim_003`)
```
Router>en
Router#conf term
Router(config)#int fa0/0
Router(config-if)#ip address 10.11.12.1 255.255.255.0
Router(config-if)#no shut
Router(config-if)#exit
```

**2. DHCP server di router** (`sim_007`, `sim_008`)
```
Router(config)#int fa0/0
Router(config-if)#ip dhcp pool voice
Router(dhcp-config)#network 10.11.12.0 255.255.255.0
Router(dhcp-config)#default-router 10.11.12.1
Router(dhcp-config)#option 150 ip 10.11.12.1
Router(dhcp-config)#ex
Router(config)#ip dhcp excluded-address 10.11.12.1
```
Catatan: `ip dhcp pool` diketik dari mode interface; IOS menerimanya, tetapi perintah ini sebenarnya perintah global.

**3. Telephony service** (`sim_009`)
```
Router(config)#telephony-service
Router(config-telephony)#ip source-address 10.11.12.1 port 2000
Router(config-telephony)#max-dn 5
Router(config-telephony)#max-ephones 5
Router(config-telephony)#auto assign 1 to 5
Router(config-telephony)#ephone-dn 1
Router(config-ephone-dn)#number 11111
Router(config-ephone-dn)#ephone-dn 2
Router(config-ephone-dn)#number 22222
Router(config-ephone-dn)#ephone-dn 3
Router(config-ephone-dn)#number 33333
Router(config-ephone-dn)#ephone-dn 4
Router(config-ephone-dn)#number 44444
Router(config-ephone-dn)#ephone-dn 5
Router(config-ephone-dn)#number 55555
Router(config-ephone-dn)#ex
```

**4. Switch** (`sim_010`)
```
Switch>en
Switch#conf term
Switch(config)#int range fa0/1-24
Switch(config-if-range)#sw voice vlan 1
Switch(config-if-range)#ex
```

---

## B. Jobsheet Asterisk di Debian 9

**Topologi** (`ast_001`): Server-PT "ASTERISK" — Switch — Laptop (Zoiper 5, ID 22222) dan IP Phone (ID 11111). Network 11.12.13.0/24. Gambar topologi memakai ikon IP phone Cisco 7960, sedangkan perangkat yang dipakai di langkah kerja adalah Yealink T19 E2.

**1. Repositori dari DVD 2 & instalasi DHCP server** (`ast_053`, `ast_054`)
```
root@ServerVoIP:/# apt-cdrom add
root@ServerVoIP:/# apt-get install isc-dhcp-server -y
```

**2. Backup konfigurasi DHCP** (`ast_055`)
```
root@ServerVoIP:/# cp -a /etc/dhcp/dhcpd.conf dhcpd.conf.asli
```
Catatan: karena prompt berada di `/`, salinan tersimpan sebagai `/dhcpd.conf.asli`, bukan di `/etc/dhcp/`. Lebih aman menulis tujuan lengkap: `cp -a /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.asli`. Hal yang sama berlaku untuk backup `sip.conf` dan `extensions.conf`.

**3. Konfigurasi IP server** (`ast_056`, `cat /etc/network/interfaces`)
```
auto lo
iface lo inet loopback

allow-hotplug ens33
iface ens33 inet static
        address 11.12.13.1/24
        gateway 11.12.13.1
        dns-nameservers 11.12.13.1
        dns-search voip.com
```

**4. `/etc/dhcp/dhcpd.conf`** (`ast_057`–`ast_059`) — blok contoh "internal subnet" dihapus komentarnya lalu diubah:
```
subnet 11.12.13.0 netmask 255.255.255.0 {
  range 11.12.13.10 11.12.13.100;
  option domain-name-servers 11.12.13.1;
  option domain-name "voip.com";
  option routers 11.12.13.1;
  option broadcast-address 11.12.13.255;
  default-lease-time 600;
  max-lease-time 7200;
}
```

**5. `/etc/default/isc-dhcp-server`** (`ast_060`, `ast_061`)
```
INTERFACESv4="ens33"
INTERFACESv6=""
```

**6. Restart DHCP** (`ast_062`)
```
root@ServerVoIP:/# /etc/init.d/isc-dhcp-server restart
[ ok ] Restarting isc-dhcp-server (via systemctl): isc-dhcp-server.service.
```

**7. Instalasi Asterisk & backup** (`ast_063`, `ast_064`)
```
root@ServerVoIP:/# apt-get install asterisk -y
root@ServerVoIP:/# cp -a /etc/asterisk/sip.conf sip.conf.asli; cp -a /etc/asterisk/extensions.conf extensions.conf.asli
```

**8. `/etc/asterisk/sip.conf`** — ditambahkan di bagian paling bawah (`ast_065`)
```
[11111]
context = voice
type = friend
username = 11111
secret = 11111
host = dynamic
videosupport = yes

[22222]
context = voice
type = friend
username = 22222
secret = 22222
host = dynamic
videosupport = yes
```

**9. `/etc/asterisk/extensions.conf`** — ditambahkan di bagian paling bawah (`ast_066`)
```
[voice]
exten => 11111,1,Dial(SIP/11111)
exten => 22222,1,Dial(SIP/22222)
```

**10. Restart Asterisk** (`ast_067`)
```
root@ServerVoIP:/# /etc/init.d/asterisk restart
```

**11. Klien**
- Yealink T19 E2 (`ast_093`): menu Account → **SIP Server1: 11.12.13.1** (User Name/Password 11111/11111 dari teks jobsheet).
- Zoiper5 (`ast_098`, `ast_099`): uji transport menemukan **SIP UDP** (SIP TCP dan IAX UDP *Not found*); akun aktif tampil sebagai **22222@11.12.13.1**.

---

## C. Catatan untuk modul ajar dan bank soal

| Temuan | Pemakaian |
|---|---|
| Keterangan `option 150`, `max-dn`, dan `sw voice vlan` di teks jobsheet keliru, sedangkan perintahnya sendiri benar | Luruskan di modul ajar; jadikan pengecoh soal V04 |
| Port 2000 = SCCP (Cisco), sedangkan jobsheet B memakai SIP UDP (Zoiper hanya menemukan SIP UDP) | Soal pembeda SIP vs SCCP (V02) |
| Backup tersimpan di `/`, bukan di direktori asal | Contoh kesalahan nyata untuk soal troubleshooting & kebiasaan kerja |
| `secret` sama dengan nomor extension (11111/11111) | Bahan diskusi keamanan: kata sandi SIP mudah ditebak rawan disalahgunakan |
| Dial plan hanya `Dial()` satu prioritas, tanpa `Hangup()` | Bisa dikembangkan di pertemuan dial plan (V06) |
| `INTERFACESv4` wajib diisi; `context` di `sip.conf` harus sama dengan nama konteks `[voice]` di `extensions.conf`; Asterisk wajib direstart setelah konfigurasi diubah | Titik gagal utama untuk skenario gangguan dan soal fase Jonassen (V09) |
| Debian 9 + `sip.conf` (chan_sip) | Versi lama; sebutkan bahwa Asterisk modern memakai `pjsip.conf` |
