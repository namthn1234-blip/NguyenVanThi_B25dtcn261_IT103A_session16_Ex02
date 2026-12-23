# Phân tích và thiết kế: lô thuốc Pharmacity

## 1. Input / Output

Dữ liệu chính: `lots`, list các lô [mã lô, tên thuốc, hạn dùng] theo thứ tự nhập kho, cả ba đều là chuỗi. Khi có lỗi, kho không đổi và chương trình quay lại menu.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lô | Không | Các dòng "L04 \| Siro ho \| 2026-08-05", hạn sớm trước, cùng hạn theo mã | Kho trống: "Kho trống" |
| 2. Nhập lô | mã, tên, hạn (str) | "Đã nhập lô <mã>" | "Lỗi: Mã lô không được để trống"; "Lỗi: Mã lô đã có: <mã>"; "Lỗi: Tên thuốc không được để trống"; "Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ" |
| 3. Xuất lô | Không | "Xuất lô <mã> (<tên>, hạn <ngày>)", lô bị lấy khỏi kho | "Lỗi: Kho trống" |
| 4. Lô đã hết hạn | ngày kiểm tra (str) | Các lô có hạn TRƯỚC ngày đó | "Không có lô hết hạn"; lỗi ngày như trên |
| 5. Thoát | Không | "Còn <n> lô trong kho. Tạm biệt!" | Không |
| Chọn menu | lựa chọn (str) | Chạy chức năng tương ứng | "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5." |

Các bẫy khác:

- Mã "l02" được viết hoa thành "L02" nên bị coi là trùng.
- Hai lô cùng hạn: mã nhỏ hơn đứng trước và được xuất trước.
- Lô có hạn đúng ngày kiểm tra chưa tính là hết hạn (dùng `<`, không dùng `<=`).
- Theo đề, ngày 01–31 được chấp nhận với mọi tháng, nên 2027-02-31 vẫn hợp lệ.

## 2. Luồng chương trình

```
lots = make_lots()
lặp:
    in menu, đọc lựa chọn
    thử:
        "1": in sort_by_expiry(lots)
        "2": đọc mã, tên, hạn; add_lot
        "3": next_to_sell(lots), in lô vừa xuất
        "4": đọc ngày; expired(lots, ngày)
        "5": thoát vòng lặp
        khác: báo lựa chọn không hợp lệ
    nếu ValueError: in "Lỗi: <thông báo>"
    nếu hết dữ liệu nhập hoặc Ctrl+C: thoát vòng lặp
in số lô còn lại và lời tạm biệt
```

## 3. So sánh ngày dạng chuỗi

Chuỗi được so từng ký tự từ trái sang phải. YYYY-MM-DD xếp phần quan trọng nhất trước (năm, rồi tháng, rồi ngày) và có độ rộng cố định nhờ số 0 đệm, nên thứ tự chuỗi trùng thứ tự thời gian.

DD/MM/YYYY so ngày trước, năm sau cùng nên sai. Ví dụ "01/12/2026" < "15/03/2026" vì "0" < "1", dù 01/12/2026 đến sau 15/03/2026.

Thiếu số 0 đệm cũng sai: "2027-2-01" > "2027-10-01" vì "2" > "1". Vì vậy `check_date` bắt buộc đúng dạng 4-2-2.

## 4. Insertion sort: giải thuật, lưu đồ, số phép so sánh

- B1: chép từng lô sang `rows`; đặt i = 1.
- B2: nếu i ≥ n thì trả `rows`, kết thúc.
- B3: đặt current = rows[i], j = i − 1.
- B4: khi j ≥ 0 và (hạn, mã) của rows[j] lớn hơn của current: dời rows[j] sang j + 1, giảm j. Lặp lại B4.
- B5: đặt current vào rows[j + 1], tăng i, quay lại B2.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["rows = bản chép từng lô; i = 1"]
    B --> C{"i < n?"}
    C -- Không --> Z([Trả rows])
    C -- Có --> D["current = rows[i]; j = i - 1"]
    D --> E{"j >= 0?"}
    E -- Không --> H["rows[j+1] = current; i = i + 1"]
    E -- Có --> F{"khóa rows[j] > khóa current?"}
    F -- Có --> G["rows[j+1] = rows[j]; j = j - 1"]
    G --> E
    F -- Không --> H
    H --> C
```

Chạy tay trên 4 lô mẫu:

| Bước | List sau bước |
|---|---|
| Ban đầu | L01, L02, L03, L04 |
| i = 1 (chèn L02) | L02, L01, L03, L04 |
| i = 2 (chèn L03) | L02, L03, L01, L04 |
| i = 3 (chèn L04) | L04, L02, L03, L01 |

Số phép so sánh (đếm số lần so hai khóa):

| Trường hợp | Công thức | n = 3001 |
|---|---|---|
| Đã xếp sẵn | n − 1, tức O(n) | 3.000 |
| Gần xếp (Bẫy 5: lô lệch ở cuối) | 2999 + 3000 = 5999, gần O(n) | 5.999 |
| Xếp ngược | n(n − 1)/2, tức O(n²) | 4.501.500 |

Ở Bẫy 5, 3.000 lô đầu chỉ cần 2.999 lần so sánh. Lô lệch phải đi từ cuối về vị trí thứ hai: 2.999 lần dời và 3.000 lần so sánh.
