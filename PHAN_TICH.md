# Phân tích ZaloPay Wallet History CLI

## 1. Input / Output từng chức năng

| Chức năng | Input | Output thường | Output khi gặp bẫy |
|---|---|---|---|
| 1. Xem số dư | không | Số dư: <tiền> (tính bằng <cách>, <n> giao dịch) và Khoản chi lớn nhất: <mã> <tiền> | Lịch sử > 500: không in khoản chi lớn nhất. Không có khoản chi: Chưa có khoản chi nào. |
| 2. Nạp hoặc chi | loại, số tiền | Đã ghi <mã>. Số dư: <tiền> | Lỗi: Loại phải là NAP hoặc CHI, Lỗi: Số tiền phải là số nguyên dương, Lỗi: Số dư không đủ: còn <tiền>; lịch sử giữ nguyên. Chi đúng bằng số dư thì được |
| 3. Nạp lịch sử dài | không | Đã nạp lịch sử 20006 giao dịch. | |
| 4. Đo | không | bảng n | đệ quy (ms) | vòng lặp (ms) và kết quả recursion_fails(5000) | |
| 5. Thoát | | Đã đăng xuất ví. Tạm biệt! | |
| Menu sai | phím khác 1-5 | | Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. |

Luồng chương trình:

1. Tạo lịch sử từ make_txs().
2. Lặp: in menu, đọc lựa chọn.
3. Chọn 1-5 thì gọi chức năng tương ứng, chọn khác thì báo lỗi menu.
4. ValueError của add_tx được bắt và in Lỗi: ..., chương trình không dừng.
5. Chọn 5 thì in lời chào và thoát vòng lặp.

## 2. Call stack của net_rec

Ba giao dịch đầu của dữ liệu mẫu: +500000, -45000, -120000.

    net_rec(txs, 0)                    chờ: 500000 + net_rec(txs, 1)
      net_rec(txs, 1)                  chờ: -45000 + net_rec(txs, 2)
        net_rec(txs, 2)                chờ: -120000 + net_rec(txs, 3)
          net_rec(txs, 3)              i == len(txs) nên trả về 0

Rồi các lời gọi trả về dần: 0, rồi -120000, rồi -165000, rồi 335000.

- Với n giao dịch, stack có tối đa n + 1 khung cùng lúc (n lời gọi và 1 lời gọi cơ sở).
- Bộ nhớ phụ là O(n), còn bản vòng lặp chỉ cần biến total nên là O(1).
- Python giới hạn độ sâu đệ quy bằng sys.getrecursionlimit(); mặc định là 1000, giá trị trên máy tôi: ____ (bạn tự in ra rồi ghi vào). 5.000 giao dịch cần khoảng 5.001 khung, vượt giới hạn nên báo RecursionError.

## 3. Số đo chức năng 4

| n | đệ quy (ms) | vòng lặp (ms) |
|---|---|---|
| 200 | ____ | ____ |
| 400 | ____ | ____ |
| 800 | ____ | ____ |

(Điền số đo trên máy bạn sau khi chạy chức năng 4.)

So sánh:
- Thời gian: cả hai đều O(n), nhưng đệ quy chậm hơn vài lần vì mỗi lời gọi hàm tốn thêm chi phí tạo và huỷ khung.
- Bộ nhớ: đệ quy O(n), vòng lặp O(1).
- Độ an toàn: đệ quy hỏng khi lịch sử dài (RecursionError), vòng lặp chạy được với 100.000 giao dịch.

Vì sao không tăng giới hạn đệ quy: tăng setrecursionlimit chỉ dời mốc lỗi đi xa hơn. Mỗi khung vẫn tốn bộ nhớ, và nếu đặt quá cao thì stack thật của chương trình bị tràn, Python có thể sập hẳn thay vì chỉ báo lỗi. Cửa hàng lúc 20.000 thì đặt 25.000, rồi lúc 100.000 lại hỏng tiếp. Dùng vòng lặp cho lịch sử dài mới giải quyết tận gốc.