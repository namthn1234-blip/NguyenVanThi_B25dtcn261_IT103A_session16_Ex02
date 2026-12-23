"""Quản lý lô thuốc theo hạn dùng ở nhà thuốc Pharmacity: hết hạn trước, xuất trước."""


def make_lots():
    """Có sẵn. Dữ liệu mẫu: list các lô [mã lô, tên thuốc, hạn dùng YYYY-MM-DD] theo thứ tự nhập kho."""
    return [["L01", "Paracetamol 500mg", "2027-03-15"], ["L02", "Vitamin C", "2026-11-30"],
            ["L03", "Oresol", "2027-01-10"], ["L04", "Siro ho", "2026-08-05"]]


def check_date(text):
    """Ngày dạng YYYY-MM-DD, năm 2020-2040, tháng 01-12, ngày 01-31; trả chuỗi đã bỏ khoảng trắng; sai thì ValueError."""
    date = text.strip()
    parts = date.split("-")
    # Đúng 3 phần, độ dài 4-2-2, chỉ gồm chữ số 0-9
    if [len(part) for part in parts] == [4, 2, 2] and all(part.isascii() and part.isdigit() for part in parts):
        year, month, day = (int(part) for part in parts)
        if 2020 <= year <= 2040 and 1 <= month <= 12 and 1 <= day <= 31:
            return date
    raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")


def add_lot(lots, code, drug, date_text):
    """Nhập lô mới vào cuối; mã lô viết hoa, không trùng; trả mã lô."""
    new_code = code.strip().upper()
    if not new_code:
        raise ValueError("Mã lô không được để trống")
    for lot in lots:
        if lot[0].upper() == new_code:
            raise ValueError("Mã lô đã có: " + new_code)
    drug_name = drug.strip()
    if not drug_name:
        raise ValueError("Tên thuốc không được để trống")
    # Kiểm tra ngày trước khi thêm, để lỗi không làm đổi kho
    date = check_date(date_text)
    lots.append([new_code, drug_name, date])
    return new_code


def sort_by_expiry(lots):
    """List MỚI các lô xếp hạn dùng tăng dần, cùng hạn thì theo mã lô; Insertion sort, không sửa lots."""
    rows = [lot[:] for lot in lots]
    for i in range(1, len(rows)):
        current = rows[i]
        current_key = (current[2], current[0])
        j = i - 1
        # Dời các lô lớn hơn sang phải để chừa chỗ cho lô đang xét
        while j >= 0 and (rows[j][2], rows[j][0]) > current_key:
            rows[j + 1] = rows[j]
            j -= 1
        rows[j + 1] = current
    return rows


def next_to_sell(lots):
    """Lấy ra lô có hạn dùng sớm nhất (cùng hạn: mã nhỏ hơn) để bán trước; trả lô đó."""
    if not lots:
        raise ValueError("Kho trống")
    # Chỉ cần tìm lô nhỏ nhất, không phải xếp cả kho
    best = 0
    for i in range(1, len(lots)):
        if (lots[i][2], lots[i][0]) < (lots[best][2], lots[best][0]):
            best = i
    return lots.pop(best)


def expired(lots, today_text):
    """Các lô có hạn dùng TRƯỚC ngày today, xếp theo hạn dùng."""
    today = check_date(today_text)
    return [lot for lot in sort_by_expiry(lots) if lot[2] < today]
