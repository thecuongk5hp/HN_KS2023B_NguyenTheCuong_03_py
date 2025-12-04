import csv
import json
import os
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_CSV = os.path.join(BASE_DIR, "data.csv")
DATA_JSON = os.path.join(BASE_DIR, "data.json")


def tinh_tien(gia_ngay, so_ngay_o, dv):
    total = gia_ngay * so_ngay_o + dv
    if total > 10000000:
        rank = "Diamond"
    elif total > 5000000:
        rank = "Gold"
    else:
        rank = "Silver"
    return total, rank


def _normalize_room(raw):
    """Chuẩn hoá bản ghi phòng (kiểu dữ liệu và key mặc định)."""
    room = {}
    room["ma_phong"] = raw.get("ma_phong", "")
    room["loai_phong"] = raw.get("loai_phong", "")

    def to_int(k, default=0):
        v = raw.get(k, default)
        try:
            return int(v)
        except Exception:
            return default

    room["gia_ngay"] = to_int("gia_ngay")
    room["so_ngay_o"] = to_int("so_ngay_o")
    room["dich_vu_them"] = to_int("dich_vu_them")
    room["tong_tien"] = to_int("tong_tien")

    ph = raw.get("phan_hang")
    if not ph:
        total, rank = tinh_tien(
            room["gia_ngay"], room["so_ngay_o"], room["dich_vu_them"]
        )
        room["tong_tien"] = total
        room["phan_hang"] = rank
    else:
        room["phan_hang"] = ph

    return room


def load_data():
    rooms = []

    if os.path.exists(DATA_JSON):
        try:
            with open(DATA_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    rooms = [_normalize_room(r) for r in data]
                    return rooms
        except (json.JSONDecodeError, ValueError):
            pass

    if os.path.exists(DATA_CSV):
        with open(DATA_CSV, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rooms.append(_normalize_room(row))

    return rooms


def save_data(rooms):
    with open(DATA_CSV, "w", newline="", encoding="utf-8") as f:
        fieldnames = ["ma_phong", "loai_phong", "gia_ngay",
                      "so_ngay_o", "dich_vu_them", "tong_tien", "phan_hang"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rooms)


# ====================== HIỂN THỊ DANH SÁCH =======================
def show_rooms(rooms):
    print("\n===== DANH SÁCH PHÒNG =====")

    if not rooms:
        print("Danh sách trống hoặc file không có dữ liệu!")
        return

    print("{:<10} {:<12} {:<10} {:<10} {:<12} {:<12} {:<10}".format(
        "Mã", "Loại", "Giá/ngày", "Số ngày", "Dịch vụ", "Tổng tiền", "Hạng"
    ))

    for r in rooms:
        print("{:<10} {:<12} {:<10} {:<10} {:<12} {:<12} {:<10}".format(
            r["ma_phong"], r["loai_phong"], r["gia_ngay"], r["so_ngay_o"],
            r["dich_vu_them"], r["tong_tien"], r["phan_hang"]
        ))


# ====================== THÊM PHÒNG ======================
def add_room(rooms):
    print("\n===== THÊM MỚI PHÒNG =====")
    ma = input("Nhập mã phòng: ")

    for r in rooms:
        if r["ma_phong"] == ma:
            print("Mã phòng đã tồn tại!")
            return

    loai = input("Loại phòng: ")
    gia = int(input("Giá/ngày: "))
    ngay = int(input("Số ngày ở: "))
    dv = int(input("Dịch vụ thêm: "))

    total, rank = tinh_tien(gia, ngay, dv)

    room = {
        "ma_phong": ma,
        "loai_phong": loai,
        "gia_ngay": gia,
        "so_ngay_o": ngay,
        "dich_vu_them": dv,
        "tong_tien": total,
        "phan_hang": rank
    }

    rooms.append(room)
    print("✔ Đã thêm phòng thành công!")


# ====================== CẬP NHẬT PHÒNG ======================
def update_room(rooms):
    print("\n===== CẬP NHẬT PHÒNG =====")
    ma = input("Nhập mã phòng cần cập nhật: ")

    for r in rooms:
        if r["ma_phong"] == ma:
            print("Tìm thấy phòng!")

            r["so_ngay_o"] = int(input("Số ngày ở mới: "))
            r["dich_vu_them"] = int(input("Dịch vụ thêm mới: "))

            r["tong_tien"], r["phan_hang"] = tinh_tien(
                r["gia_ngay"], r["so_ngay_o"], r["dich_vu_them"]
            )

            print("Cập nhật thành công!")
            return

    print(" Không tìm thấy phòng!")


# ====================== XOÁ PHÒNG ======================
def delete_room(rooms):
    print("\n===== XOÁ PHÒNG =====")
    ma = input("Nhập mã phòng cần xoá: ")

    for r in rooms:
        if r["ma_phong"] == ma:
            confirm = input("Bạn chắc chắn xoá? (y/n): ").lower()
            if confirm == "y":
                rooms.remove(r)
                print(" Đã xoá phòng!")
            else:
                print(" Hủy xoá.")
            return

    print(" Không tìm thấy phòng!")


# ====================== TÌM KIẾM ======================
def search_room(rooms):
    print("\n===== TÌM KIẾM =====")
    keyword = input("Nhập mã phòng hoặc loại phòng: ").lower()

    results = [r for r in rooms if keyword in r["ma_phong"].lower()
               or keyword in r["loai_phong"].lower()]

    if results:
        print(" Kết quả tìm kiếm:")
        show_rooms(results)
    else:
        print(" Không tìm thấy phòng nào!")


# ====================== SẮP XẾP ======================
def sort_rooms(rooms):
    print("\n===== SẮP XẾP =====")
    print("1. Theo tổng tiền giảm dần")
    print("2. Theo số ngày ở giảm dần")

    choice = input("Chọn: ")

    if choice == "1":
        rooms.sort(key=lambda x: x["tong_tien"], reverse=True)
    elif choice == "2":
        rooms.sort(key=lambda x: x["so_ngay_o"], reverse=True)

    print("✔ Đã sắp xếp xong!")


# ====================== THỐNG KÊ ======================
def thong_ke(rooms):
    print("\n===== THỐNG KÊ =====")

    stats = {"Diamond": 0, "Gold": 0, "Silver": 0}

    for r in rooms:
        stats[r["phan_hang"]] += 1

    print("Diamond:", stats["Diamond"])
    print("Gold:", stats["Gold"])
    print("Silver:", stats["Silver"])

    return stats


# ====================== VẼ BIỂU ĐỒ ======================
def ve_bieu_do(rooms):
    stats = thong_ke(rooms)

    labels = stats.keys()
    values = stats.values()

    plt.pie(values, labels=labels, autopct="%1.1f%%")
    plt.title("Phân hạng khách hàng")
    plt.show()


# ====================== MENU ======================
def menu():
    rooms = load_data()

    while True:
        print("\n===== MENU QUẢN LÝ KHÁCH SẠN =====")
        print("1. Hiển thị danh sách phòng")
        print("2. Thêm mới phòng")
        print("3. Cập nhật thông tin phòng")
        print("4. Xoá phòng")
        print("5. Tìm kiếm phòng")
        print("6. Sắp xếp danh sách phòng")
        print("7. Thống kê doanh thu")
        print("8. Vẽ biểu đồ thống kê")
        print("9. Lưu file CSV")
        print("10. Thoát")

        choice = input("Chọn chức năng: ")

        if choice == "1":
            show_rooms(rooms)
        elif choice == "2":
            add_room(rooms)
        elif choice == "3":
            update_room(rooms)
        elif choice == "4":
            delete_room(rooms)
        elif choice == "5":
            search_room(rooms)
        elif choice == "6":
            sort_rooms(rooms)
        elif choice == "7":
            thong_ke(rooms)
        elif choice == "8":
            ve_bieu_do(rooms)
        elif choice == "9":
            save_data(rooms)
            print(" Đã lưu file data.csv!")
        elif choice == "10":
            save_data(rooms)
            print(" Đã lưu & thoát!")
            break
        else:
            print(" Lựa chọn không hợp lệ!")


# ====================== CHẠY CHƯƠNG TRÌNH ======================
menu()
