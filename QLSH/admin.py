import flet as ft
import os, base64
import shutil
import database as db
from Hoa_SanPham import Hoa

#Gọi hộp thoại chuẩn của Hệ điều hành Windows để chống lỗi cho thư viện flet
import tkinter
from tkinter import filedialog

CACHE_ANH_ADMIN = {}


def lay_anh_admin(ma):
    if ma in CACHE_ANH_ADMIN:
        return CACHE_ANH_ADMIN[ma]

    m = {"H01": "bo-hoa-huong-duong", "H02": "bo-hoa-mau-don",
         "H03": "bo-hoa-lan-ho-diep", "H04": "bo-hoa-hong-do",
         "H05": "bo-hoa-hong-hong", "H06": "bo-hoa-hong-trang"}
    try:
        base_path = os.path.dirname(os.path.abspath(__file__))
        ten = m.get(ma)
        path = os.path.join(base_path, "ảnh", f"{ten}.jpg") if ten else ""
        if not path or not os.path.exists(path): path = os.path.join(base_path, "ảnh", f"{ma}.jpg")
        if os.path.exists(path):
            with open(path, "rb") as f:
                chuoi_base64 = f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode('utf-8')}"
                CACHE_ANH_ADMIN[ma] = chuoi_base64
                return chuoi_base64
    except:
        pass

    link_tam = f"https://picsum.photos/seed/{ma}/300/300"
    CACHE_ANH_ADMIN[ma] = link_tam
    return link_tam


def hien_thi_quan_ly_admin(page: ft.Page, tk: str, on_logout):
    page.clean()
    page.overlay.clear()
    page.bgcolor = "#FFF5F7"

    vung_noi_dung = ft.Column(expand=True, scroll="auto")
    vung_grid_hoa = ft.Column(expand=True)
    tu_khoa = ""
    vung_noi_dung = ft.Column(expand=True, scroll="auto")
    vung_grid_hoa = ft.Column(expand=True)
    tu_khoa = ""
    ds_hoa_cache = {}  # THÊM BIẾN CACHE

    #XỬ LÝ UPLOAD ẢNH (FILE PICKER BẰNG TKINTER)
    txt_duong_dan_anh = ft.TextField(label="Đường dẫn ảnh (Tùy chọn)", read_only=True, expand=True, border_color="pink")
    def thuc_hien_chon_anh(e):
        #Khởi chạy tkinter ẩn (root.withdraw), ép cửa sổ chọn file nổi lên trên cùng
        root = tkinter.Tk()
        root.withdraw()
        root.attributes('-topmost', True)

        # Chỉ cho phép chọn file định dạng ảnh
        file_path = filedialog.askopenfilename(
            title="Chọn ảnh hoa sếp ơi 🌸",
            filetypes=[("Hình ảnh", "*.png *.jpg *.jpeg *.webp")]
        )

        root.destroy()# Đóng tiến trình tkinter để trả tài nguyên lại cho flet

        if file_path:
            txt_duong_dan_anh.value = file_path
            txt_duong_dan_anh.update()

    btn_chon_anh = ft.ElevatedButton(
        "Chọn ảnh", icon="upload_file", bgcolor="pink100", color="pink700", on_click=thuc_hien_chon_anh
    )
    row_anh = ft.Row([txt_duong_dan_anh, btn_chon_anh])


    def xac_nhan_thoat(e):
        d_dx.open = False
        page.update()
        on_logout()

    d_dx = ft.AlertDialog(title=ft.Text("Đăng xuất? 🚪"), content=ft.Text("Sếp muốn rời đi thiệt hả?"), actions=[
        ft.TextButton("Hủy ❌", on_click=lambda _: setattr(d_dx, "open", False) or page.update()),
        ft.ElevatedButton("Thoát", bgcolor="pink700", color="white", on_click=xac_nhan_thoat)])
    page.overlay.append(d_dx)

    def mo_dang_xuat(e):
        d_dx.open = True
        page.update()

    # KHỐI XỬ LÝ THÊM/SỬA SẢN PHẨM
    def kiem_tra_ma_trung(e):
        if txt_ma.disabled: return
        ma_nhap = txt_ma.value.strip().upper()
        ds_hien_tai = db.lay_danh_sach_hoa()
        if ma_nhap and ma_nhap in ds_hien_tai:
            txt_ma.error_text = "❌ Mã này đã tồn tại! Vui lòng nhập mã khác."
        else:
            txt_ma.error_text = None
        txt_ma.update()

    txt_ma = ft.TextField(label="Mã hoa", border_color="pink", on_change=kiem_tra_ma_trung)
    txt_ten = ft.TextField(label="Tên hoa", border_color="pink")
    txt_yn = ft.TextField(label="Ý nghĩa", border_color="pink")
    # Các ô nhập liệu bị ép chỉ nhận số bằng regex `^[0-9]*$`
    txt_gia = ft.TextField(label="Giá bán", border_color="pink",input_filter=ft.InputFilter(allow=True, regex_string=r"^[0-9]*$"),keyboard_type=ft.KeyboardType.NUMBER)
    txt_sl = ft.TextField(label="Số lượng", border_color="pink", input_filter=ft.InputFilter(allow=True, regex_string=r"^[0-9]*$"),keyboard_type=ft.KeyboardType.NUMBER)

    #HÀM CHÍNH: Xử lý Lưu sản phẩm
    def luu_click(e):
        #Gồm 3 bước: Kiểm tra an toàn dữ liệu -> Lưu text vào SQLite -> Lưu file ảnh vào thư mục
        try:
            #tiền xử lý
            ma = (txt_ma.value or "").strip().upper()
            sl_str = (txt_sl.value or "").strip()
            gia_str = (txt_gia.value or "").strip()
            sl = int(sl_str) if sl_str else 0
            gia = float(gia_str) if gia_str else 0.0

            # Bẫy lỗi: thiếu thông tin bắt buộc
            if not ma or not (txt_ten.value or "").strip():
                page.snack_bar = ft.SnackBar(ft.Text("Thiếu mã hoặc tên sếp ơi!"), bgcolor="red")
                page.snack_bar.open = True;
                page.update();
                return

            if txt_ma.error_text:
                page.snack_bar = ft.SnackBar(ft.Text("❌ Vui lòng sửa mã hoa bị trùng trước khi lưu!"), bgcolor="red")
                page.snack_bar.open = True;
                page.update();
                return

            if sl <= 0:
                page.snack_bar = ft.SnackBar(ft.Text("❌ Số lượng nhập vào ít nhất phải là 1 bó!"), bgcolor="orange")
                page.snack_bar.open = True;
                page.update();
                return

            # Tạo Object Hoa chuẩn
            h = Hoa(ma, txt_ten.value, "Bó", "01/04/2026", gia, sl, "Đa dạng", txt_yn.value)

            # Lưu vào Database
            try:
                db.luu_hoa(h, is_update=txt_ma.disabled)
            except Exception as db_err:
                page.snack_bar = ft.SnackBar(ft.Text(f"❌ Lỗi CSDL: Mã hoa có thể đã bị trùng!"), bgcolor="red")
                page.snack_bar.open = True;
                page.update();
                return

            #Sao chép file ảnh từ máy vào thư mục /ảnh của phần mềm
            duong_dan = txt_duong_dan_anh.value
            if duong_dan and os.path.exists(duong_dan):
                thu_muc_anh = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ảnh")
                if not os.path.exists(thu_muc_anh):
                    os.makedirs(thu_muc_anh)
                duong_dan_moi = os.path.join(thu_muc_anh, f"{ma}.jpg") #Tự động đổi tên ảnh theo mã hoa
                try:
                    shutil.copy(duong_dan, duong_dan_moi)
                    CACHE_ANH_ADMIN.pop(ma, None)
                except Exception as ex:
                    print(f"Lỗi sao chép ảnh: {ex}")

            dlg_f.open = False
            dlg_f.update()

            page.snack_bar = ft.SnackBar(ft.Text("✅ Đã lưu hoa thành công!"), bgcolor="green")
            page.snack_bar.open = True

            # Reset trắng dữ liệu để sẵn sàng cho lần thêm tiếp theo
            txt_ma.disabled = False
            txt_ma.value = ""
            txt_ten.value = ""
            txt_yn.value = ""
            txt_sl.value = ""
            txt_gia.value = ""
            txt_duong_dan_anh.value = ""

            load_admin()
            page.update()

        except Exception as e_main:
            print(f"Lỗi hệ thống: {e_main}")
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Có lỗi xảy ra trong quá trình lưu!"), bgcolor="red")
            page.snack_bar.open = True
            page.update()

    dlg_f = ft.AlertDialog(title=ft.Text("THÔNG TIN HOA 💐", color="pink700", weight="bold"),
                           content=ft.Column([txt_ma, txt_ten, txt_yn, txt_gia, txt_sl, row_anh], tight=True),
                           actions=[
                               # Nút Hủy và Lưu được đặt cố định ở đây 1 lần duy nhất
                               ft.TextButton("Hủy ❌",
                                             on_click=lambda _: setattr(dlg_f, "open", False) or page.update()),
                               ft.ElevatedButton("Lưu kho ✅", bgcolor="pink700", color="white", on_click=luu_click)
                           ])
    page.overlay.append(dlg_f)

    # Xóa mềm
    def mo_xoa(ma):
        def thuc_hien_xoa(e):
            db.xoa_hoa(ma)  # Gọi hàm từ DB, bản chất là dời dữ liệu sang thùng rác
            d_xoa.open = False
            page.snack_bar = ft.SnackBar(ft.Text(f"✅ Đã chuyển hoa {ma} vào Lịch sử xóa!"), bgcolor="green")
            page.snack_bar.open = True
            load_admin()

        d_xoa = ft.AlertDialog(title=ft.Text("Xác nhận xóa? 🗑️"), content=ft.Text(
            f"Sếp có chắc chắn muốn xóa hoa {ma} không?\n(Sản phẩm sẽ được chuyển vào Lịch sử xóa để có thể khôi phục lại)"),
                               actions=[
                                   ft.TextButton("Hủy ❌",
                                                 on_click=lambda _: setattr(d_xoa, "open", False) or page.update()),
                                   ft.ElevatedButton("Xóa", bgcolor="red", color="white", on_click=thuc_hien_xoa)])
        page.overlay.append(d_xoa)
        d_xoa.open = True
        page.update()


    def mo_sua(h):
        txt_ma.value = h.ma
        txt_ma.disabled = True
        txt_ma.error_text = None
        txt_ten.value = h.ten
        txt_yn.value = getattr(h, 'yn', '')
        txt_gia.value = str(int(h.gia))
        txt_sl.value = str(h.sl)
        txt_duong_dan_anh.value = ""

        # Chỉ cần gọi hộp thoại đã tạo sẵn hiện lên, không tạo mới nữa để chống lỗi
        dlg_f.open = True
        page.update()

    def reset_va_mo_them_hoa(e=None):
        txt_ma.disabled = False
        txt_ma.value = ""
        txt_ma.error_text = None
        txt_ten.value = ""
        txt_yn.value = ""
        txt_sl.value = ""
        txt_gia.value = ""
        txt_duong_dan_anh.value = ""
        dlg_f.open = True
        page.update()

    # Tìm kiếm thời gian thực cửa hàng
    def thuc_hien_tim(val):
        nonlocal tu_khoa
        tu_khoa = val.strip().lower()
        render_grid_hoa() # vẽ lại danh sách khi có sự thay đổi phím

    txt_tim = ft.TextField(label="Tìm nhanh mã hoặc tên hoa...",prefix_icon="search",expand=True,border_color="pink",border_radius=10,on_change=lambda e: thuc_hien_tim(e.control.value))

    def render_grid_hoa():
        vung_grid_hoa.controls.clear()
        ds = ds_hoa_cache # Đọc từ Cache

        grid = ft.GridView(expand=True, runs_count=4, max_extent=270, spacing=20, run_spacing=20,child_aspect_ratio=0.62)
        co_hoa_khong = False

        for h in ds.values():
            if tu_khoa and (tu_khoa not in h.ten.lower() and tu_khoa not in h.ma.lower()): continue
            co_hoa_khong = True
            het_hang = h.sl <= 0

            grid.controls.append(ft.Container(
                content=ft.Column([
                    ft.Stack([
                        ft.Image(src=lay_anh_admin(h.ma), height=180, width=float("inf"), fit="cover",border_radius=12),
                        ft.Container(ft.Text(f" {h.ma} ", color="white", size=11, weight="bold"), bgcolor="pink700",border_radius=8, top=10, left=10)
                    ]),

                    ft.Column([
                        ft.Text(h.ten, weight="bold", size=16, color="pink900", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"💰 {h.gia:,.0f} đ", color="red700", weight="bold", size=15),
                        ft.Text(f"📦 Kho còn: {h.sl} bó", size=13, color="orange700" if not het_hang else "red", weight="bold"),
                        ft.Text(f"✨ {getattr(h, 'yn', 'Ý nghĩa may mắn')}", size=12, italic=True, text_align="center", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                    ], horizontal_alignment="center", spacing=3),

                    ft.Row([
                        ft.ElevatedButton("Sửa ✏️", bgcolor="blue700", color="white", on_click=lambda _, x=h: mo_sua(x),expand=True,style=ft.ButtonStyle(padding=10, shape=ft.RoundedRectangleBorder(radius=8))),
                        ft.ElevatedButton("Xóa 🗑️", bgcolor="red700", color="white",on_click=lambda _, m=h.ma: mo_xoa(m), expand=True,style=ft.ButtonStyle(padding=10, shape=ft.RoundedRectangleBorder(radius=8)))
                    ], alignment="center", spacing=10)
                ], horizontal_alignment="center", alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                bgcolor="white", padding=15, border_radius=15, shadow=ft.BoxShadow(blur_radius=10, color="pink100")
            ))

        if not co_hoa_khong:
            vung_grid_hoa.controls.append(
                ft.Container(ft.Text("Mã hoặc tên hoa không tồn tại trong kho! 🥲", size=18, color="red", weight="bold"),
                             alignment=ft.Alignment(0, 0), padding=40))
        else:
            vung_grid_hoa.controls.append(grid)

        try:
            vung_grid_hoa.update()
        except Exception:
            pass


    # Lấy dữ liệu từ bảng thung_rac, cung cấp khả năng Sửa thông tin và Khôi phục
    txt_ma_rac = ft.TextField(label="Mã hoa", border_color="pink", disabled=True)
    txt_ten_rac = ft.TextField(label="Tên hoa", border_color="pink")
    txt_yn_rac = ft.TextField(label="Ý nghĩa", border_color="pink")
    txt_gia_rac = ft.TextField(label="Giá bán", border_color="pink", input_filter=ft.InputFilter(allow=True, regex_string=r"^[0-9]*$"),keyboard_type=ft.KeyboardType.NUMBER)
    txt_sl_rac = ft.TextField(label="Số lượng", border_color="pink", input_filter=ft.InputFilter(allow=True, regex_string=r"^[0-9]*$"),keyboard_type=ft.KeyboardType.NUMBER)

    def luu_click_rac(e):
        try:
            ma = (txt_ma_rac.value or "").strip().upper()
            sl_str = (txt_sl_rac.value or "").strip()
            gia_str = (txt_gia_rac.value or "").strip()
            sl = int(sl_str) if sl_str else 0
            gia = float(gia_str) if gia_str else 0.0

            if not ma or not (txt_ten_rac.value or "").strip():
                page.snack_bar = ft.SnackBar(ft.Text("Thiếu tên sếp ơi!"), bgcolor="red");
                page.snack_bar.open = True;
                page.update();
                return
            if sl <= 0:
                page.snack_bar = ft.SnackBar(ft.Text("❌ Số lượng nhập vào ít nhất phải là 1 bó!"), bgcolor="orange");
                page.snack_bar.open = True;
                page.update();
                return

            h = Hoa(ma, txt_ten_rac.value, "Bó", "01/04/2026", gia, sl, "Đa dạng", txt_yn_rac.value)
            db.cap_nhat_thung_rac(h)# Update dữ liệu trực tiếp trong thùng rác
            dlg_sua_rac.open = False
            dlg_sua_rac.update()

            page.snack_bar = ft.SnackBar(ft.Text(f"✅ Đã cập nhật thông tin hoa {ma} trong Lịch sử xóa!"),bgcolor="green")
            page.snack_bar.open = True
            load_thung_rac()
            page.update()

        except Exception as e_rac:
            print(f"Lỗi hệ thống: {e_rac}")

    dlg_sua_rac = ft.AlertDialog(title=ft.Text("SỬA HOA TRONG THÙNG RÁC 🗑️", color="red700", weight="bold"),
                                 content=ft.Column([txt_ma_rac, txt_ten_rac, txt_yn_rac, txt_gia_rac, txt_sl_rac], tight=True),
                                 actions=[ ft.ElevatedButton("Lưu cập nhật ✅", bgcolor="red700", color="white", on_click=luu_click_rac)])
    page.overlay.append(dlg_sua_rac)

    def mo_sua_thung_rac(h):
        txt_ma_rac.value = h.ma
        txt_ten_rac.value = h.ten
        txt_yn_rac.value = getattr(h, 'yn', '')
        txt_gia_rac.value = str(int(h.gia))
        txt_sl_rac.value = str(h.sl)
        dlg_sua_rac.open = True
        page.update()

    def thuc_hien_khoi_phuc(ma):# Di dời từ bảng thung_rac về bảng gốc (hoa)
        if db.khoi_phuc_hoa(ma):
            page.snack_bar = ft.SnackBar(ft.Text(f"✅ Đã khôi phục hoa {ma} về kho Cửa hàng!"), bgcolor="green")
            page.snack_bar.open = True
            load_thung_rac()

    def mo_xoa_vinh_vien(ma):
        #Hủy vĩnh viễn dữ liệu rác bằng thao tác DELETE SQL chuẩn
        def xac_nhan_xoa(e):
            db.xoa_vinh_vien_hoa(ma)
            dlg_xoa_vv.open = False
            page.snack_bar = ft.SnackBar(ft.Text(f"Đã dọn dẹp vĩnh viễn {ma} khỏi hệ thống!"), bgcolor="grey")
            page.snack_bar.open = True
            load_thung_rac()
            page.update()

        dlg_xoa_vv = ft.AlertDialog(
            title=ft.Text("CẢNH BÁO! ⚠️", color="red700", weight="bold"),
            content=ft.Text(f"Sếp có chắc chắn muốn XÓA VĨNH VIỄN hoa {ma} không?\nHành động này không thể hoàn tác đâu nhé!"),
            actions=[
                ft.TextButton("Hủy ❌", on_click=lambda _: setattr(dlg_xoa_vv, "open", False) or page.update()),
                ft.ElevatedButton("Xóa vĩnh viễn", bgcolor="black", color="red200", on_click=xac_nhan_xoa)
            ]
        )
        page.overlay.append(dlg_xoa_vv)
        dlg_xoa_vv.open = True
        page.update()

    def load_thung_rac(e=None):
        vung_noi_dung.controls.clear()
        vung_noi_dung.horizontal_alignment = ft.CrossAxisAlignment.START

        ds_rac = db.lay_danh_sach_thung_rac()
        if not ds_rac:
            vung_noi_dung.controls.append(
                ft.Container(ft.Text("Lịch sử xóa đang trống! ✨", italic=True, size=18, color="green"),alignment=ft.Alignment(0, 0), padding=40))
            page.update()
            return

        grid = ft.GridView(expand=True, runs_count=4, max_extent=270, spacing=20, run_spacing=20, child_aspect_ratio=0.55)

        for h in ds_rac.values():
            grid.controls.append(ft.Container(
                content=ft.Column([
                    ft.Stack([
                        ft.Image(src=lay_anh_admin(h.ma), height=160, width=float("inf"), fit="cover", border_radius=12),
                        ft.Container(ft.Text(f" {h.ma} (ĐÃ XÓA) ", color="white", size=11, weight="bold"),bgcolor="red900", border_radius=8, top=10, left=10)
                    ]),
                    ft.Column([
                        ft.Text(h.ten, weight="bold", size=16, color="grey600", max_lines=1,overflow=ft.TextOverflow.ELLIPSIS,style=ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH)),
                        ft.Text(f"💰 {h.gia:,.0f} đ", color="grey400", weight="bold", size=15),
                    ], horizontal_alignment="center", spacing=3),

                    ft.Column([
                        ft.Row([
                            ft.ElevatedButton("Sửa ✏️", bgcolor="blue700", color="white",on_click=lambda _, x=h: mo_sua_thung_rac(x), expand=True, style=ft.ButtonStyle(padding=8,shape=ft.RoundedRectangleBorder(radius=8))),
                            ft.ElevatedButton("Khôi phục ♻️", bgcolor="green700", color="white",on_click=lambda _, m=h.ma: thuc_hien_khoi_phuc(m), expand=True,style=ft.ButtonStyle(padding=8, shape=ft.RoundedRectangleBorder(radius=8)))
                        ], alignment="center", spacing=10),
                        ft.ElevatedButton("Xóa vĩnh viễn ❌", bgcolor="black", color="red200",on_click=lambda _, m=h.ma: mo_xoa_vinh_vien(m), width=float("inf"), style=ft.ButtonStyle(padding=8, shape=ft.RoundedRectangleBorder(radius=8)))
                    ], spacing=5)

                ], horizontal_alignment="center", alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                bgcolor="white", padding=15, border_radius=15, border=ft.border.all(1.5, "red200"),
                shadow=ft.BoxShadow(blur_radius=8, color="red50")
            ))

        vung_noi_dung.controls.extend([
            ft.Text("🗑️ LỊCH SỬ XÓA", size=24, weight="bold", color="red700"),
            ft.Divider(height=10, color="transparent"), grid
        ])
        page.update()

    def load_admin(e=None):
        nonlocal ds_hoa_cache
        ds_hoa_cache = db.lay_danh_sach_hoa() # Gọi DB 1 lần
        vung_noi_dung.controls.clear()
        vung_noi_dung.horizontal_alignment = ft.CrossAxisAlignment.START
        vung_noi_dung.controls.append(ft.Container(content=ft.Row([txt_tim]), padding=ft.padding.only(bottom=10)))
        vung_noi_dung.controls.append(vung_grid_hoa)
        txt_tim.value = ""
        thuc_hien_tim("")
        page.update()

    # tab thống kê & lịch sử hóa đơn
    def load_tk(e=None):
        vung_noi_dung.controls.clear()
        vung_noi_dung.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        ds_hoa = db.lay_danh_sach_hoa()
        # Tính toán mảng thông qua vòng lặp cộng dồn từ tất cả Object Hoa
        tong_doanh_thu = sum((getattr(h, 'sl_da_ban', 0) or 0) * h.gia for h in ds_hoa.values())
        hang_ban_ra = sum((getattr(h, 'sl_da_ban', 0) or 0) for h in ds_hoa.values())
        hang_ton_kho = sum(h.sl for h in ds_hoa.values())
        von_ton_kho = sum(h.sl * h.gia for h in ds_hoa.values())

        thong_ke_row = ft.Row([
            ft.Container(ft.Column([ft.Text("DOANH THU 💰", color="white", weight="bold"),ft.Text(f"{tong_doanh_thu:,.0f} đ", size=20, color="white", weight="bold")], alignment="center", horizontal_alignment="center"), bgcolor="green600", padding=20,border_radius=15, width=200),
            ft.Container(ft.Column([ft.Text("ĐÃ BÁN 📦", color="white", weight="bold"),ft.Text(f"{hang_ban_ra} bó", size=20, color="white", weight="bold")], alignment="center", horizontal_alignment="center"), bgcolor="blue600", padding=20,border_radius=15, width=200),
            ft.Container(ft.Column([ft.Text("TỒN KHO 🛒", color="white", weight="bold"),ft.Text(f"{hang_ton_kho} bó", size=20, color="white", weight="bold")],alignment="center", horizontal_alignment="center"), bgcolor="orange600", padding=20,border_radius=15, width=200),
            ft.Container(ft.Column([ft.Text("VỐN TỒN KHO 🏦", color="white", weight="bold"),ft.Text(f"{von_ton_kho:,.0f} đ", size=20, color="white", weight="bold")],alignment="center", horizontal_alignment="center"), bgcolor="red600", padding=20,border_radius=15, width=200),
        ], alignment="center", spacing=20)

        tu_khoa_hd = ""

        def thuc_hien_tim_hd(e):
            #Lọc hóa đơn ngày,tháng hoặc tên người nhận
            nonlocal tu_khoa_hd
            tu_khoa_hd = e.control.value.strip().lower()
            render_bang_hd()

        txt_tim_hd = ft.TextField(label="🔍 Tìm kiếm hóa đơn theo Tên khách hàng hoặc Ngày (VD: 01/04/2026)...",border_color="pink", border_radius=10,on_change=thuc_hien_tim_hd,expand=True)

        vung_bang_hd = ft.Column(expand=True)

        def render_bang_hd():
            vung_bang_hd.controls.clear()
            ds_hd = db.lay_danh_sach_hoa_don()
            rows = []

            for hd in ds_hd:
                id_hd, ten_kh, sdt, email, diachi, loi_nhan, phuong_thuc, ngay_ban, tong_tien, chi_tiet_str = hd

                if tu_khoa_hd and (tu_khoa_hd not in str(ten_kh).lower() and tu_khoa_hd not in str(ngay_ban)):
                    continue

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

                loi_nhan_ui = ft.Text(f"💌 Lời nhắn: {chuoi_loi_nhan}", size=12, italic=True,color="pink700" if chuoi_loi_nhan != "Không có" else "grey500")
                pttt_ui = ft.Text(f"💳 TT: {chuoi_pttt}", size=12, color="green700", weight="bold")

                col_khach = ft.Column([
                    ft.Text(f"👤 {ten_kh}", weight="bold", color="blue800"),
                    ft.Text(f"📞 {sdt}", size=12),
                    ft.Text(f"📧 {email}", size=12),
                    ft.Text(f"🏠 {diachi}", size=12, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                    loi_nhan_ui,
                    pttt_ui
                ], spacing=2)

                rows.append(ft.DataRow(cells=[
                    ft.DataCell(
                        ft.Container(ft.Text(f"HD{id_hd:03d}", weight="bold"), alignment=ft.Alignment(-1.0, -1.0))),
                    # Tăng độ rộng cột Thông tin Giao hàng lên 250px để nhét vừa đủ đống chữ
                    ft.DataCell(ft.Container(col_khach, width=250, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(col_ten, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(col_gia, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(col_tt, alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(ft.Text(ngay_ban), alignment=ft.Alignment(-1.0, -1.0))),
                    ft.DataCell(ft.Container(ft.Text(f"{tong_tien:,.0f} đ", color="red", weight="bold", size=15), alignment=ft.Alignment(-1.0, -1.0)))
                ]))

            bang = ft.DataTable(
                columns=[
                    ft.DataColumn(ft.Text("Mã ĐH")), ft.DataColumn(ft.Text("Thông tin Giao hàng")),
                    ft.DataColumn(ft.Text("Hoa (x Số lượng)")), ft.DataColumn(ft.Text("Đơn Giá")),
                    ft.DataColumn(ft.Text("Thành Tiền")),
                    ft.DataColumn(ft.Text("Ngày Bán")), ft.DataColumn(ft.Text("Tổng Đơn Hàng"))
                ], rows=rows, bgcolor="white", border_radius=10, data_row_min_height=70,
                data_row_max_height=float("inf")
            )
            vung_bang_hd.controls.append(ft.Row([bang], alignment="center"))
            try:
                vung_bang_hd.update()
            except:
                pass

        render_bang_hd()

        # ft.Container bọc ft.Row để tránh lỗi Syntax của Flet liên quan đến Padding
        vung_noi_dung.controls.extend([
            ft.Text("BẢNG ĐIỀU KHIỂN & THỐNG KÊ 📊", size=24, weight="bold", color="pink700"), thong_ke_row,
            ft.Divider(height=30, color="transparent"),
            ft.Text("LỊCH SỬ GIAO DỊCH TOÀN SHOP", size=18, weight="bold", color="pink700"),
            ft.Container(content=ft.Row([txt_tim_hd]), padding=ft.padding.only(bottom=10)),
            vung_bang_hd
        ])
        page.update()

    header = ft.Container(content=ft.Row([
        ft.Text("🌸 ADMIN SHOP", color="white", weight="bold", size=22),
        ft.ElevatedButton("Đăng xuất 🚪", bgcolor="white", color="pink700", on_click=mo_dang_xuat)
    ], alignment="spaceBetween"), bgcolor="pink700", padding=15)

    menu = ft.Row([
        ft.ElevatedButton("Trang chủ 🏠", on_click=load_admin),
        ft.ElevatedButton("Thống kê 📊", on_click=load_tk),
        ft.ElevatedButton("Thêm hoa ➕", on_click=reset_va_mo_them_hoa),
        ft.ElevatedButton("Lịch sử xóa 🗑️", on_click=load_thung_rac)
    ], alignment="center")

    page.add(header, ft.Divider(height=10, color="transparent"), menu, vung_noi_dung)
    load_admin()