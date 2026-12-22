# Tanqory Draft Preview

[ภาษาไทย](#วิธีใช้) · [Direct download from Tanqory](https://github.com/tanqory/mcp-connectors/releases/download/preview-v1.0.0/tanqory-preview-1.0.0.zip)

Edit plain text on an existing AI draft in your own browser. This works independently of your chat client's MCP Apps support. Use a trusted desktop with Python 3.10 or newer. Extract the archive and run the command from its folder. Replace `my-shop` with your store handle.

```sh
python3 tanqory_preview.py --store my-shop
```

1. Verify the store on the Tanqory consent screen. Partners should select the development store under their organization, then grant Store access separately. The helper requests `read_themes` and `write_themes`. The server permission covers more than this helper uses. The helper only sends draft edits and has no publication command.
2. Choose the number of an existing AI draft in the terminal. If none are listed, request a new AI draft through Tanqory Store first. The command opens the homepage. Add `--template cart` or `--template search` for another supported template.
3. In the browser choose **Edit live preview**. Edit text in the section cards below the capture. Select **Review edits**, check the previous and proposed values, then **Confirm and save draft**. Compare the new desktop and mobile captures. Layout, images, custom themes and direct canvas editing require Studio.
4. If a confirmed save cannot load the new images, choose **Refresh images without saving again**. If that fails, inspect the saved draft in Studio before trying another edit. The editor checks the draft for changes before saving. Avoid concurrent edits because the server offers no exclusive lock.
5. Stop with Ctrl+C and close the tab. The local host also closes after 12 minutes. Relaunch the command after a reload or session timeout. Sign out of **Tanqory Draft Preview** under **Account → Security → Signed-in devices** when finished.

Keep the browser address private. The host listens on the loopback interface only. It checks the editor version, restricts the draft and template and keeps the OAuth token in process memory. A changed editor version requires a matching helper update.

## วิธีใช้

ดาวน์โหลด ZIP แล้วแตกไฟล์ ใช้ Python 3.10 ขึ้นไป เปิดเทอร์มินัลในโฟลเดอร์ที่แตกไฟล์ เปลี่ยน `my-shop` เป็นรหัสร้าน หากใช้ Partners ให้เลือกร้านพัฒนาในองค์กรที่ถูกต้องแล้วอนุญาต Store แยกต่างหาก

```sh
python3 tanqory_preview.py --store my-shop --language th
```

1. ตรวจชื่อร้านก่อนให้สิทธิ์อ่านและเขียนธีม สิทธิ์ของระบบครอบคลุมมากกว่าที่โปรแกรมใช้ โปรแกรมบันทึกเฉพาะร่างและไม่มีคำสั่งเผยแพร่
2. เลือกหมายเลขร่าง AI ในเทอร์มินัล ถ้ายังไม่มีให้สร้างร่างผ่าน Tanqory Store ก่อน ค่าเริ่มต้นคือหน้าแรก ใช้ `--template cart` หรือ `--template search` สำหรับตะกร้าหรือหน้าค้นหา
3. เลือก **แก้ไขบนตัวอย่างสด** แก้ข้อความในการ์ดใต้ภาพ กด **ตรวจการแก้ไข** แล้วอ่านค่าก่อนและหลัง เลือก **ยืนยันและบันทึกร่าง** ตรวจภาพใหม่ทั้งบนคอมพิวเตอร์และมือถือ หากต้องการแก้เลย์เอาต์ รูปภาพ หรือคลิกแก้บนหน้าเว็บโดยตรง ให้ใช้ Studio
4. หลีกเลี่ยงการแก้ร่างเดียวกันพร้อมกัน หากภาพยังไม่พร้อมหลังบันทึก เลือก **ขอภาพใหม่โดยไม่บันทึกซ้ำ** หากยังไม่สำเร็จให้ตรวจร่างใน Studio ก่อนแก้ไขต่อ
5. อย่าแชร์ที่อยู่หน้าแก้ไข ปิดด้วย Ctrl+C และปิดแท็บ โปรแกรมหยุดเองใน 12 นาที หากโหลดหน้าใหม่หรือหมดเวลาให้เริ่มจากคำสั่งเดิม เมื่อเสร็จแล้วให้ออกจากระบบเฉพาะ **Tanqory Draft Preview** ในบัญชี เมนูความปลอดภัย รายการอุปกรณ์ที่ลงชื่อเข้าใช้
