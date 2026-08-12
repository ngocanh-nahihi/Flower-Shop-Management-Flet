from QLSHoa import *
def dang_nhap():
    so_lan_thu = 0
    while so_lan_thu < 3:
        user = input("Nhập tên đăng nhập: ")
        mk = input("Nhập mật khẩu: ")
        if user == "na" and mk == "123":
            print("\n==> Đăng nhập thành công!")
            return True
        else:
            so_lan_thu += 1
            print(f"Sai tài khoản hoặc mật khẩu! Bạn còn {3 - so_lan_thu} lần thử.\n")
    print("Nhập sai quá nhiều. Chương trình tự động thoát!")
    return False

if dang_nhap():
    ql = QuanLyShopHoa()
    ql.menu()