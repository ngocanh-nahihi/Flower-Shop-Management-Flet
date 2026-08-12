class SanPham:
    def __init__(self, ma, ten, don_vi_tinh, ngay_nhap, gia_sp, sl):
        self.ma = ma
        self.ten = ten
        self.dvt = don_vi_tinh
        self.nn = ngay_nhap
        self.gia = float(gia_sp)
        self.sl = int(sl)
        self.sl_da_ban = 0

    def in_thong_tin(self):
        print(f" Mã sản phẩm : {self.ma}")
        print(f" Tên sản phẩm : {self.ten}")
        print(f" Đơn vị tính sản phẩm (Bó/Lẵng/Chậu...): {self.dvt}")
        print(f" Ngày nhập (dd/mm/yy) : {self.nn}")
        print(f" Giá sản phẩm : {self.gia:,.0f} VNĐ")
        print(f" Số lượng : {self.sl}")
