from Hoa_SanPham import *
class QuanLyShopHoa:
    def __init__(self):
        self.ds_hoa = {"H01": Hoa("H01","Hoa Hồng","Bó", "01/01/2026",40000,20,"đỏ - hồng - trắng","Tình yêu"),
                       "H02": Hoa("H02", "Hoa Hướng Dương", "Cành", "01/01/2026", 30000, 15, "vàng","Hy Vọng" ),
                       "H03": Hoa("H03","Hoa Mẫu Đơn","Bó", "01/01/2026",85000,10,"đỏ - hồng - trắng - xanh","May mắn"),
                       "H04": Hoa("H04","Hoa Lan Hồ Điệp","Chậu", "01/01/2026",15000000,10,"tím - xanh - hồng - đỏ","Sang trọng")}

    def nhap_so_thuc(self,cau_hoi):
        while True:
            try:
                gt= float(input(cau_hoi))
                if gt < 0:
                    print(" Lỗi : Giá trị không được là số âm! ")
                    continue
                return gt
            except ValueError:
                print(" Vui lòng nhập con số hợp lệ! ")

    def nhap_so_nguyen(self,cau_hoi):
        while True:
            try:
                gt= int(input(cau_hoi))
                if gt < 0:
                    print(" Lỗi : Giá trị không được là số âm! ")
                    continue
                return gt
            except ValueError:
                print(" Vui lòng nhập số nguyên ( không chứa chữ )! ")

    def nhap_chuoi_chu(self, cau_hoi, ten_truong):
        while True:
            chuoi = input(cau_hoi)
            if all(x.isalpha() or x.isspace() for x in chuoi) and chuoi.strip() != "":
                return chuoi.title()
            print(f" Lỗi: {ten_truong} chỉ được chứa chữ cái và khoảng trắng!")

    def nhap_chuoi_khong_rong(self, cau_hoi, ten_truong):
        while True:
            chuoi = input(cau_hoi)
            if chuoi.strip() != "":
                 return chuoi.title()
            print(f" Lỗi: {ten_truong} không được để trống!")


    def sua_chuoi(self, cau_hoi, gia_tri_cu, kiem_tra_chu_cai=False):
        while True:
            chuoi = input(f" {cau_hoi} (Cũ: {gia_tri_cu}) -> Nhập mới (Enter để giữ nguyên): ")

            if chuoi.strip() == "":
                return gia_tri_cu

            if kiem_tra_chu_cai:
                if all(x.isalpha() or x.isspace() for x in chuoi):
                    return chuoi.title()
                print(" Lỗi: Chỉ được nhập chữ cái và khoảng trắng!")
            else:
                return chuoi.title()


    def sua_so(self, cau_hoi, gia_tri_cu, kieu_so):
        while True:
            chuoi = input(f" {cau_hoi} (Cũ: {gia_tri_cu}) -> Nhập mới (Enter để giữ nguyên): ")

            if chuoi.strip() == "":
                return gia_tri_cu

            try:
                gt = kieu_so(chuoi)
                if gt < 0:
                    print(" Lỗi: Không được nhập số âm!")
                    continue
                return gt
            except ValueError:
                print(" Lỗi: Vui lòng nhập đúng định dạng số!")
    def nhap_danh_sach(self):
        print("\n--- THÊM SẢN PHẨM VÀO DANH SÁCH ---")
        ma = input(" Nhập mã hoa: ").strip().upper()

        if ma in self.ds_hoa:
            print(" Lỗi: Sản phẩm đã có trong danh sách! Quay lại Menu.")
            return

        if ma.strip() == "":
            print(" Lỗi: Mã hoa không được để trống! Quay lại Menu.")
            return

        ten = self.nhap_chuoi_chu(" Nhập tên hoa: ", "Tên hoa")
        mau = self.nhap_chuoi_chu(" Màu sắc: ", "Màu sắc")
        don_vi_tinh = self.nhap_chuoi_chu(" Đơn vị tính (Bó/Lẵng/Chậu...): ", "Đơn vị tính")
        ngay_nhap = self.nhap_chuoi_khong_rong(" Ngày nhập (dd/mm/yy) : ", "Ngày nhập")
        ynghia = input(" Ý nghĩa: ")

        gia = self.nhap_so_thuc(" Giá bán: ")
        sl = self.nhap_so_nguyen(" Số lượng: ")

        hoa_moi = Hoa(ma, ten, don_vi_tinh, ngay_nhap, gia, sl, mau, ynghia)
        self.ds_hoa[ma] = hoa_moi
        print("\n ==> Đã thêm sản phẩm vào danh sách và cập nhật lại!")


    def xuat_ds(self):
        print("\n --- Danh Sách Hoa Hiện Có --- ")
        if len(self.ds_hoa) == 0:
            print(" Chưa có dữ liệu!")
        else:
            for hoa in self.ds_hoa.values():
                print("-" * 25)
                hoa.in_thong_tin()

    def sua(self):
        ma = input("\n Nhập mã hoa cần sửa thông tin: ").strip().upper()
        if ma in self.ds_hoa:
            print("\n --- CHẾ ĐỘ SỬA THÔNG MINH ---")
            print(" (Nhập thông tin mới. Nếu mục nào muốn GIỮ NGUYÊN, hãy bấm ENTER)")

            # Gọi biến hoa
            hoa = self.ds_hoa[ma]

            # (Truyền giá trị cũ vào để nó nhớ)
            hoa.ten = self.sua_chuoi("Tên hoa", hoa.ten, kiem_tra_chu_cai=True)
            hoa.dvt = self.sua_chuoi("Đơn vị tính", hoa.dvt, kiem_tra_chu_cai=True)
            hoa.nn = self.sua_chuoi("Ngày nhập", hoa.nn, kiem_tra_chu_cai=False)

            hoa.gia = self.sua_so("Giá bán", hoa.gia, kieu_so=float)
            hoa.sl = self.sua_so("Số lượng", hoa.sl, kieu_so=int)

            hoa.mau = self.sua_chuoi("Màu sắc", hoa.mau, kiem_tra_chu_cai=True)
            yn_moi = input(f" Ý nghĩa (Cũ: {hoa.yn}) -> Nhập mới (Enter để giữ nguyên): ")
            if yn_moi.strip() != "":  # Chỉ cập nhật nếu người dùng thực sự gõ chữ mới
                hoa.yn = yn_moi

            print("\n ==> Các thông tin bỏ trống sẽ được giữ nguyên -> Cập nhật thành công!.")
        else:
            print(f" Không tìm thấy hoa có mã '{ma}'!")


    def xoa(self):
        ma = input("\n Nhập mã hoa cần xóa: ").strip().upper()
        if ma in self.ds_hoa:
            ten_hoa = self.ds_hoa[ma].ten

            while True:
                xac_nhan = input(f" Bạn có CHẮC CHẮN muốn xóa '{ten_hoa}' không? (Y/N): ").upper()
                if xac_nhan == 'Y':
                    del self.ds_hoa[ma]
                    print("\n ==> Đã xóa thành công!")
                    break
                elif xac_nhan == 'N':
                    print("\n ==> Đã hủy thao tác. Giữ nguyên danh sách ban đầu!")
                    break
                else:
                    print(" Lỗi: Vui lòng chỉ gõ Y (Đồng ý) hoặc N (Từ chối)!")
        else:
            print(f" Không tìm thấy hoa có mã '{ma}'!")

    def ban_hang(self):
        while True:
            ma = input("\n Nhập mã hoa khách muốn mua (hoặc gõ '0' để thoát): ").strip().upper()

            if ma == '0':
                print(" ==> Đã thoát chức năng bán hàng.")
                break

            if ma in self.ds_hoa:
                print("\n --- THÔNG TIN SẢN PHẨM KHÁCH CHỌN ---")
                self.ds_hoa[ma].in_thong_tin()
                print("-" * 40)
                xac_nhan = input(f"\n Khách hàng có muốn mua '{self.ds_hoa[ma].ten}' không? (Y/N): ").upper()

                if xac_nhan == 'Y':
                    # Hỏi số lượng và kiểm tra tồn kho
                    sl_mua = self.nhap_so_nguyen(f" Nhập số lượng mua (Hiện trong kho còn {self.ds_hoa[ma].sl}): ")

                    if sl_mua == 0:
                        print(" ==> Đã hủy giao dịch do số lượng = 0.")
                    elif sl_mua <= self.ds_hoa[ma].sl:
                        # Trừ kho, cộng doanh thu
                        self.ds_hoa[ma].sl -= sl_mua
                        self.ds_hoa[ma].sl_da_ban += sl_mua
                        thanh_tien = sl_mua * self.ds_hoa[ma].gia


                        print("\n" + "=" * 40)
                        print(" HÓA ĐƠN MUA HÀNG ".center(40))
                        print("=" * 40)
                        print(f" Sản phẩm : {self.ds_hoa[ma].ten}")
                        print(f" Số lượng : {sl_mua} {self.ds_hoa[ma].dvt}")
                        print(f" Đơn giá  : {self.ds_hoa[ma].gia:,.0f} VNĐ")
                        print("-" * 40)
                        print(f" TỔNG TIỀN: {thanh_tien:,.0f} VNĐ")
                        print("=" * 40)
                        print(" ==> Giao dịch thành công! Cảm ơn quý khách!\n")
                        break
                    else:
                        print(f" Lỗi: Trong kho chỉ còn {self.ds_hoa[ma].sl}. Không đủ hàng để bán!")
                else:
                    print(" ==> Mua hàng không thành công.")
                    # Khách chê hong mua, hỏi xem có muốn tìm loại khác hem
                    tiep_tuc = input(" Khách có muốn xem thử mã hoa khác không? (Y/N): ").upper()
                    if tiep_tuc != 'Y':
                        print(" Hẹn gặp lại quý khách!")
                        break
            else:
                print(f" Không tìm thấy hoa có mã '{ma}'. Vui lòng thử lại!")

    def thong_ke(self):
        print("\n" + "=" * 100)
        print(" BẢNG THỐNG KÊ CHI TIẾT KHO & DOANH THU ".center(100))
        print("=" * 100)

        tong_sl_kho = 0
        tong_tien_kho = 0
        tong_sl_ban = 0
        tong_doanh_thu = 0

        print(f"{'Tên hoa':<20} | {'SL Tồn':<8} | {'Vốn tồn kho':<20} | {'SL Bán':<8} | {'Doanh thu':<15}")
        print("-" * 100)

        for hoa in self.ds_hoa.values():
            tien_von = hoa.sl * hoa.gia
            tien_ban = hoa.sl_da_ban * hoa.gia

            tong_sl_kho += hoa.sl
            tong_tien_kho += tien_von
            tong_sl_ban += hoa.sl_da_ban
            tong_doanh_thu += tien_ban


            print(f"{hoa.ten:<20} | {hoa.sl:<8} | {tien_von:<20,.0f} VNĐ | {hoa.sl_da_ban:<8} | {tien_ban:<11,.0f} VNĐ")

        print("-" * 100)
        print(f" [TỔNG KHO] Số lượng tồn: {tong_sl_kho}    | Tổng vốn tồn kho: {tong_tien_kho:,.0f} VNĐ")
        print(f" [DOANH THU] Số lượng đã bán: {tong_sl_ban} | Tổng thu về     : {tong_doanh_thu:,.0f} VNĐ")
        print("=" * 100)

    def menu(self):
        while True:
            print("\n" + "=" * 20)
            print(" MENU QUẢN LÝ SHOP HOA ")
            print("1. Nhập sản phẩm vào danh sách")
            print("2. Xuất danh sách sản phẩm")
            print("3. Sửa thông tin sản phẩm")
            print("4. Xóa sản phẩm")
            print("5. Bán hàng")
            print("6. Thống kê (Tổng SL & Thành tiền)")
            print("7. Thoát")
            print("=" * 20)
            try:
                choice = int(input(" Chọn chức năng (1-7): "))
                if choice == 1:
                    self.nhap_danh_sach()
                elif choice == 2:
                    self.xuat_ds()
                elif choice == 3:
                    self.sua()
                elif choice == 4:
                    self.xoa()
                elif choice == 5:
                    self.ban_hang()
                elif choice == 6:
                    self.thong_ke()
                elif choice == 7:
                    print(" Tạm biệt!")
                    break
                else:
                    print(" Lựa chọn không hợp lệ!")
            except ValueError:
                print(" Lỗi: Vui lòng nhập số từ 1 đến 7!")

