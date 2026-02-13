import streamlit as st
from PIL import Image
import math
import io

# --- ส่วนการคำนวณหลัก (Logic เดิมที่ปรับปรุงแล้ว) ---
def process_images(label_file, box_files, box_h, cols, padding):
    # 1. จัดการรูป Label
    label_img = Image.open(label_file)
    
    # 2. จัดการรูปประกอบ (หมุนเป็นแนวนอนอัตโนมัติ)
    resized_boxes = []
    for uploaded_file in box_files:
        img = Image.open(uploaded_file)
        if img.height > img.width:
            img = img.rotate(90, expand=True)
        
        aspect = img.width / img.height
        new_w = int(box_h * aspect)
        resized_boxes.append(img.resize((new_w, box_h), Image.Resampling.LANCZOS))

    # 3. คำนวณ Grid
    num_boxes = len(resized_boxes)
    rows = math.ceil(num_boxes / cols)
    total_grid_height = (rows * box_h) + (padding * (rows - 1))
    
    # ปรับขนาด Label ให้สูงเท่า Grid
    label_aspect = label_img.width / label_img.height
    label_new_w = int(total_grid_height * label_aspect)
    label_final = label_img.resize((label_new_w, total_grid_height), Image.Resampling.LANCZOS)

    # 4. สร้างรูปผลลัพธ์
    grid_row_widths = []
    for r in range(rows):
        row_imgs = resized_boxes[r*cols : (r+1)*cols]
        grid_row_widths.append(sum(img.width for img in row_imgs) + (padding * (len(row_imgs)-1)))
    
    total_width = label_final.width + padding + max(grid_row_widths)
    new_image = Image.new('RGB', (total_width, total_grid_height), color=(255, 255, 255))
    new_image.paste(label_final, (0, 0))

    curr_y = 0
    for r in range(rows):
        curr_x = label_final.width + padding
        for img in resized_boxes[r*cols : (r+1)*cols]:
            new_image.paste(img, (curr_x, curr_y))
            curr_x += img.width + padding
        curr_y += box_h + padding
    
    return new_image

# --- ส่วนหน้าตาแอป (UI) ---
st.set_page_config(page_title="Image Combiner Tool", layout="wide")
st.title("📸 ระบบรวมรูปภาพอัตโนมัติ (Label + Boxes)")
st.write("อัปโหลดใบปะหน้าและรูปกล่อง ระบบจะจัดเรียงและหมุนรูปให้อัตโนมัติ")

with st.sidebar:
    st.header("⚙️ ตั้งค่าการจัดวาง")
    box_h = st.slider("ความสูงรูปประกอบ (Pixel)", 300, 800, 400)
    cols = st.number_input("จำนวนคอลัมน์ฝั่งขวา", 1, 5, 2)
    padding = st.slider("ระยะห่างระหว่างรูป", 0, 50, 20)

col1, col2 = st.columns(2)

with col1:
    label_file = st.file_uploader("1️⃣ อัปโหลดรูปใบปะหน้า (Label)", type=['jpg', 'jpeg', 'png'])

with col2:
    box_files = st.file_uploader("2️⃣ อัปโหลดรูปกล่อง (เลือกได้หลายรูป)", type=['jpg', 'jpeg', 'png'], accept_multiple_files=True)

if label_file and box_files:
    if st.button("🚀 เริ่มประมวลผลรูปภาพ"):
        with st.spinner('กำลังรวมรูปภาพ...'):
            result_img = process_images(label_file, box_files, box_h, cols, padding)
            
            # แสดงผลลัพธ์
            st.image(result_img, caption="Preview ผลลัพธ์", use_column_width=True)
            
            # ปุ่มดาวน์โหลด
            buf = io.BytesIO()
            result_img.save(buf, format="JPEG", quality=95)
            byte_im = buf.getvalue()
            
            st.download_button(
                label="📥 ดาวน์โหลดรูปภาพที่รวมแล้ว",
                data=byte_im,
                file_name="combined_result.jpg",
                mime="image/jpeg"
            )
else:
    st.info("กรุณาอัปโหลดรูปภาพให้ครบทั้งสองส่วนเพื่อเริ่มทำงาน")