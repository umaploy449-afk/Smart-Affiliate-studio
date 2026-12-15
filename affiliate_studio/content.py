def make_caption(product, tone="เป็นกันเอง", platform="Facebook Reels"):
    name = product.get("name", "สินค้า")
    price = product.get("price", 0)
    url = product.get("affiliate_url", "")
    notes = product.get("notes", "")
    hooks = {
        "เป็นกันเอง": f"ใครกำลังมองหา {name} ลองดูตัวนี้กันค่ะ 😊",
        "น่าเชื่อถือ": f"แนะนำให้รู้จัก {name} พร้อมข้อมูลประกอบการตัดสินใจ",
        "สนุกสนาน": f"เจอไอเทมน่าสนใจแล้ว! {name} ✨",
        "กระชับ": f"{name} ไอเทมที่น่าลอง"
    }
    price_line = f"ราคาอ้างอิง {price:,.2f} บาท" if price else "ตรวจสอบราคาและโปรโมชันล่าสุดจากหน้าสินค้า"
    lines = [
        hooks.get(tone, hooks["เป็นกันเอง"]),
        notes,
        price_line,
        "รายละเอียดและราคาอาจเปลี่ยนแปลงได้ โปรดตรวจสอบก่อนสั่งซื้อ",
        f"ดูรายละเอียดสินค้า: {url}" if url else "เพิ่มลิงก์ Affiliate ก่อนเผยแพร่",
        "#Shopee #ShopeeAffiliate #รีวิวสินค้า"
    ]
    return "\n\n".join(x for x in lines if x)
