# ย้ายไปทำต่อในแชท Claude ปกติ (หรือ ChatGPT)

> ถ้า [PR #1](https://github.com/Cakepp/Revamp_cloudling-arcana/pull/1) ยังไม่ merge งานล่าสุดอยู่ที่ branch `claude/project-thread-0k3gsx` ไม่ใช่ `main` ต้องเลือก branch นี้ก่อนเริ่มหรือก่อนโหลด ZIP

## ทางที่ 1 (แนะนำ): Claude Code ที่ claude.ai/code เลือก repo นี้

แก้ไฟล์ รันทดสอบ และ push ได้เอง วางข้อความนี้:

> ทำเกม Cloudling Arcana ฉบับใหม่ต่อใน repo นี้ อ่าน NOTES.md กับ docs/03-phase1.md ก่อน แล้วทำตามกติกาใน NOTES.md ตอบภาษาไทยใช้ครับ งานที่อยากให้ทำคือ: ...

## ทางที่ 2: แชทธรรมดา

แชทธรรมดา push ขึ้น GitHub เองไม่ได้ ต้องเอาไฟล์ที่ได้กลับมาใส่เอง แนบไฟล์ zip ของ repo (หน้า GitHub ปุ่ม Code → Download ZIP) แล้ววาง:

> นี่คือเกม Cloudling Arcana ฉบับใหม่ แตก zip แล้วอ่าน NOTES.md กับ docs/03-phase1.md ก่อน ทำตามกติกาในนั้น ตอบภาษาไทยใช้ครับ
> ทำเสร็จให้รัน `node tools/pack.js` แล้วส่ง preview/test-game.html ให้ลองเล่น พร้อมไฟล์ที่แก้ทั้งหมด
> งานที่อยากให้ทำคือ: ...

ถ้าแนบ zip ไม่ได้ ให้แนบอย่างน้อย: `NOTES.md`, `docs/03-phase1.md`, ไฟล์ใน `game/js/` ทั้งหมด, `game/index.html`, `game/css/style.css` (แก้ภาพต้องมี `art/tools/` ด้วย)

## สิ่งที่คนทำต่อต้องรู้

1. ต้องมี Node กับ Python (Pillow, numpy) การทดสอบใช้ Playwright
2. ลำดับ: แก้ภาพ → `python3 art/tools/build.py` · แก้ตัวเลขจากเกมเดิม → `node tools/make_data.js` · จบงาน → `node tools/pack.js`
3. ทดสอบ: `node tools/test/story.js` (เล่นเรื่องจบ + เซฟเก่า) และ `node tools/test/play.js` (ทุกอาชีพ) ต้องขึ้น `no errors`
4. `compare-old.js` ต้องใช้ไฟล์เกมเดิม ถ้าไม่มี อย่าแก้ `rules.js` ส่วนสูตร
5. หน้าทดสอบ https://claude.ai/artifact/FVAnU9g3QEGpivLSkUNFmd เป็นของบัญชี Cake
