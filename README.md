# Smart Affiliate Studio

โปรแกรมจัดการงาน Shopee Affiliate แบบ Local-first เขียนด้วย Python และ Streamlit

## ความสามารถ
- จัดการรายการสินค้าและ Affiliate URL ใน SQLite
- สร้างข้อความโปรโมตจากข้อมูลสินค้าด้วยเทมเพลตภายในเครื่อง (ไม่ต้องใช้ API key)
- สร้างวิดีโอสไลด์โชว์แนวตั้ง MP4 จากภาพสินค้าโดยใช้ FFmpeg
- บันทึกประวัติการเผยแพร่และส่งออก CSV

## ความต้องการ
- Python 3.10 หรือใหม่กว่า
- FFmpeg (เฉพาะเมื่อต้องการสร้างวิดีโอ)
- Windows, macOS หรือ Linux

## ติดตั้งบน Windows
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## ติดตั้งบน macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

เปิดเว็บแอปที่ http://localhost:8501

## โครงสร้าง
```text
SmartAffiliateStudio/
├── app.py
├── requirements.txt
├── README.md
├── affiliate_studio/
│   ├── __init__.py
│   ├── db.py
│   ├── content.py
│   ├── video.py
│   └── exporter.py
└── data/                 # สร้างอัตโนมัติเมื่อรัน
```

## ความเป็นส่วนตัวและข้อจำกัด
- ข้อมูลสินค้าและประวัติเก็บใน SQLite บนเครื่องของผู้ใช้
- ไม่มีการดาวน์โหลด Python code จากเซิร์ฟเวอร์ภายนอก
- ไม่มีการเก็บรหัสผ่าน Shopee/Facebook, browser cookies หรือ session
- ไม่มีการ scrape เว็บไซต์หรือ tự động đăng nhập/đăng bài. ใช้ข้อมูลที่ผู้ใช้ป้อนเองหรือนำเข้าจากแหล่งที่ได้รับอนุญาต
- การเผยแพร่จริงให้ผู้ใช้ตรวจสอบและดำเนินการผ่านช่องทางทางการด้วยตนเอง
- ข้อความที่สร้างเป็นเทมเพลต ไม่ใช่การรับรองคำกล่าวอ้างสินค้า ควรตรวจสอบราคา คุณสมบัติ และเงื่อนไขก่อนเผยแพร่

## การทดสอบ
```bash
python -m compileall app.py affiliate_studio
```
