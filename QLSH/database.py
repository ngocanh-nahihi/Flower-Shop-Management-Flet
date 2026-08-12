import sqlite3
from Hoa_SanPham import Hoa
from datetime import datetime, timedelta, timezone

#Mở kết nối với file 'shophoa.db'.
def ket_noi():
    conn = sqlite3.connect("shophoa.db", timeout=10)
    conn.execute("PRAGMA journal_mode=WAL;") #Bật chế độ WAL để cho phép nhiều luồng (Khách và Admin) đọc/ghi cùng lúc mà không bị treo App.
    return conn

#Dịch định dạng thời gian từ chuẩn máy tính (Năm-Tháng-Ngày) sang chuẩn Việt Nam (Ngày/Tháng/Năm).
def format_date(d_str):
    if not d_str: return ""
    try:
        return datetime.strptime(str(d_str), "%Y-%m-%d %H:%M:%S").strftime("%d/%m/%Y %H:%M:%S")
    except:
        return d_str


def khoi_tao_db():
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        #  tạo cấu trúc bảng cơ bản
        cursor.execute(
            'CREATE TABLE IF NOT EXISTS users (taikhoan TEXT PRIMARY KEY, matkhau TEXT NOT NULL, vaitro TEXT NOT NULL)')
        cursor.execute(
            'CREATE TABLE IF NOT EXISTS hoa (ma TEXT PRIMARY KEY, ten TEXT NOT NULL, dvt TEXT, ngay_nhap TEXT, '
            'gia REAL NOT NULL, sl INTEGER NOT NULL, mau_sac TEXT, yn TEXT, sl_da_ban INTEGER DEFAULT 0)')

        cursor.execute(
            'CREATE TABLE IF NOT EXISTS hoadon (id INTEGER PRIMARY KEY AUTOINCREMENT, ngay_ban TIMESTAMP DEFAULT CURRENT_TIMESTAMP,'
            ' tong_tien REAL NOT NULL, ten_kh TEXT, sdt TEXT, email TEXT, dia_chi TEXT, loi_nhan TEXT, tai_khoan TEXT)')

        cursor.execute(
            'CREATE TABLE IF NOT EXISTS cthd (id_hoadon INTEGER, ma_hoa TEXT, so_luong INTEGER, gia_ban REAL, PRIMARY KEY (id_hoadon, ma_hoa),'
            ' FOREIGN KEY(id_hoadon) REFERENCES hoadon(id), FOREIGN KEY(ma_hoa) REFERENCES hoa(ma))')

        cursor.execute(
            'CREATE TABLE IF NOT EXISTS thung_rac (ma TEXT PRIMARY KEY, ten TEXT NOT NULL, dvt TEXT, ngay_nhap TEXT,'
            ' gia REAL NOT NULL, sl INTEGER NOT NULL, mau_sac TEXT, yn TEXT, sl_da_ban INTEGER DEFAULT 0)')
        #Bọc trong try-except để tự động chèn thêm cột mới vào CSDL cũ mà không báo lỗi nếu cột đó đã có sẵn.
        try:
            cursor.execute("ALTER TABLE hoadon ADD COLUMN email TEXT")
        except:
            pass

        try:
            cursor.execute("ALTER TABLE hoadon ADD COLUMN dia_chi TEXT")
        except:
            pass

        try:
            cursor.execute("ALTER TABLE hoadon ADD COLUMN loi_nhan TEXT")
        except:
            pass

        #Lưu hình thức thanh toán của khách
        try:
            cursor.execute("ALTER TABLE hoadon ADD COLUMN phuong_thuc TEXT")
        except:
            pass
        #Tại tài khoản admin gốc để bảo vệ hệ thống
        cursor.execute("SELECT * FROM users WHERE taikhoan = 'na'")
        if cursor.fetchone() is None: cursor.execute("INSERT INTO users VALUES ('na', '123', 'admin')")
        conn.commit()
    finally:
        conn.close()


#Bơm dữ liệu mồi: Nếu kho hàng trống, tự động nạp 6 bó hoa mặc định.
def seed_du_lieu_hoa(ds_hoa_ban_dau):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM hoa")
        if cursor.fetchone()[0] == 0:
            for h in ds_hoa_ban_dau.values():
                cursor.execute(
                    "INSERT INTO hoa (ma, ten, dvt, ngay_nhap, gia, sl, mau_sac, yn) VALUES (?, ?, 'Bó', '01/04/2026', ?, ?, 'Đa dạng', ?)",
                    (h.ma, h.ten, h.gia, h.sl, getattr(h, 'yn', '')))
            conn.commit()
    finally:
        conn.close()


# nhóm hàm xác thực tài khoản
def kiem_tra_dang_nhap(tai_khoan, mat_khau, vai_tro):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE taikhoan=? AND matkhau=? AND vaitro=?",
                       (tai_khoan, mat_khau, vai_tro))
        return cursor.fetchone() is not None
    finally:
        conn.close()

def kiem_tra_mat_khau_ton_tai(mk):
    conn = ket_noi()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE matkhau=?", (mk,))
    res = cursor.fetchone()
    conn.close()
    return res is not None

def dang_ky_tai_khoan(tai_khoan, mat_khau):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users VALUES (?, ?, 'khach')", (tai_khoan, mat_khau))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()



# nhóm hàm quản lý hoa và kho
def lay_danh_sach_hoa():
    conn = ket_noi()
    ds = {}
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM hoa ORDER BY ma ASC")
        for r in cursor.fetchall():
            h = Hoa(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7])
            h.sl_da_ban = r[8]
            ds[r[0]] = h
    finally:
        conn.close()
    return ds


#Hàm kép: Thêm mới hoa (Insert) hoặc Cập nhật (Update) dựa trên cờ is_update.
def luu_hoa(h: Hoa, is_update=False):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        if is_update:
            cursor.execute('UPDATE hoa SET ten=?, gia=?, sl=?, yn=? WHERE ma=?',
                           (h.ten, h.gia, h.sl, getattr(h, 'yn', ''), h.ma))
        else:
            cursor.execute(
                "INSERT INTO hoa (ma, ten, dvt, ngay_nhap, gia, sl, mau_sac, yn) VALUES (?, ?, 'Bó', '31/03/2026', ?, ?, 'Đa dạng', ?)",
                (h.ma, h.ten, h.gia, h.sl, getattr(h, 'yn', '')))
        conn.commit()
    finally:
        conn.close()


#NHÓM HÀM XỬ LÝ HÓA ĐƠN LÕI
#Lưu Hóa Đơn -> Sinh ID -> Lưu Chi Tiết -> Trừ Tồn Kho ảo. Nếu 1 trong 4 bước gặp lỗi, hệ thống sẽ rollback để tránh rác dữ liệu.
def luu_hoa_don(gio_hang, tong_tien, ten_kh, sdt, email, dia_chi, loi_nhan, phuong_thuc, tai_khoan):
    conn = ket_noi()
    try:
        # Lấy giờ hiện tại chuẩn Việt Nam (UTC + 7)
        gio_vn = (datetime.now(timezone.utc) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
        cursor = conn.cursor()
        #Tạo tờ Hóa đơn tổng
        cursor.execute(
            "INSERT INTO hoadon (tong_tien, ten_kh, sdt, email, dia_chi, loi_nhan, phuong_thuc, tai_khoan, ngay_ban) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (tong_tien, ten_kh, sdt, email, dia_chi, loi_nhan, phuong_thuc, tai_khoan, gio_vn))
        id_hd = cursor.lastrowid # Lấy ngay id của hóa đơn vừa tạo

        #Lặp qua giỏ hàng để lưu chi tiết & Trừ hàng trong kho
        for ma, item in gio_hang.items():
            h, sl_mua = item["hoa"], item["sl"]
            cursor.execute("INSERT INTO cthd (id_hoadon, ma_hoa, so_luong, gia_ban) VALUES (?, ?, ?, ?)",
                           (id_hd, ma, sl_mua, h.gia))
            # Cập nhật số lượng tồn kho và tăng số lượng đã bán
            cursor.execute("UPDATE hoa SET sl = sl - ?, sl_da_ban = sl_da_ban + ? WHERE ma = ?", (sl_mua, sl_mua, ma))
        conn.commit() # xác nhận giao dịch thành công
        return True
    except Exception as e:
        print("Lỗi lưu đơn:", e)
        return False
    finally:
        conn.close()


#Không xóa mất dữ liệu mà dời tạm sang bảng thung_rac ( hay còn gọi là thủ thuật xóa mềm).
def xoa_hoa(ma):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute(
            'CREATE TABLE IF NOT EXISTS thung_rac (ma TEXT PRIMARY KEY, ten TEXT NOT NULL, dvt TEXT, ngay_nhap TEXT, '
            'gia REAL NOT NULL, sl INTEGER NOT NULL, mau_sac TEXT, yn TEXT, sl_da_ban INTEGER DEFAULT 0)')
        cursor.execute("SELECT * FROM hoa WHERE ma=?", (ma,))
        hoa_bi_xoa = cursor.fetchone()
        if hoa_bi_xoa:
            cursor.execute("INSERT OR REPLACE INTO thung_rac VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", hoa_bi_xoa)

        cursor.execute("DELETE FROM hoa WHERE ma=?", (ma,))
        conn.commit()
    finally:
        conn.close()




# Truy vấn lịch sử hóa đơn
#Dành cho Admin: Lấy toàn hóa đơn. Dùng left join để gộp chi tiết sản phẩm thành 1 chuỗi dài ngăn cách bởi dấu |
def lay_danh_sach_hoa_don():
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        query = '''SELECT h.id, h.ten_kh, h.sdt, h.email, h.dia_chi, h.loi_nhan, h.phuong_thuc, h.ngay_ban, h.tong_tien,
         GROUP_CONCAT(hoa.ten || '|' || cthd.so_luong || '|' || cthd.gia_ban, '\n') FROM hoadon h 
         LEFT JOIN cthd ON h.id = cthd.id_hoadon LEFT JOIN hoa ON cthd.ma_hoa = hoa.ma GROUP BY h.id ORDER BY h.id DESC'''
        cursor.execute(query)
        rows = cursor.fetchall()
        result = []
        for r in rows:
            r_list = list(r)
            r_list[7] = format_date(r_list[7])# Vị trí 7 là ngày bán, dịch format ở đây
            result.append(tuple(r_list))
        return result
    finally:
        conn.close()


#Dành cho Khách: Thêm lệnh WHERE h.tai_khoan = ? để chỉ lấy hóa đơn của chính chủ.
def lay_danh_sach_hoa_don_khach(tai_khoan):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        query = '''SELECT h.id, h.ten_kh, h.sdt, h.email, h.dia_chi, h.loi_nhan, h.phuong_thuc, h.ngay_ban, h.tong_tien, GROUP_CONCAT(hoa.ten || '|' || cthd.so_luong || '|' || cthd.gia_ban, '\n') FROM hoadon h LEFT JOIN cthd ON h.id = cthd.id_hoadon LEFT JOIN hoa ON cthd.ma_hoa = hoa.ma WHERE h.tai_khoan = ? GROUP BY h.id ORDER BY h.id DESC'''
        cursor.execute(query, (tai_khoan,))
        rows = cursor.fetchall()
        result = []
        for r in rows:
            r_list = list(r)
            r_list[7] = format_date(r_list[7])
            result.append(tuple(r_list))
        return result
    finally:
        conn.close()


def kiem_tra_tai_khoan_ton_tai(tai_khoan):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE taikhoan=?", (tai_khoan,))
        return cursor.fetchone() is not None
    finally:
        conn.close()


def cap_nhat_mat_khau(tai_khoan, mk_moi):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET matkhau=? WHERE taikhoan=?", (mk_moi, tai_khoan))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()


def lay_danh_sach_thung_rac():
    conn = ket_noi()
    ds = {}
    try:
        cursor = conn.cursor()
        cursor.execute(
            'CREATE TABLE IF NOT EXISTS thung_rac (ma TEXT PRIMARY KEY, ten TEXT NOT NULL, dvt TEXT, ngay_nhap TEXT, gia REAL NOT NULL, sl INTEGER NOT NULL, mau_sac TEXT, yn TEXT, sl_da_ban INTEGER DEFAULT 0)')
        cursor.execute("SELECT * FROM thung_rac ORDER BY ma ASC")
        for r in cursor.fetchall():
            h = Hoa(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7])
            h.sl_da_ban = r[8]
            ds[r[0]] = h
    except:
        pass
    finally:
        conn.close()
    return ds


#NHÓM HÀM KHÔI PHỤC DỮ LIỆU RÁC
#Chuyển lại sản phẩm từ bảng thung_rac về bảng hoa
def khoi_phuc_hoa(ma):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM thung_rac WHERE ma=?", (ma,))
        h = cursor.fetchone()
        if h:
            cursor.execute("INSERT OR REPLACE INTO hoa VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", h)
            cursor.execute("DELETE FROM thung_rac WHERE ma=?", (ma,))
            conn.commit()
            return True
    except:
        return False
    finally:
        conn.close()


#Hủy diệt dữ liệu vĩnh viễn khỏi hệ thống
def xoa_vinh_vien_hoa(ma):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM thung_rac WHERE ma=?", (ma,))
        conn.commit()
    finally:
        conn.close()


def cap_nhat_thung_rac(h: Hoa):
    conn = ket_noi()
    try:
        cursor = conn.cursor()
        cursor.execute('UPDATE thung_rac SET ten=?, gia=?, sl=?, yn=? WHERE ma=?',
                       (h.ten, h.gia, h.sl, getattr(h, 'yn', ''), h.ma))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()