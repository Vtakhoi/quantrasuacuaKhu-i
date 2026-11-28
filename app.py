# -*- coding: utf-8 -*-
"""
APP TÍNH TIỀN QUÁN TRÀ SỮA - Streamlit
Chạy:  streamlit run app.py
"""
import html
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

# ============================================================
# 1. CẤU HÌNH QUÁN  (sửa tại đây)
# ============================================================
SHOP_NAME = "TRÀ SỮA VUI VẺ"
SHOP_ADDRESS = "110/55/22 đường số 30, phường An Nhơn, TP HCM"
SHOP_PHONE = "0357895787"

# ------------------------------------------------------------
# MENU: giá size M. Dán link ảnh vào "image":
#   Google Hình ảnh -> chuột phải vào ảnh -> "Sao chép địa chỉ hình ảnh"
#   (link nên có đuôi .jpg / .png / .webp)
# ------------------------------------------------------------
H1 = "https://png.pngtree.com/png-vector/20240529/ourmid/pngtree-bubble-boba-milk-tea-pearl-tapioca-ball-asian-favorite-drink-png-image_12523440.png"
H2 = "https://beptruong.edu.vn/cach-pha-tra-sua-matcha"
H3 = "https://www.dienmayxanh.com/vao-bep/cach-lam-tra-dao-cam-sa-da-khat-ngay-he-00787?srsltid=AY6E962wvww7V_FxVF3m2jrIcdag-KwT0HW1wT95kOIR9BDucgpU1GJb"
H4 = "https://laodong.vn/dinh-duong-am-thuc/bat-ngo-voi-nhung-loi-ich-cua-tra-vai-doi-voi-suc-khoe-1067406.ldo"
H5 = "https://oola.vn/product/ca-phe-sua/"
H6 = "https://dayphache.edu.vn/cach-lam-sinh-to-xoai"
MENU = {
    "Trà sữa trân châu": {"price": 35000, "image": https://png.pngtree.com/png-vector/20240529/ourmid/pngtree-bubble-boba-milk-tea-pearl-tapioca-ball-asian-favorite-drink-png-image_12523440.png + "Tra+sua+tran+chau"},
    "Trà sữa matcha":    {"price": 42000, "image": H2 + "Tra+sua+matcha"},
    "Trà đào cam sả":    {"price": 38000, "image": H3 + "Tra+dao+cam+sa"},
    "Trà vải":           {"price": 36000, "image": H4 + "Tra+vai"},
    "Cà phê sữa":        {"price": 30000, "image": H5 + "Ca+phe+sua"},
    "Sinh tố xoài":      {"price": 45000, "image": H6 + "Sinh+to+xoai"},
}

SIZES = {"M": 0, "L": 7000}  # phụ thu theo size
TOPPINGS = {
    "Trân châu đen": 7000,
    "Trân châu trắng": 7000,
    "Thạch dừa": 6000,
    "Pudding trứng": 8000,
    "Kem cheese": 10000,
    "Thạch trái cây": 6000,
}
SUGAR_LEVELS = [0, 30, 50, 70, 100]
ICE_LEVELS = [0, 30, 50, 70, 100]

# ============================================================
# 2. HÀM TIỆN ÍCH
# ============================================================
def money(x: float) -> str:
    """Định dạng tiền VNĐ: 35.000đ"""
    return f"{x:,.0f}".replace(",", ".") + "đ"


def item_unit_price(drink: str, size: str, toppings: list) -> int:
    return MENU[drink]["price"] + SIZES[size] + sum(TOPPINGS[t] for t in toppings)


def calc_totals(cart: list, discount_pct: float, vat_pct: float):
    subtotal = sum(i["unit_price"] * i["qty"] for i in cart)
    discount = round(subtotal * discount_pct / 100)
    after_discount = subtotal - discount
    vat = round(after_discount * vat_pct / 100)
    total = after_discount + vat
    return subtotal, discount, vat, total


def build_text_bill(bill_no, customer, cart, totals, discount_pct, vat_pct, paid, now):
    subtotal, discount, vat, total = totals
    w = 42
    lines = [
        SHOP_NAME.center(w),
        SHOP_ADDRESS.center(w),
        f"ĐT: {SHOP_PHONE}".center(w),
        "=" * w,
        "HÓA ĐƠN BÁN HÀNG".center(w),
        f"Số HĐ : {bill_no}",
        f"Ngày  : {now.strftime('%d/%m/%Y %H:%M')}",
        f"Khách : {customer or 'Khách lẻ'}",
        "-" * w,
    ]
    for idx, i in enumerate(cart, 1):
        lines.append(f"{idx}. {i['drink']} ({i['size']}) x{i['qty']}")
        if i["toppings"]:
            lines.append(f"   + {', '.join(i['toppings'])}")
        lines.append(f"   Đường {i['sugar']}% | Đá {i['ice']}%")
        if i["note"]:
            lines.append(f"   Ghi chú: {i['note']}")
        lines.append(f"   {money(i['unit_price'])} x {i['qty']} = {money(i['unit_price'] * i['qty'])}")
    lines += [
        "-" * w,
        f"Tạm tính: {money(subtotal)}".rjust(w),
        f"Giảm giá ({discount_pct:g}%): -{money(discount)}".rjust(w),
        f"VAT ({vat_pct:g}%): {money(vat)}".rjust(w),
        f"TỔNG CỘNG: {money(total)}".rjust(w),
    ]
    if paid:
        lines += [
            f"Khách đưa: {money(paid)}".rjust(w),
            f"Tiền thừa: {money(max(paid - total, 0))}".rjust(w),
        ]
    lines += ["=" * w, "Cảm ơn quý khách - Hẹn gặp lại!".center(w)]
    return "\n".join(lines)


def build_html_bill(bill_no, customer, cart, totals, discount_pct, vat_pct, paid, now, show_button=False):
    """Hóa đơn HTML khổ 80mm - in được bằng máy in nhiệt/máy in thường."""
    subtotal, discount, vat, total = totals
    e = html.escape
    rows = ""
    for i in cart:
        extra = ""
        if i["toppings"]:
            extra += f"<div class='sub'>+ {e(', '.join(i['toppings']))}</div>"
        extra += f"<div class='sub'>Đường {i['sugar']}% | Đá {i['ice']}%</div>"
        if i["note"]:
            extra += f"<div class='sub'>Ghi chú: {e(i['note'])}</div>"
        rows += (
            f"<tr><td><b>{e(i['drink'])}</b> ({i['size']})<br>{extra}</td>"
            f"<td class='c'>{i['qty']}</td>"
            f"<td class='r'>{money(i['unit_price'] * i['qty'])}</td></tr>"
        )
    paid_html = ""
    if paid:
        paid_html = (
            f"<tr><td colspan='2'>Khách đưa</td><td class='r'>{money(paid)}</td></tr>"
            f"<tr><td colspan='2'>Tiền thừa</td><td class='r'>{money(max(paid - total, 0))}</td></tr>"
        )
    button = ("<button class='noprint' onclick='window.print()' style='width:100%;padding:10px;"
              "font-size:15px;background:#ff4b4b;color:#fff;border:none;border-radius:8px;"
              "cursor:pointer;margin-top:10px;'>🖨️ In hóa đơn</button>") if show_button else ""
    return f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Hóa đơn {e(bill_no)}</title>
<style>
  @page {{ size: 80mm auto; margin: 3mm; }}
  body {{ font-family: 'Courier New', monospace; font-size: 13px; width: 74mm; margin: 0 auto; color:#000; }}
  h2,h3,p {{ margin: 2px 0; text-align: center; }}
  table {{ width: 100%; border-collapse: collapse; }}
  td {{ padding: 3px 0; vertical-align: top; }}
  .r {{ text-align: right; }} .c {{ text-align: center; }}
  .sub {{ font-size: 11px; color: #333; }}
  hr {{ border: none; border-top: 1px dashed #000; margin: 6px 0; }}
  @media print {{ .noprint {{ display: none; }} }}
  .total td {{ font-size: 16px; font-weight: bold; }}
</style></head><body>
<h2>{e(SHOP_NAME)}</h2>
<p>{e(SHOP_ADDRESS)}</p><p>ĐT: {e(SHOP_PHONE)}</p>
<hr><h3>HÓA ĐƠN BÁN HÀNG</h3>
<p>Số HĐ: {e(bill_no)}</p>
<p>{now.strftime('%d/%m/%Y %H:%M')}</p>
<p>Khách: {e(customer or 'Khách lẻ')}</p>
<hr>
<table>
  <tr><td><b>Món</b></td><td class="c"><b>SL</b></td><td class="r"><b>T.Tiền</b></td></tr>
  {rows}
</table>
<hr>
<table>
  <tr><td colspan="2">Tạm tính</td><td class="r">{money(subtotal)}</td></tr>
  <tr><td colspan="2">Giảm giá ({discount_pct:g}%)</td><td class="r">-{money(discount)}</td></tr>
  <tr><td colspan="2">VAT ({vat_pct:g}%)</td><td class="r">{money(vat)}</td></tr>
  <tr class="total"><td colspan="2">TỔNG CỘNG</td><td class="r">{money(total)}</td></tr>
  {paid_html}
</table>
<hr><p>Cảm ơn quý khách - Hẹn gặp lại!</p>
{button}
</body></html>"""


# ============================================================
# 3. GIAO DIỆN
# ============================================================
st.set_page_config(page_title=f"{SHOP_NAME} - POS", page_icon="🧋", layout="wide")

if "cart" not in st.session_state:
    st.session_state.cart = []
if "bill_no" not in st.session_state:
    st.session_state.bill_no = datetime.now().strftime("HD%y%m%d%H%M%S")

st.title(f"🧋 {SHOP_NAME}")
st.caption("Phần mềm tính tiền & in hóa đơn")

col_order, col_bill = st.columns([1.15, 1], gap="large")

# ---------------------- CỘT TRÁI: GỌI MÓN ----------------------
with col_order:
    st.subheader("1. Chọn món")

    drink = st.selectbox(
        "Loại nước", list(MENU.keys()),
        format_func=lambda d: f"{d} - {money(MENU[d]['price'])}",
    )

    img_col, opt_col = st.columns([1, 1.3])
    with img_col:
        st.image(MENU[drink]["image"], caption=drink, use_container_width=True)

    with opt_col:
        size = st.radio("Size", list(SIZES.keys()), horizontal=True,
                        format_func=lambda s: f"{s} (+{money(SIZES[s])})" if SIZES[s] else f"{s}")
        sugar = st.select_slider("Phần trăm đường", options=SUGAR_LEVELS, value=100,
                                 format_func=lambda v: f"{v}%")
        ice = st.select_slider("Phần trăm đá", options=ICE_LEVELS, value=100,
                               format_func=lambda v: f"{v}%")

    toppings = st.multiselect(
        "Topping", list(TOPPINGS.keys()),
        format_func=lambda t: f"{t} (+{money(TOPPINGS[t])})",
    )
    qty_col, note_col = st.columns([1, 2])
    qty = qty_col.number_input("Số lượng", min_value=1, max_value=50, value=1, step=1)
    note = note_col.text_input("Ghi chú", placeholder="Ví dụ: ít ngọt, mang đi...")

    unit_price = item_unit_price(drink, size, toppings)
    st.info(f"Đơn giá: **{money(unit_price)}** × {qty} = **{money(unit_price * qty)}**")

    if st.button("➕ Thêm vào hóa đơn", type="primary", use_container_width=True):
        st.session_state.cart.append({
            "drink": drink, "size": size, "toppings": list(toppings),
            "sugar": sugar, "ice": ice, "qty": int(qty),
            "note": note.strip(), "unit_price": unit_price,
        })
        st.rerun()

    with st.expander("📋 Xem menu kèm hình ảnh"):
        cols = st.columns(3)
        for idx, (name, info) in enumerate(MENU.items()):
            with cols[idx % 3]:
                st.image(info["image"], use_container_width=True)
                st.markdown(f"**{name}**  \n{money(info['price'])}")

# ---------------------- CỘT PHẢI: HÓA ĐƠN ----------------------
with col_bill:
    st.subheader("2. Hóa đơn")
    customer = st.text_input("Tên khách hàng (không bắt buộc)")

    if not st.session_state.cart:
        st.warning("Chưa có món nào. Hãy chọn món ở bên trái.")
    else:
        for idx, i in enumerate(st.session_state.cart):
            c1, c2 = st.columns([5, 1])
            tp = f" + {', '.join(i['toppings'])}" if i["toppings"] else ""
            c1.markdown(
                f"**{i['drink']}** ({i['size']}) × {i['qty']}  \n"
                f"<small>Đường {i['sugar']}% | Đá {i['ice']}%{tp}"
                f"{' | ' + i['note'] if i['note'] else ''}</small>  \n"
                f"{money(i['unit_price'] * i['qty'])}",
                unsafe_allow_html=True,
            )
            if c2.button("🗑️", key=f"del_{idx}", help="Xóa món"):
                st.session_state.cart.pop(idx)
                st.rerun()
            st.divider()

        d_col, v_col = st.columns(2)
        discount_pct = d_col.number_input("Giảm giá (%)", 0.0, 100.0, 0.0, step=5.0)
        vat_pct = v_col.number_input("VAT (%)", 0.0, 20.0, 0.0, step=1.0)

        totals = calc_totals(st.session_state.cart, discount_pct, vat_pct)
        subtotal, discount, vat, total = totals

        st.write(f"Tạm tính: **{money(subtotal)}**")
        st.write(f"Giảm giá: **-{money(discount)}**")
        st.write(f"VAT: **{money(vat)}**")
        st.metric("💰 TỔNG TIỀN BILL", money(total))

        paid = st.number_input("Khách đưa (đ)", min_value=0, value=0, step=1000)
        if paid:
            if paid >= total:
                st.success(f"Tiền thừa trả khách: {money(paid - total)}")
            else:
                st.error(f"Còn thiếu: {money(total - paid)}")

        now = datetime.now()
        bill_no = st.session_state.bill_no
        args = (bill_no, customer, st.session_state.cart, totals, discount_pct, vat_pct, paid, now)

        st.subheader("3. Xuất / In hóa đơn")
        html_bill = build_html_bill(*args)
        text_bill = build_text_bill(*args)

        b1, b2 = st.columns(2)
        b1.download_button("⬇️ Tải hóa đơn (HTML - in)", html_bill.encode("utf-8"),
                           file_name=f"{bill_no}.html", mime="text/html",
                           use_container_width=True)
        b2.download_button("⬇️ Tải hóa đơn (TXT)", text_bill.encode("utf-8"),
                           file_name=f"{bill_no}.txt", mime="text/plain",
                           use_container_width=True)

        with st.expander("👁️ Xem trước & In hóa đơn", expanded=True):
            # Nút in nằm trong khung hóa đơn nên chỉ in đúng nội dung bill
            components.html(build_html_bill(*args, show_button=True), height=600, scrolling=True)
            st.caption("Mẹo: tải file HTML, mở bằng trình duyệt rồi nhấn Ctrl+P để in "
                       "đúng khổ giấy 80mm trên máy in nhiệt.")

        if st.button("✅ Thanh toán xong - Tạo hóa đơn mới", use_container_width=True):
            st.session_state.cart = []
            st.session_state.bill_no = datetime.now().strftime("HD%y%m%d%H%M%S")
            st.rerun()
