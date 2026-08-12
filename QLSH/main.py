import flet as ft
import database as db
from login import hien_thi_dang_nhap
from khach import hien_thi_shop_hoa
from admin import hien_thi_quan_ly_admin
from ds_hoa import ds_hoa

def main(page: ft.Page):
    # Cấu hình các thông số cơ bản cho cửa sổ ứng dụng Desktop
    page.title = "Hệ thống Quản lý Shop Hoa"
    page.window_width = 900
    page.window_height = 700
    page.theme_mode = "light"

    db.khoi_tao_db() #  Khởi động hệ thống kết nối dữ liệu ngầm
    db.seed_du_lieu_hoa(ds_hoa)  # Gọi hàm seed dữ liệu

    # Hàm gọi khi bấm nút Đăng xuất ở giao diện Shop hoặc Admin
    def dang_xuat():
        page.clean()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        # Đưa người dùng quay ngược trở lại trang Đăng nhập
        hien_thi_dang_nhap(page, mo_giao_dien_chinh)
        page.update()

    # Hàm rẽ nhánh màn hình dựa trên Phân Quyền
    def mo_giao_dien_chinh(tk, vai_tro):
        page.clean()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.START

        # Thuật toán phân luồng: Ai là admin thì mở trang back-office, khách thì mở trang storefront
        if vai_tro == "admin":
            hien_thi_quan_ly_admin(page, tk, dang_xuat)
        else:
            hien_thi_shop_hoa(page, tk, vai_tro, dang_xuat)

    # Chạy màn hình khởi động
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    hien_thi_dang_nhap(page, mo_giao_dien_chinh)


ft.run(main)