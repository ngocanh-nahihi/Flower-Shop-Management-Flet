from SanPham import *
class Hoa(SanPham):
    def __init__(self, ma, ten, don_vi_tinh, ngay_nhap, gia_sp, sl, mau_sac, ynghia):
        SanPham.__init__(self, ma, ten, don_vi_tinh, ngay_nhap, gia_sp, sl)
        self.mau = mau_sac
        self.yn = ynghia

    def in_thong_tin(self):
        SanPham.in_thong_tin(self)
        print(f" Màu sắc : {self.mau}")
        print(f" Ý nghĩa : {self.yn}")