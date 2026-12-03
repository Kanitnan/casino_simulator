# Casino Simulator (เกมจำลองคาสิโนเพื่อการเรียนรู้ความน่าจะเป็น)

โปรเจครายวิชา CSS111 Exploring Computer Science เขียนด้วย Python ทำงานบน Terminal
**ใช้เครดิตสมมติเท่านั้น ไม่มีการเติมหรือถอนเงินจริง** วัตถุประสงค์คือให้ผู้เล่นเห็นด้วยตนเองว่า
เล่นนาน ๆ แล้วเจ้ามือได้เปรียบเสมอ (House Edge)

ผู้จัดทำ: นายคนิตนันท์ ไตรภูมิ (รหัสนักศึกษา 69090500404)
GitHub: https://github.com/Kanitnan/casino_simulator.git

## คุณสมบัติ
- สมัครสมาชิก / เข้าสู่ระบบ (เก็บรหัสผ่านแบบ Hash + Salt ไม่เก็บรหัสผ่านจริง)
- เล่นเกม: วางเดิมพัน แล้วสุ่มเลข 0-9 จำนวน 3 ช่อง
- โหมดจำลองหลายตา: จำลองกี่พันตาก็ได้ แล้วสรุป RTP และกำไร/ขาดทุน
- เก็บประวัติและสถิติการเล่นใน SQLite
- รีเซ็ตเครดิตสมมติเมื่อเครดิตหมด

## กติกาเกม
| ผลที่ออก | เงื่อนไข | เงินรางวัล | ความน่าจะเป็น |
|---|---|---|---|
| JACKPOT | 7 7 7 | x300 | 1/1000 |
| TRIPLE | เลขเหมือนกันทั้ง 3 ช่อง (ยกเว้น 777) | x60 | 9/1000 |
| LOSE | กรณีอื่น ๆ | x0 | 990/1000 |

RTP ทางทฤษฎี = 0.001×300 + 0.009×60 = **0.84** (เจ้ามือได้เปรียบ 16%)
เครดิตเริ่มต้น 1,000 | เดิมพันขั้นต่ำ 10

## ความต้องการของระบบ
- Python 3.8 ขึ้นไป
- ไม่ต้องติดตั้งไลบรารีเพิ่ม (ใช้เฉพาะ Standard Library: sqlite3, hashlib, random, unittest)

## วิธีติดตั้งและรัน
```bash
git clone https://github.com/Kanitnan/casino_simulator.git
cd casino_simulator
python main.py
```
ไฟล์ฐานข้อมูล `casino.db` จะถูกสร้างอัตโนมัติในโฟลเดอร์เดียวกัน

## วิธีรันชุดทดสอบ
```bash
python -m unittest discover -v
```
ควรได้ผล `Ran 30 tests ... OK` (รายละเอียดอยู่ใน `docs/TEST_CASES.md`)

## ตัวอย่างการใช้งาน
หมายเหตุ: ข้อความที่แสดงในโปรแกรมเป็นภาษาอังกฤษ
```
1) Log in  2) Register  0) Quit
Choose: 2            <- สมัครสมาชิก
...
Credit 1000 | Bet amount (0 = back to menu): 100
  [ 8 3 5 ]  ->  LOSE
  Remaining credit: 900
```

## ความหมายของเมนู
| เมนูผู้เล่น | หน้าที่ |
|---|---|
| 1) Play | เล่นเกม วางเดิมพันทีละตา (พิมพ์ 0 เพื่อกลับ) |
| 2) Simulate many rounds | จำลองหลายตาเพื่อดู RTP จริงเทียบกับค่าทฤษฎี |
| 3) History/Stats | ดู 10 ตาล่าสุดและสถิติรวม |
| 4) Rules | แสดงกติกา |
| 5) Reset credit | รีเซ็ตเครดิตกลับเป็น 1,000 (ประวัติยังอยู่) |
| 0) Log out | ออกจากระบบ |

## โครงสร้างโปรเจค
```
casino_simulator/
├── main.py              # เมนูและการโต้ตอบกับผู้ใช้ (UI)
├── README.md            # ไฟล์นี้
├── casino/
│   ├── __init__.py
│   ├── game.py          # ตรรกะเกม: สุ่ม ตัดสินผล จ่ายรางวัล จำลอง
│   ├── database.py      # SQLite: ตาราง Players, Rounds
│   └── auth.py          # Hash รหัสผ่าน
├── tests/               # Unit Tests 30 กรณี
│   ├── __init__.py
│   ├── test_game.py
│   └── test_database.py
└── docs/
    ├── TEST_CASES.md    # ตารางกรณีทดสอบ
    └── REPORT.md        # รายงานโครงงาน
```

## เชื่อมโยงกับเนื้อหาที่เรียน (ย่อ)
- **Ch10 Databases:** Primary/Foreign Key, Normalization, SQL (CRUD), Transaction
- **Operating Systems:** Authentication และ Isolation (Security Management)
- **Software Engineering:** Functional/Non-functional Requirements, สถาปัตยกรรมแยกชั้น, Unit/Regression Test
- **Python Iterations:** `while` และ `for` ในเมนู การเล่นหลายตา และการจำลอง
