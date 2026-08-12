import flet as ft
import os
import base64
import time
from datetime import datetime, timedelta
import database as db


def lay_anh_login():
    try:
        base_path = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_path, "ảnh", "cochunho.jpg")
        if os.path.exists(path):
            with open(path, "rb") as f:
                return f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode('utf-8')}"
    except:
        pass
    return "https://cdn-icons-png.flaticon.com/512/4140/4140808.png"


def hien_thi_dang_nhap(page: ft.Page, on_login_success):
    page.clean()

    # Ép toàn bộ page dãn tràn màn hình để chứa hình nền
    page.padding = 0
    page.spacing = 0

    # Đổi màu thông báo lỗi sang Đỏ để nổi bật trên nền kính sáng
    lbl_tb = ft.Text("", size=14, weight="bold", text_align=ft.TextAlign.CENTER)

    # Các ô nhập liệu giữ nền trắng mờ nhẹ
    txt_tk = ft.TextField(
        label="Tên đăng nhập (Chỉ Chữ)",
        width=320,
        bgcolor=ft.Colors.with_opacity(0.85, ft.Colors.WHITE),
        border_color=ft.Colors.PINK_400,
        border_radius=10,
        prefix_icon=ft.Icons.PERSON,
        color=ft.Colors.BLACK87,
        filled=True
    )

    def kiem_tra_nhap_tk(e):
        if not txt_tk.value.isalpha() and txt_tk.value != "":
            lbl_tb.value = "Tên đăng nhập chỉ được chứa chữ cái!"
            lbl_tb.color = ft.Colors.RED_600
            page.update()
        else:
            lbl_tb.value = ""
            page.update()

    txt_tk.on_change = kiem_tra_nhap_tk

    txt_mk = ft.TextField(
        label="Mật khẩu (Gồm chữ và số)",
        password=True,
        can_reveal_password=True,
        width=320,
        bgcolor=ft.Colors.with_opacity(0.85, ft.Colors.WHITE),
        border_color=ft.Colors.PINK_400,
        border_radius=10,
        prefix_icon=ft.Icons.LOCK,
        color=ft.Colors.BLACK87,
        filled=True
    )

    vai_tro = ft.Dropdown(
        label="Vai trò",
        width=320,
        options=[
            ft.dropdown.Option("admin", "Quản trị viên"),
            ft.dropdown.Option("khach", "Khách hàng")
        ],
        value="khach",
        bgcolor=ft.Colors.with_opacity(0.85, ft.Colors.WHITE),
        border_color=ft.Colors.PINK_400,
        border_radius=10,
        color=ft.Colors.BLACK87,
        filled=True
    )

    # Biến đếm số lần nhập sai
    so_lan_sai = 0
    thoi_gian_khoa = None

    def login_click(e):
        nonlocal so_lan_sai, thoi_gian_khoa

        if thoi_gian_khoa and datetime.now() < thoi_gian_khoa:
            thoi_gian_con_lai = int((thoi_gian_khoa - datetime.now()).total_seconds())
            lbl_tb.value = f"Tài khoản bị khóa tạm thời. Thử lại sau {thoi_gian_con_lai} giây."
            lbl_tb.color = ft.Colors.RED_600
            page.update()
            return

        if thoi_gian_khoa and datetime.now() >= thoi_gian_khoa:
            so_lan_sai = 0
            thoi_gian_khoa = None

        tk = txt_tk.value.strip()
        mk = txt_mk.value.strip()
        vt = vai_tro.value

        if not tk or not mk:
            lbl_tb.value = "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!"
            lbl_tb.color = ft.Colors.RED_600
            page.update()
            return

        if not tk.isalpha():
            lbl_tb.value = "Tên đăng nhập không hợp lệ!"
            lbl_tb.color = ft.Colors.RED_600
            page.update()
            return

        ket_qua = db.kiem_tra_dang_nhap(tk, mk, vt)

        if ket_qua:
            lbl_tb.value = "Đăng nhập thành công!"
            lbl_tb.color = ft.Colors.GREEN_700
            so_lan_sai = 0
            page.update()
            time.sleep(0.5)
            on_login_success(tk, vt)
        else:
            so_lan_sai += 1
            if so_lan_sai >= 3:
                thoi_gian_khoa = datetime.now() + timedelta(seconds=30)
                lbl_tb.value = "Bạn đã nhập sai 3 lần. Tài khoản bị khóa 30 giây."
                lbl_tb.color = ft.Colors.RED_600
            else:
                lbl_tb.value = f"Sai tên đăng nhập, mật khẩu hoặc vai trò! (Sai {so_lan_sai}/3 lần)"
                lbl_tb.color = ft.Colors.RED_600
            page.update()

    def chuyen_dang_ky(e):
        txt_tk_dk.value = ""
        txt_mk_dk.value = ""
        txt_xnmk_dk.value = ""
        lbl_tb_dk.value = ""
        vai_tro_dk.value = "khach"
        dlg_dang_ky.open = True
        page.update()

    # Bảng Đăng Ký (Dialog) - Giữ nguyên không đổi
    lbl_tb_dk = ft.Text("", size=14, color=ft.Colors.RED)
    txt_tk_dk = ft.TextField(label="Tên đăng nhập mới", width=300)
    txt_mk_dk = ft.TextField(label="Mật khẩu mới", password=True, can_reveal_password=True, width=300)
    txt_xnmk_dk = ft.TextField(label="Xác nhận mật khẩu", password=True, can_reveal_password=True, width=300)
    vai_tro_dk = ft.Dropdown(
        label="Vai trò", width=300,
        options=[ft.dropdown.Option("admin", "Quản trị viên"), ft.dropdown.Option("khach", "Khách hàng")],
        value="khach"
    )

    def tao_tai_khoan(e):
        tk = txt_tk_dk.value.strip()
        mk = txt_mk_dk.value.strip()
        xnmk = txt_xnmk_dk.value.strip()
        vt = vai_tro_dk.value

        if not tk or not mk or not xnmk:
            lbl_tb_dk.value = "Vui lòng nhập đủ thông tin!"
            page.update()
            return
        if not tk.isalpha():
            lbl_tb_dk.value = "Tên đăng nhập chỉ chứa chữ cái!"
            page.update()
            return
        if not any(c.isalpha() for c in mk) or not any(c.isdigit() for c in mk):
            lbl_tb_dk.value = "Mật khẩu phải gồm cả chữ và số!"
            page.update()
            return
        if mk != xnmk:
            lbl_tb_dk.value = "Mật khẩu xác nhận không khớp!"
            page.update()
            return
        if db.kiem_tra_tai_khoan_ton_tai(tk):
            lbl_tb_dk.value = "Tên đăng nhập đã tồn tại!"
            page.update()
            return

        if db.dang_ky_tai_khoan(tk, mk, vt):
            dlg_dang_ky.open = False
            lbl_tb.value = "Đăng ký thành công! Hãy đăng nhập."
            lbl_tb.color = ft.Colors.GREEN_700
            txt_tk.value = tk
            txt_mk.value = ""
        else:
            lbl_tb_dk.value = "Lỗi CSDL khi đăng ký!"
        page.update()

    dlg_dang_ky = ft.AlertDialog(
        title=ft.Text("Đăng ký tài khoản", weight="bold", color=ft.Colors.PINK_700),
        content=ft.Column([txt_tk_dk, txt_mk_dk, txt_xnmk_dk, vai_tro_dk, lbl_tb_dk], tight=True),
        actions=[
            ft.TextButton("Đăng ký", on_click=tao_tai_khoan),
            ft.TextButton("Hủy", on_click=lambda e: setattr(dlg_dang_ky, 'open', False) or page.update())
        ],
        actions_alignment=ft.MainAxisAlignment.END
    )

    # === LUỒNG QUÊN MẬT KHẨU (3 BƯỚC) - GIỮ NGUYÊN 100% ===
    step_quen_mk = 1
    taikhoan_dang_khoiphuc = ""

    txt_tk_quen = ft.TextField(label="Nhập Tên đăng nhập", width=300)
    txt_otp = ft.TextField(label="Mã OTP 4 số (Mặc định: 1234)", width=300)
    txt_mk_moi = ft.TextField(label="Mật khẩu mới", password=True, can_reveal_password=True, width=300)
    txt_xnmk_moi = ft.TextField(label="Xác nhận Mật khẩu mới", password=True, can_reveal_password=True, width=300)
    lbl_tb_quen = ft.Text("", size=14, color=ft.Colors.RED, text_align=ft.TextAlign.CENTER)

    content_quen_mk = ft.Column(tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    def update_dialog_content():
        content_quen_mk.controls.clear()
        if step_quen_mk == 1:
            content_quen_mk.controls.extend([
                ft.Text("Bước 1: Xác nhận tài khoản", weight="bold"),
                txt_tk_quen,
                lbl_tb_quen
            ])
            btn_action_quen.text = "Gửi mã OTP"
        elif step_quen_mk == 2:
            content_quen_mk.controls.extend([
                ft.Text(f"Bước 2: Mã OTP đã được gửi cho tài khoản '{taikhoan_dang_khoiphuc}'", weight="bold"),
                txt_otp,
                lbl_tb_quen
            ])
            btn_action_quen.text = "Xác nhận OTP"
        elif step_quen_mk == 3:
            content_quen_mk.controls.extend([
                ft.Text("Bước 3: Đặt lại mật khẩu", weight="bold"),
                txt_mk_moi,
                txt_xnmk_moi,
                lbl_tb_quen
            ])
            btn_action_quen.text = "Lưu Mật Khẩu"
        page.update()

    def xu_ly_cac_buoc_quen_mk(e):
        nonlocal step_quen_mk, taikhoan_dang_khoiphuc
        lbl_tb_quen.value = ""
        lbl_tb_quen.color = ft.Colors.RED

        if step_quen_mk == 1:
            tk = txt_tk_quen.value.strip()
            if not tk:
                lbl_tb_quen.value = "Vui lòng nhập tài khoản!"
            elif db.kiem_tra_tai_khoan_ton_tai(tk):
                taikhoan_dang_khoiphuc = tk
                step_quen_mk = 2
            else:
                lbl_tb_quen.value = "Tài khoản không tồn tại trong hệ thống!"

        elif step_quen_mk == 2:
            otp = txt_otp.value.strip()
            if otp == "1234":
                step_quen_mk = 3
            else:
                lbl_tb_quen.value = "Mã OTP không chính xác!"

        elif step_quen_mk == 3:
            mk = txt_mk_moi.value.strip()
            xnmk = txt_xnmk_moi.value.strip()

            if not mk or not xnmk:
                lbl_tb_quen.value = "Vui lòng nhập đầy đủ 2 ô mật khẩu!"
            elif not any(c.isalpha() for c in mk) or not any(c.isdigit() for c in mk):
                lbl_tb_quen.value = "Mật khẩu phải gồm cả chữ và số!"
            elif mk != xnmk:
                lbl_tb_quen.value = "Mật khẩu xác nhận không khớp!"
            else:
                try:
                    db.cap_nhat_mat_khau(taikhoan_dang_khoiphuc, mk)
                    dlg_quen_mk.open = False
                    lbl_tb.value = "Cập nhật mật khẩu thành công! Vui lòng đăng nhập lại."
                    lbl_tb.color = ft.Colors.GREEN_700
                    txt_tk.value = taikhoan_dang_khoiphuc
                    txt_mk.value = ""
                except AttributeError:
                    lbl_tb_quen.value = "Lỗi: Trong file database.py chưa có hàm cap_nhat_mat_khau(taikhoan, matkhau)!"

        update_dialog_content()

    def dong_dialog_quen_mk(e):
        dlg_quen_mk.open = False
        page.update()

    btn_action_quen = ft.TextButton("Tiếp tục", on_click=xu_ly_cac_buoc_quen_mk)

    dlg_quen_mk = ft.AlertDialog(
        title=ft.Text("Quên Mật Khẩu", weight="bold", color=ft.Colors.PINK_700),
        content=content_quen_mk,
        actions=[
            btn_action_quen,
            ft.TextButton("Hủy", on_click=dong_dialog_quen_mk)
        ],
        actions_alignment=ft.MainAxisAlignment.END
    )

    def mo_bang_quen_mk(e):
        nonlocal step_quen_mk, taikhoan_dang_khoiphuc
        step_quen_mk = 1
        taikhoan_dang_khoiphuc = ""
        txt_tk_quen.value = ""
        txt_otp.value = ""
        txt_mk_moi.value = ""
        txt_xnmk_moi.value = ""
        lbl_tb_quen.value = ""

        update_dialog_content()
        if dlg_quen_mk not in page.overlay:
            page.overlay.append(dlg_quen_mk)
        dlg_quen_mk.open = True
        page.update()

    btn_quen_mk = ft.Container(
        content=ft.Text("Quên mật khẩu?", color=ft.Colors.PINK_700,
                        style=ft.TextStyle(decoration=ft.TextDecoration.UNDERLINE), size=13, weight="bold"),
        on_click=mo_bang_quen_mk,
        alignment=ft.Alignment(1.0, 0.0),
        width=320
    )

    # ĐÃ SỬA: Hiệu ứng Form Kính mờ siêu nhẹ loang vào nền (Seamless Glassmorphism)
    content_dang_nhap = ft.Container(
        content=ft.Column([
            ft.Text("SHOP HOA NGỌC ANH", size=36, weight="bold", color=ft.Colors.PINK_700,
                    style=ft.TextStyle(shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.WHITE))),
            ft.Text("Hệ thống quản lý bán hàng chuyên nghiệp", size=15, color=ft.Colors.BLACK87, italic=True),

            ft.Divider(height=25, color="transparent"),
            txt_tk,
            ft.Column([txt_mk, btn_quen_mk], spacing=5),
            vai_tro,
            lbl_tb,
            ft.Divider(height=15, color="transparent"),
            ft.Row([
                ft.ElevatedButton("Đăng nhập", on_click=login_click, bgcolor=ft.Colors.PINK_600, color=ft.Colors.WHITE,
                                  icon=ft.Icons.LOGIN_ROUNDED, height=50, expand=True),
                ft.ElevatedButton("Đăng ký", on_click=chuyen_dang_ky, bgcolor=ft.Colors.WHITE,
                                  color=ft.Colors.PINK_600, icon=ft.Icons.PERSON_ADD_ALT_1_ROUNDED, height=50,
                                  expand=True),
            ], spacing=20, width=320)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),

        padding=40,
        alignment=ft.Alignment(0, 0),
        width=500,

        # ĐÂY LÀ PHÉP MÀU KẾT NỐI FORM VÀ BACKGROUND:
        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),  # Giảm nền xuống trong suốt 90%
        blur=8,  # Giảm blur để thấy nền rõ hơn một chút
        border_radius=25,
        border=ft.border.all(0.5, ft.Colors.with_opacity(0.1, ft.Colors.WHITE)),
        # Viền cực mỏng và nhạt để làm mất ranh giới
        shadow=ft.BoxShadow(
            blur_radius=50,  # Độ nhòe bóng lan rộng mềm mại
            spread_radius=5,  # Loang đều ra xung quanh để hòa vào nền
            color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK)  # Bóng đổ nhạt tinh tế
        )
    )

    page.overlay.append(dlg_dang_ky)

    background_container = ft.Container(
        content=content_dang_nhap,
        alignment=ft.Alignment(0, 0),
        expand=True,
        image=ft.DecorationImage(
            src=lay_anh_login(),
            fit="cover",
            opacity=1.0
        )
    )

    page.add(background_container)
    page.update()