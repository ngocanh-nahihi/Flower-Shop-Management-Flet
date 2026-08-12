import flet as ft
import os, base64
import database as db

# Tạo biến toàn cục để lưu bộ nhớ đệm ảnh (Cache)
CACHE_ANH_KHACH = {}


# Mã hóa ảnh sang dạng chuỗi Base64 và Cache lại để flet hiển thị mượt mà
def lay_anh_khach(ma):
    # Nếu ảnh đã được load 1 lần, lấy luôn từ cache trong rAM ra xài
    if ma in CACHE_ANH_KHACH:
        return CACHE_ANH_KHACH[ma]

    m = {  # load ảnh hoa từ thư mục
        "H01": "bo-hoa-huong-duong",
        "H02": "bo-hoa-mau-don",
        "H03": "bo-hoa-lan-ho-diep",
        "H04": "bo-hoa-hong-do",
        "H05": "bo-hoa-hong-hong",
        "H06": "bo-hoa-hong-trang"}
    try:
        base_path = os.path.dirname(os.path.abspath(__file__))
        ten = m.get(ma)
        path = os.path.join(base_path, "ảnh", f"{ten}.jpg") if ten else ""
        if not path or not os.path.exists(path): path = os.path.join(base_path, "ảnh", f"{ma}.jpg")
        # thuật toán đọc file ảnh và mã hóa base64
        if os.path.exists(path):
            with open(path, "rb") as f:
                chuoi_base64 = f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode('utf-8')}"
                CACHE_ANH_KHACH[ma] = chuoi_base64  # Lưu vào cache ngay sau khi mã hóa
                return chuoi_base64
    except:
        pass

    link_tam = f"https://picsum.photos/seed/{ma}/300/300"
    CACHE_ANH_KHACH[ma] = link_tam  # Lưu ảnh tạm vào cache luôn
    return link_tam


def lay_anh_qr():
    try:
        base_path = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_path, "ảnh", "qr.jpg")
        if os.path.exists(path):
            with open(path, "rb") as f: return f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode('utf-8')}"
    except:
        pass
    return "https://upload.wikimedia.org/wikipedia/commons/d/d0/QR_code_for_mobile_English_Wikipedia.svg"


# Giao diện chính dành cho khách
def hien_thi_shop_hoa(page: ft.Page, tai_khoan: str, vai_tro: str, on_logout):
    page.clean()
    page.bgcolor = "#FFF5F7"
    vung_noi_dung = ft.Column(expand=True, scroll="auto")
    vung_grid_hoa = ft.Column(expand=True)
    gio_hang = {}
    tu_khoa = ""
    vung_grid_hoa = ft.Column(expand=True)
    gio_hang = {}
    tu_khoa = ""
    ds_hoa_cache = {}  # thêm biến này để lưu cache database

    # thêm chức năng bagde bằng stack ( cách an toàn nhất để chống lỗi )
    btn_gio_hang = ft.ElevatedButton("Giỏ hàng 🛒", on_click=lambda e: show_cart(e))

    # Tạo một cục tròn màu đỏ chứa con số
    lbl_so_luong_badge = ft.Text("0", size=11, color="white", weight="bold")
    cuc_do_badge = ft.Container(
        content=lbl_so_luong_badge,
        bgcolor="red700",
        width=20, height=20, border_radius=10,
        alignment=ft.Alignment(0, 0),  # Dùng tọa độ (0,0) để căn giữa tuyệt đối cho mọi phiên bản
        visible=False,  # Mặc định ẩn khi giỏ trống
        right=0, top=0  # Ép sát lên góc trên bên phải
    )

    # Bọc nút bấm và cục đỏ vào Stack để chúng đè lên nhau
    vung_gio_hang_badge = ft.Stack([
        ft.Container(content=btn_gio_hang, padding=ft.padding.only(top=5, right=5)),
        cuc_do_badge
    ])

    # Cập nhật số lượng hiển thị trên góc Giỏ hàng (Badge)
    def cap_nhat_badge():
        tong_sl = sum(i["sl"] for i in gio_hang.values())
        lbl_so_luong_badge.value = str(tong_sl)
        cuc_do_badge.visible = tong_sl > 0  # Có hoa thì mới hiện cục đỏ
        try:
            cuc_do_badge.update()
        except:
            pass

    def xac_nhan_thoat(e):
        d_dx.open = False
        page.update()
        on_logout()

    d_dx = ft.AlertDialog(title=ft.Text("Đăng xuất? 🚪"), content=ft.Text("Bbi muốn rời đi thiệt hả?"), actions=[
        ft.TextButton("Hủy ❌", on_click=lambda _: setattr(d_dx, "open", False) or page.update()),
        ft.ElevatedButton("Thoát", bgcolor="pink700", color="white", on_click=xac_nhan_thoat)])
    page.overlay.append(d_dx)

    def mo_dang_xuat(e):
        d_dx.open = True
        page.update()

    def xoa_sp(ma):
        if ma in gio_hang:
            del gio_hang[ma]
            cap_nhat_badge()  # Cập nhật lại số đỏ trên góc
            show_cart(None)

    def them_vao_gio(hoa):
        sl_co = gio_hang[hoa.ma]["sl"] if hoa.ma in gio_hang else 0
        if sl_co < hoa.sl:
            if hoa.ma in gio_hang:
                gio_hang[hoa.ma]["sl"] += 1
            else:
                gio_hang[hoa.ma] = {"hoa": hoa, "sl": 1}
            cap_nhat_badge()  # Cập nhật lại số đỏ trên góc
            page.snack_bar = ft.SnackBar(ft.Text(f"🛒 Đã thêm {hoa.ten} vào giỏ!"), bgcolor="green")
            page.snack_bar.open = True
        else:
            page.snack_bar = ft.SnackBar(ft.Text(f"⚠️ Kho chỉ còn {hoa.sl} bó!"), bgcolor="red")
            page.snack_bar.open = True
        page.update()

    def mua_ngay(hoa):
        gio_hang.clear()
        gio_hang[hoa.ma] = {"hoa": hoa, "sl": 1}
        cap_nhat_badge()  # Cập nhật lại số đỏ trên góc
        xu_ly_thanh_toan(None)

    def thuc_hien_tim(val):
        nonlocal tu_khoa
        tu_khoa = val.strip().lower()
        render_grid_hoa()

    txt_tim = ft.TextField(label="Tìm nhanh mã hoặc tên hoa...",prefix_icon="search", expand=True,border_color="pink",border_radius=10,on_change=lambda e: thuc_hien_tim(e.control.value))

    def render_grid_hoa():
        vung_grid_hoa.controls.clear()
        ds = ds_hoa_cache # Lấy từ cache ra xài

        grid = ft.GridView(expand=True, runs_count=4, max_extent=270, spacing=20, run_spacing=20,child_aspect_ratio=0.62)
        co_hoa_khong = False

        for h in ds.values():
            # áp dụng bộ lọc tìm kiếm
            if tu_khoa and (tu_khoa not in h.ten.lower() and tu_khoa not in h.ma.lower()): continue
            co_hoa_khong = True
            het_hang = h.sl <= 0

            grid.controls.append(ft.Container(
                content=ft.Column([
                    ft.Stack([
                        ft.Image(src=lay_anh_khach(h.ma), height=180, width=float("inf"), fit="cover",border_radius=12),
                        ft.Container(ft.Text(f" {h.ma} ", color="white", size=11, weight="bold"), bgcolor="pink700",border_radius=8, top=10, left=10)
                    ]),
                    ft.Column([
                        ft.Text(h.ten, weight="bold", size=16, color="pink900", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"💰 {h.gia:,.0f} đ", color="red700", weight="bold", size=15),
                        ft.Text(f"📦 Kho còn: {h.sl} bó", size=13, color="orange700" if not het_hang else "red",weight="bold"),
                        ft.Text(f"✨ {getattr(h, 'yn', 'Ý nghĩa may mắn')}", size=12, italic=True, text_align="center", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                    ], horizontal_alignment="center", spacing=3),
                    ft.Row([
                        ft.ElevatedButton("Hết hàng 🚫" if het_hang else "Giỏ hàng 🛒",bgcolor="grey" if het_hang else "white",color="white" if het_hang else "pink700", disabled=het_hang,on_click=lambda _, x=h: them_vao_gio(x), expand=True,style=ft.ButtonStyle(padding=10, shape=ft.RoundedRectangleBorder(radius=8))),
                        ft.ElevatedButton("Hết hàng 🚫" if het_hang else "Mua ngay 💳",bgcolor="grey" if het_hang else "pink700", color="white", disabled=het_hang,on_click=lambda _, x=h: mua_ngay(x), expand=True, style=ft.ButtonStyle(padding=10, shape=ft.RoundedRectangleBorder(radius=8)))
                    ], alignment="center", spacing=10)
                ], horizontal_alignment="center", alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                bgcolor="white", padding=15, border_radius=15, shadow=ft.BoxShadow(blur_radius=10, color="pink100")
            ))

        if not co_hoa_khong:
            vung_grid_hoa.controls.append(ft.Container(
                ft.Text("Mã hoặc tên hoa không tồn tại trong shop! 🥲", size=18, color="red", weight="bold"),
                alignment=ft.Alignment(0, 0), padding=40))
        else:
            vung_grid_hoa.controls.append(grid)
        try: vung_grid_hoa.update()
        except: pass

    def load_shop(e=None):
        nonlocal ds_hoa_cache
        ds_hoa_cache = db.lay_danh_sach_hoa() # CHỈ GỌI DATABASE 1 LẦN DUY NHẤT LÚC MỞ TRANG
        vung_noi_dung.controls.clear()
        vung_noi_dung.horizontal_alignment = ft.CrossAxisAlignment.START
        vung_noi_dung.controls.append(ft.Container(content=ft.Row([txt_tim]), padding=ft.padding.only(bottom=10)))
        vung_noi_dung.controls.append(vung_grid_hoa)
        txt_tim.value = ""
        thuc_hien_tim("")
        page.update()

    # form thanh toán chính
    def xu_ly_thanh_toan(e):
        try:
            if not gio_hang:
                page.snack_bar = ft.SnackBar(ft.Text("Giỏ hàng trống bbi ơi! 🛒"), bgcolor="orange")
                page.snack_bar.open = True
                page.update()
                return

            txt_ten = ft.TextField(label="Tên người nhận 👤", border_color="pink400", border_radius=12, bgcolor="#FFFDFE", label_style=ft.TextStyle(size=14, color="pink700"), height=55)
            txt_sdt = ft.TextField(label="Số điện thoại (đúng 10 số) 📱", border_color="pink400", border_radius=12, bgcolor="#FFFDFE", input_filter=ft.InputFilter(allow=True, regex_string=r"^[0-9]{0,10}$"), label_style=ft.TextStyle(size=14, color="pink700"), height=55)
            txt_email = ft.TextField(label="Email (Sẽ tự thêm @gmail.com) 📧", border_color="pink400", border_radius=12, bgcolor="#FFFDFE", label_style=ft.TextStyle(size=14, color="pink700"), height=55)
            txt_dia_chi = ft.TextField(label="Địa chỉ giao hàng 🏠", border_color="pink400", border_radius=12, bgcolor="#FFFDFE", label_style=ft.TextStyle(size=14, color="pink700"), height=55)
            txt_loi_nhan = ft.TextField(label="Lời nhắn gửi kèm 💌 (Tùy chọn)", border_color="pink400", border_radius=12, bgcolor="#FFFDFE", label_style=ft.TextStyle(size=14, color="pink700"), multiline=True, min_lines=2, max_lines=2)

            vung_ds_hd = ft.Column(tight=True, scroll=ft.ScrollMode.AUTO, spacing=5)
            lbl_tong = ft.Text("", size=22, color="red700", weight="bold")

            phuong_thuc_tt = ft.RadioGroup(
                content=ft.Row([
                    ft.Text("💳 Thanh toán:", weight="bold", color="pink700", size=15),
                    ft.Radio(value="cod", label="Tiền mặt", fill_color="pink700"),
                    ft.Radio(value="qr", label="Chuyển khoản (QR)", fill_color="pink700")
                ], alignment="start"),
                value="cod"
            )
            lbl_hotline = ft.Text("📞 Hotline hỗ trợ: 0855550545", color="grey500", italic=True, size=13)

            lbl_thanh_tiens = {}
            txt_sl_edits = {}
            phuong_thuc_da_chon = "cod"

            def xu_ly_nhap_sl(e_ctrl, ma):
                if ma in gio_hang:
                    try:
                        val = e_ctrl.control.value or ""
                        sl_moi = int(val.strip()) if val.strip() else 0
                        kho_con = db.lay_danh_sach_hoa().get(ma).sl
                        if sl_moi > kho_con:
                            page.snack_bar = ft.SnackBar(ft.Text(f"⚠️ Kho chỉ còn {kho_con} bó!"), bgcolor="red")
                            page.snack_bar.open = True
                            sl_moi = kho_con
                            e_ctrl.control.value = str(sl_moi)
                        gio_hang[ma]["sl"] = sl_moi
                        tinh_tong(ma)
                    except:
                        pass

            def tinh_tong(ma=None):
                t = sum(i["hoa"].gia * i["sl"] for i in gio_hang.values())
                lbl_tong.value = f"TỔNG CỘNG: {t:,.0f} đ"
                if ma and ma in lbl_thanh_tiens:
                    thanh_tien_moi = gio_hang[ma]["hoa"].gia * gio_hang[ma]["sl"]
                    lbl_thanh_tiens[ma].value = f"{thanh_tien_moi:,.0f} đ"
                page.update()

            def ve_lai_hd():
                vung_ds_hd.controls.clear()
                lbl_thanh_tiens.clear()
                txt_sl_edits.clear()
                ds_kho = db.lay_danh_sach_hoa()

                for ma, item in list(gio_hang.items()):
                    h, sl = item["hoa"], item["sl"]
                    kho_con = ds_kho.get(ma).sl
                    thanh_tien = h.gia * sl

                    txt_sl_edits[ma] = ft.TextField(value=str(sl), width=45, height=35, text_align="center", border_color="pink400", bgcolor="white", on_change=lambda e, m=ma: xu_ly_nhap_sl(e, m), content_padding=0, text_style=ft.TextStyle(weight="bold", color="pink900"))
                    lbl_thanh_tiens[ma] = ft.Text(f"{thanh_tien:,.0f} đ", size=15, weight="bold", color="red700")

                    vung_ds_hd.controls.append(ft.Container(
                        content=ft.Row([
                            ft.Column([
                                ft.Text(f"🌸 {h.ten}", weight="bold", size=14, color="pink900", max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(f"Kho: {kho_con} bó", size=11, color="orange700", italic=True)
                            ], spacing=2, expand=True),

                            ft.Row([
                                ft.ElevatedButton("➖", color="white", bgcolor="pink400", on_click=lambda _, m=ma: tang_giam_hd(m, -1), style=ft.ButtonStyle(padding=0, shape=ft.CircleBorder()), width=32, height=32),
                                txt_sl_edits[ma],
                                ft.ElevatedButton("➕", color="white", bgcolor="green400", on_click=lambda _, m=ma: tang_giam_hd(m, 1), style=ft.ButtonStyle(padding=0, shape=ft.CircleBorder()), width=32, height=32)
                            ], spacing=2, alignment="center"),

                            ft.Column([
                                ft.Text(f"{h.gia:,.0f} đ/bó", size=12, color="grey600"),
                                lbl_thanh_tiens[ma]
                            ], spacing=2, horizontal_alignment="end", width=120)
                        ], alignment="spaceBetween"),
                        padding=ft.padding.symmetric(vertical=10, horizontal=10),
                        bgcolor="white", border_radius=10, margin=ft.margin.only(bottom=5),
                        shadow=ft.BoxShadow(blur_radius=3, color="pink50")
                    ))

            def tang_giam_hd(ma, d):
                if ma in gio_hang:
                    m = gio_hang[ma]["sl"] + d
                    kho = db.lay_danh_sach_hoa().get(ma).sl
                    if m > kho:
                        page.snack_bar = ft.SnackBar(ft.Text(f"Hết hàng! Kho còn {kho}"), bgcolor="orange")
                        page.snack_bar.open = True
                        page.update()
                    elif m <= 0:
                        del gio_hang[ma]
                        ve_lai_hd()
                        tinh_tong()
                    else:
                        gio_hang[ma]["sl"] = m
                        txt_sl_edits[ma].value = str(m)
                        tinh_tong(ma)
                    if not gio_hang:
                        d_hd.open = False
                        page.update()

            def chot_don(ev):
                nonlocal phuong_thuc_da_chon
                phuong_thuc_da_chon = phuong_thuc_tt.value
                val_ten = (txt_ten.value or "").strip()
                val_sdt = (txt_sdt.value or "").strip()
                val_email = (txt_email.value or "").strip()
                val_diachi = (txt_dia_chi.value or "").strip()

                if not val_ten or len(val_sdt) != 10:
                    page.snack_bar = ft.SnackBar(ft.Text("Bbi điền đủ Tên và ĐÚNG 10 số ĐT nhé! ✍️"), bgcolor="red")
                    page.snack_bar.open = True
                    page.update()
                    return
                if not val_email:
                    page.snack_bar = ft.SnackBar(ft.Text("Vui lòng nhập Email nhé! 📧"), bgcolor="red")
                    page.snack_bar.open = True
                    page.update()
                    return
                if not val_diachi:
                    page.snack_bar = ft.SnackBar(ft.Text("Chưa có địa chỉ shipper giao đi đâu được bbi ơi! 🏠"),bgcolor="red")
                    page.snack_bar.open = True
                    page.update()
                    return

                d_hd.open = False
                d_hoi.open = True
                t = sum(i["hoa"].gia * i["sl"] for i in gio_hang.values())
                lbl_nd_ck.value = f"Nội dung CK: {val_ten} - SĐT: {val_sdt}"
                lbl_so_tien_qr.value = f"Số tiền: {t:,.0f} đ"
                page.update()

            def thuc_hien_luu(ev):
                d_hoi.open = False
                don = {k: v for k, v in gio_hang.items() if v["sl"] > 0}
                if not don: return
                t = sum(i["hoa"].gia * i["sl"] for i in don.values())

                val_ten = (txt_ten.value or "").strip()
                val_sdt = (txt_sdt.value or "").strip()
                val_email = (txt_email.value or "").strip()
                val_diachi = (txt_dia_chi.value or "").strip()
                val_loi_nhan = (txt_loi_nhan.value or "").strip()

                pt_luu = "Chuyển khoản (QR)" if phuong_thuc_tt.value == "qr" else "Tiền mặt (COD)"
                if not val_email.endswith("@gmail.com"): val_email += "@gmail.com"

                if db.luu_hoa_don(don, t, val_ten, val_sdt, val_email, val_diachi, val_loi_nhan, pt_luu, tai_khoan):
                    gio_hang.clear()
                    cap_nhat_badge()
                    if phuong_thuc_da_chon == "qr":
                        d_qr.open = True
                    else:
                        d_tc.open = True
                else:
                    page.snack_bar = ft.SnackBar(ft.Text("Lỗi lưu đơn!"),bgcolor="red")
                    page.snack_bar.open = True
                page.update()

            def hoan_tat_qr(e):
                d_qr.open = False
                d_tc.open = True
                page.update()

            # lắp ráp bảng ui thiết kế xink iu - DÙNG 100% EMOJI ĐỂ CHỐNG LỖI MÀN HÌNH XÁM
            cot_trai = ft.Column([
                ft.Text("🚚 THÔNG TIN NGƯỜI NHẬN", color="pink700", weight="bold", size=16),
                ft.Divider(height=1, color="pink100"),
                txt_ten, txt_sdt, txt_email, txt_dia_chi, txt_loi_nhan
            ], width=320, spacing=10)

            cot_phai = ft.Column([
                ft.Text("🛒 GIỎ HÀNG CỦA BBI", color="pink700", weight="bold", size=16),
                ft.Divider(height=1, color="pink100"),
                ft.Container(content=vung_ds_hd, height=200, bgcolor="#FFF5F7", border=ft.border.all(1, "pink200"), border_radius=12, padding=8),
                ft.Divider(color="pink200", height=10),
                ft.Container(content=ft.Row([lbl_tong], alignment="end"), bgcolor="pink50", padding=15, border_radius=10, border=ft.border.all(1, "pink200")),
                ft.Container(height=2),
                phuong_thuc_tt,
                lbl_hotline
            ], width=420, spacing=8)

            d_hd = ft.AlertDialog(
                modal=True,
                title=ft.Text("🧾 XÁC NHẬN ĐƠN HÀNG", color="pink700", weight="bold", size=24, text_align="center"),
                content=ft.Container(
                    content=ft.Row([cot_trai, cot_phai], vertical_alignment="start", alignment="spaceBetween"),
                    width=780, padding=10
                ),
                actions=[
                    ft.OutlinedButton("Quay lại", on_click=lambda _: setattr(d_hd, "open", False) or page.update(), style=ft.ButtonStyle(color="grey700", padding=18)),
                    ft.ElevatedButton("Chốt đơn ngay 💖", bgcolor="pink700", color="white", on_click=chot_don, style=ft.ButtonStyle(padding=18))
                ],
                actions_alignment="end",
                shape=ft.RoundedRectangleBorder(radius=15)
            )

            d_hoi = ft.AlertDialog(modal=True, title=ft.Text("Xác nhận ✅", color="pink700", weight="bold"),
                                   content=ft.Text("Bbi chốt mua đơn hàng này chứ?", size=16),
                                   actions=[ft.OutlinedButton("Quay lại", on_click=lambda _: setattr(d_hoi, "open", False) or setattr(d_hd, "open", True) or page.update()),
                                            ft.ElevatedButton("Thanh toán", bgcolor="green", color="white", on_click=thuc_hien_luu)],
                                   shape=ft.RoundedRectangleBorder(radius=15))

            d_tc = ft.AlertDialog(title=ft.Text("Thành công! 🎉", color="pink700", weight="bold"),
                                  content=ft.Column([ft.Text("Cảm ơn bbi đã ủng hộ shop Ngọc Anh nhé! ✨", weight="bold"), ft.Text("📦 Đơn hàng đang được đóng gói gửi đi đây ạ!", italic=True)], tight=True, height=80),
                                  actions=[ft.ElevatedButton("Đóng 🎀", on_click=lambda _: setattr(d_tc, "open", False) or load_shop() or page.update(), bgcolor="pink700", color="white")],
                                  shape=ft.RoundedRectangleBorder(radius=15))

            lbl_nd_ck = ft.Text("", color="red", italic=True, size=15, weight="bold")
            lbl_so_tien_qr = ft.Text("", color="red", size=15, weight="bold")

            d_qr = ft.AlertDialog(
                modal=True,
                title=ft.Text("MÃ QR THANH TOÁN 💳", color="pink700", weight="bold", text_align="center"),
                content=ft.Column([
                    ft.Image(src=lay_anh_qr(), width=280, height=280, fit="contain", border_radius=10),
                    ft.Text("Bbi dùng App Ngân hàng quét mã QR trên nhé!", text_align="center", size=14, color="blue800"),
                    lbl_so_tien_qr, lbl_nd_ck
                ], tight=True, horizontal_alignment="center", spacing=5),
                actions=[ft.ElevatedButton("Hoàn tất chuyển khoản ✅", bgcolor="green", color="white", on_click=hoan_tat_qr)],
                actions_alignment="center", shape=ft.RoundedRectangleBorder(radius=15)
            )

            page.overlay.extend([d_hd, d_hoi, d_tc, d_qr])
            t = sum(i["hoa"].gia * i["sl"] for i in gio_hang.values())
            lbl_tong.value = f"TỔNG CỘNG: {t:,.0f} đ"
            ve_lai_hd()
            d_hd.open = True
            page.update()

        except Exception as ex:
            print(f"Lỗi: {ex}")

    def show_cart(e):
        vung_noi_dung.controls.clear()
        vung_noi_dung.horizontal_alignment = ft.CrossAxisAlignment.START
        if not gio_hang:
            vung_noi_dung.controls.append(ft.Container(ft.Text("Giỏ hàng trống trơn à bbi... 🌸", italic=True, size=16),
                                                       alignment=ft.Alignment(0, 0), padding=20))
        else:
            for ma, item in gio_hang.items():
                vung_noi_dung.controls.append(ft.Container(content=ft.Row(
                    [ft.Text(f"🌸 {item['hoa'].ten} (x{item['sl']})", expand=True, weight="bold"),
                     ft.Text(f"{item['hoa'].gia * item['sl']:,.0f} đ", color="red", weight="bold"),
                     ft.TextButton("Xóa 🗑️", on_click=lambda _, m=ma: xoa_sp(m), style=ft.ButtonStyle(color="red"))]),
                    bgcolor="white", padding=10, border_radius=10, shadow=ft.BoxShadow(blur_radius=5, color="pink50")))

            # tính toán và hiển thị trực tiếp tổng tiền trong giỏ hàng
            tong_tien_hien_tai = sum(i["hoa"].gia * i["sl"] for i in gio_hang.values())
            lbl_tong_gio = ft.Text(f"Tổng tiền cần thanh toán: {tong_tien_hien_tai:,.0f} đ", size=18, weight="bold",color="red700")
            vung_tong_tien = ft.Container(content=lbl_tong_gio, padding=15, bgcolor="pink50", border_radius=10,
                                          margin=ft.margin.only(top=10, bottom=10))

            vung_noi_dung.controls.extend([
                vung_tong_tien,
                ft.ElevatedButton("Tiến hành thanh toán 💳", bgcolor="green", color="white", on_click=xu_ly_thanh_toan)
            ])
        page.update()

    def show_history(e):
        vung_noi_dung.controls.clear()
        vung_noi_dung.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        ds = db.lay_danh_sach_hoa_don_khach(tai_khoan)
        if not ds:
            vung_noi_dung.controls.append(ft.Container(ft.Text("Bbi chưa mua đơn nào cả! 📜", italic=True, size=16), alignment=ft.Alignment(0, 0), padding=20))
        else:
            rows = []
            for hd in ds:
                id_hd, ten_kh, sdt, email, diachi, loi_nhan, phuong_thuc, ngay_ban, tong_tien, chi_tiet_str = hd
                chi_tiet_str = chi_tiet_str if chi_tiet_str else ""
                col_ten = ft.Column(spacing=5, alignment=ft.MainAxisAlignment.START)
                col_gia = ft.Column(spacing=5, alignment=ft.MainAxisAlignment.START)
                col_tt = ft.Column(spacing=5, alignment=ft.MainAxisAlignment.START)

                for line in chi_tiet_str.split('\n'):
                    if not line.strip(): continue
                    parts = line.split('|')
                    if len(parts) == 3:
                        ten, sl, gia = parts[0], int(parts[1]), float(parts[2])
                        col_ten.controls.append(ft.Text(f"🌸 {ten} (x{sl})", size=13, color="blue800", weight="bold"))
                        col_gia.controls.append(ft.Text(f"{gia:,.0f} đ", size=13, color="grey700"))
                        col_tt.controls.append(ft.Text(f"{sl * gia:,.0f} đ", size=13, color="red700", weight="bold"))
                    else:
                        col_ten.controls.append(ft.Text(line, size=13, color="blue800", weight="bold"))
                        col_gia.controls.append(ft.Text("-", size=13, color="grey700"))
                        col_tt.controls.append(ft.Text("-", size=13, color="red700"))

                chuoi_loi_nhan = str(loi_nhan).strip() if loi_nhan and str(loi_nhan).strip() != "None" and str(loi_nhan).strip() != "" else "Không có"
                chuoi_pttt = str(phuong_thuc).strip() if phuong_thuc and str(phuong_thuc).strip() != "None" else "Tiền mặt (Đơn cũ)"
                loi_nhan_ui = ft.Text(f"💌 Lời nhắn: {chuoi_loi_nhan}", size=12, italic=True, color="pink700" if chuoi_loi_nhan != "Không có" else "grey500")
                pttt_ui = ft.Text(f"💳 TT: {chuoi_pttt}", size=12, color="green700", weight="bold")

                col_khach = ft.Column([
                    ft.Text(f"👤 {ten_kh}", weight="bold", color="blue800"),
                    ft.Text(f"📞 {sdt}", size=12),
                    ft.Text(f"📧 {email}", size=12),
                    ft.Text(f"🏠 {diachi}", size=12, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                    loi_nhan_ui, pttt_ui
                ], spacing=2)

                rows.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Container(ft.Text(f"HD{id_hd:03d}", weight="bold"), alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(col_khach, width=250, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(col_ten, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(col_gia, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(col_tt, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(ft.Text(ngay_ban), alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(ft.Text(f"{tong_tien:,.0f} đ", color="red", weight="bold", size=15),alignment=ft.Alignment(-1.0, -1.0)))
                ]))

            bang = ft.DataTable(columns=[ft.DataColumn(ft.Text("Mã ĐH")), ft.DataColumn(ft.Text("Thông tin Giao hàng")),
                                         ft.DataColumn(ft.Text("Hoa (x Số lượng)")), ft.DataColumn(ft.Text("Đơn Giá")),
                                         ft.DataColumn(ft.Text("Thành Tiền")), ft.DataColumn(ft.Text("Ngày Mua")),
                                         ft.DataColumn(ft.Text("Tổng Đơn Hàng"))],
                                rows=rows, bgcolor="white", border_radius=10, data_row_min_height=70, data_row_max_height=float("inf"))
            vung_noi_dung.controls.extend([ft.Text("LỊCH SỬ MUA HÀNG 📜", size=24, weight="bold", color="pink700"), ft.Row([bang], alignment="center")])
        page.update()

    header = ft.Container(content=ft.Row(
        [ft.Text("SHOP HOA TƯƠI CỦA NGỌC ANH 🌸", color="white", weight="bold", size=22),
         ft.ElevatedButton("Đăng xuất 🚪", bgcolor="white", color="pink700", on_click=mo_dang_xuat)],
        alignment="spaceBetween"), bgcolor="pink700", padding=15)
    menu = ft.Row(
        [ft.ElevatedButton("Cửa hàng 🏪", on_click=load_shop),
         vung_gio_hang_badge,  # <- Dùng cái Stack vừa tạo ở trên
         ft.ElevatedButton("Lịch sử 📜", on_click=show_history)], alignment="center")
    page.add(header, ft.Divider(height=10, color="transparent"), menu, vung_noi_dung)
    load_shop()