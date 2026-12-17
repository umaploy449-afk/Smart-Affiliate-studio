import streamlit as st
from affiliate_studio.db import init_db, add_product, list_products, delete_product, add_post, list_posts, update_product
from affiliate_studio.content import make_caption
from affiliate_studio.video import create_slideshow
from affiliate_studio.exporter import products_csv_bytes
from pathlib import Path
import os
import hmac
import pandas as pd

DATA_DIR = Path(os.environ.get("DATA_DIR", "data"))

st.set_page_config(page_title="Smart Affiliate Studio", page_icon="🛍️", layout="wide")

# Require a deployment secret so an internet-facing instance is not left open.
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")
if not APP_PASSWORD:
    st.error("ยังไม่ได้ตั้งค่า APP_PASSWORD ใน Cloud Environment Variables จึงปิดการเข้าใช้งานไว้เพื่อความปลอดภัย")
    st.stop()
if not st.session_state.get("authenticated", False):
    st.title("🔐 เข้าสู่ Smart Affiliate Studio")
    entered = st.text_input("รหัสผ่าน", type="password")
    if st.button("เข้าสู่ระบบ"):
        if hmac.compare_digest(entered, APP_PASSWORD):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("รหัสผ่านไม่ถูกต้อง")
    st.stop()

if st.sidebar.button("ออกจากระบบ"):
    st.session_state["authenticated"] = False
    st.rerun()

init_db()
st.title("🛍️ Smart Affiliate Studio")
st.caption("เครื่องมือจัดการงาน Shopee Affiliate แบบ Local-first • Source Code ตรวจสอบได้")

page = st.sidebar.radio("เมนูหลัก", [
    "ภาพรวม", "จัดการสินค้า", "สร้างข้อความ AI", "สร้างวิดีโอ", "ประวัติและส่งออก"
])

products = list_products()

if page == "ภาพรวม":
    st.subheader("ภาพรวมการทำงาน")
    posts = list_posts()
    a,b,c = st.columns(3)
    a.metric("สินค้าทั้งหมด", len(products))
    b.metric("งานเผยแพร่ที่บันทึก", len(posts))
    c.metric("สินค้าพร้อมทำคอนเทนต์", sum(1 for p in products if p["affiliate_url"]))
    st.info("เริ่มต้นโดยเพิ่มสินค้าในเมนู “จัดการสินค้า” จากนั้นสร้างข้อความหรือวิดีโอได้")
    if products:
        st.dataframe(pd.DataFrame(products)[["id","name","price","affiliate_url","created_at"]], use_container_width=True)

elif page == "จัดการสินค้า":
    st.subheader("เพิ่มสินค้า")
    with st.form("new_product", clear_on_submit=True):
        name = st.text_input("ชื่อสินค้า *")
        price = st.number_input("ราคา (บาท)", min_value=0.0, step=1.0)
        url = st.text_input("ลิงก์สินค้า / Affiliate URL")
        image = st.text_input("ตำแหน่งไฟล์ภาพสินค้า (ไม่บังคับ)")
        notes = st.text_area("จุดเด่น / หมายเหตุ")
        submitted = st.form_submit_button("บันทึกสินค้า")
        if submitted:
            if not name.strip():
                st.error("กรุณาระบุชื่อสินค้า")
            else:
                add_product(name.strip(), price, url.strip(), image.strip(), notes.strip())
                st.success("บันทึกสินค้าแล้ว")
                st.rerun()
    st.divider()
    st.subheader("รายการสินค้า")
    for p in list_products():
        with st.expander(f'#{p["id"]} • {p["name"]}'):
            st.write(f'ราคา: {p["price"]:,.2f} บาท')
            st.write(f'ลิงก์: {p["affiliate_url"] or "-"}')
            st.write(f'หมายเหตุ: {p["notes"] or "-"}')
            if p["image_path"]:
                st.write(f'ภาพ: {p["image_path"]}')
            if st.button("ลบสินค้า", key=f'del_{p["id"]}'):
                delete_product(p["id"])
                st.rerun()

elif page == "สร้างข้อความ AI":
    st.subheader("ผู้ช่วยเขียนข้อความโปรโมตสินค้า")
    if not products:
        st.warning("กรุณาเพิ่มสินค้าก่อน")
    else:
        options = {f'#{p["id"]} {p["name"]}': p for p in products}
        selected = st.selectbox("เลือกสินค้า", list(options))
        p = options[selected]
        tone = st.selectbox("โทนภาษา", ["เป็นกันเอง", "น่าเชื่อถือ", "สนุกสนาน", "กระชับ"])
        platform = st.selectbox("ช่องทาง", ["Facebook Reels", "TikTok", "Shopee Video", "โพสต์ทั่วไป"])
        if st.button("สร้างข้อความ"):
            caption = make_caption(p, tone, platform)
            st.text_area("ข้อความที่สร้าง", caption, height=260)
            st.download_button("ดาวน์โหลดข้อความ .txt", caption, file_name=f"caption_{p['id']}.txt")
            

elif page == "สร้างวิดีโอ":
    st.subheader("สร้างวิดีโอสไลด์โชว์จากภาพสินค้า")
    st.caption("สามารถเพิ่มข้อความและเพลงประกอบได้")

    if not products:
        st.warning("กรุณาเพิ่มสินค้าก่อน")
    else:
        options = {f'#{p["id"]} {p["name"]}': p for p in products}
        p = options[st.selectbox("เลือกสินค้า", list(options))]

        uploaded = st.file_uploader(
            "อัปโหลดภาพสินค้า",
            type=["png", "jpg", "jpeg"],
            accept_multiple_files=True
        )

        seconds = st.slider(
            "ความยาวต่อภาพ (วินาที)", 2, 8, 3
        )

        overlay_text = st.text_area(
            "ข้อความบนวิดีโอ",
            placeholder="เช่น โปรโมชันพิเศษ ราคาพิเศษ สั่งซื้อได้เลย"
        )

        uploaded_audio = st.file_uploader(
            "อัปโหลดเพลงประกอบ (MP3)",
            type=["mp3"]
        )

        if st.button("สร้าง MP4"):
            image_paths = []

            if uploaded:
                folder = DATA_DIR / "uploads"
                folder.mkdir(parents=True, exist_ok=True)

                for i, f in enumerate(uploaded):
                    dest = folder / f"product_{p['id']}_{i}_{Path(f.name).name}"
                    dest.write_bytes(f.getvalue())
                    image_paths.append(str(dest))

            elif p["image_path"] and Path(p["image_path"]).exists():
                image_paths.append(p["image_path"])

            if not image_paths:
                st.error("ยังไม่มีภาพ กรุณาอัปโหลดภาพสินค้า")
            else:
                try:
                    audio_path = None

                    if uploaded_audio:
                        audio_folder = DATA_DIR / "audio"
                        audio_folder.mkdir(parents=True, exist_ok=True)

                        audio_path = audio_folder / f"product_{p['id']}.mp3"
                        audio_path.write_bytes(uploaded_audio.getvalue())

                    out = create_slideshow(
                        image_paths,
                        str(DATA_DIR / "videos" / f"product_{p['id']}.mp4"),
                        seconds,
                        overlay_text,
                        str(audio_path) if audio_path else None
                    )

                    st.success("สร้างวิดีโอสำเร็จ")
                    st.video(out)

                    with open(out, "rb") as video_file:
                        st.download_button(
                            "ดาวน์โหลดวิดีโอ MP4",
                            video_file.read(),
                            file_name=f"product_{p['id']}.mp4",
                            mime="video/mp4"
                        )

                except Exception as e:
                    st.error(f"สร้างวิดีโอไม่สำเร็จ: {e}")
elif page == "ประวัติและส่งออก":
    st.subheader("บันทึกการเผยแพร่")
    if products:
        opts = {f'#{p["id"]} {p["name"]}': p for p in products}
        p = opts[st.selectbox("สินค้า", list(opts))]
        platform = st.selectbox("แพลตฟอร์ม", ["Facebook", "TikTok", "Shopee Video", "อื่น ๆ"])
        status = st.selectbox("สถานะ", ["เตรียมเนื้อหา", "เผยแพร่แล้ว", "ยกเลิก"])
        post_url = st.text_input("URL โพสต์ (ถ้ามี)")
        if st.button("บันทึกประวัติ"):
            add_post(p["id"], platform, status, post_url)
            st.success("บันทึกประวัติแล้ว")
    st.divider()
    history = list_posts()
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True)
    else:
        st.info("ยังไม่มีประวัติ")
    st.download_button("ส่งออกสินค้า CSV", products_csv_bytes(products), "products.csv", "text/csv")
