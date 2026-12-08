# Phân tích và thiết kế: quầy thu ngân Co.opmart

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / dữ liệu sai |
|---|---|---|---|
| 1. Xem hai quầy | Không có | In nội dung mỗi quầy theo thứ tự số tăng dần; quầy rỗng in `None` | Sau khi gộp, quầy 2 in `None`; quầy 1 rỗng cũng in `None` |
| 2. Khách vào quầy | Số quầy `1` hoặc `2` | Cấp `next_number`, nối node vào cuối quầy và tăng số tiếp theo; ví dụ `Khách số 111 vào quầy 1.` | Quầy khác 1/2: `Lỗi: Quầy phải là 1 hoặc 2`. Quầy rỗng nhận khách như bình thường |
| 3. Đóng quầy 2 | Chọn giải pháp 1 hoặc 2 | Chuyển các node quầy 2 sang quầy 1 theo thứ tự số; in `Đã chuyển <k> khách sang quầy 1.` | Quầy 2 rỗng: chuyển 0 khách. Quầy 1 rỗng: nhận toàn bộ node quầy 2. Chọn sai ở menu phụ: `Lựa chọn không hợp lệ.` |
| 4. Phục vụ khách | Số quầy `1` hoặc `2` | Bỏ khách ở đầu hàng và in `Quầy <k> phục vụ khách số <số>.` | Quầy sai: `Lỗi: Quầy phải là 1 hoặc 2`. Quầy hợp lệ nhưng rỗng: `Lỗi: Quầy <k> không có khách` |
| 5. Đo hai giải pháp | Không có; dùng n = 500, 1.000, 2.000 | In bảng thời gian của hai cách gộp, đơn vị ms | Gộp trên hai cặp quầy mới cho mỗi phép đo; thời gian tạo dữ liệu không tính |
| 6. Thoát | Chọn `6` | In `Co.opmart cảm ơn quý khách!` rồi kết thúc | Nếu đầu vào đóng, chương trình cũng kết thúc gọn với lời cảm ơn |
| Menu chính | Lựa chọn `1..6` | Gọi chức năng tương ứng | Lựa chọn khác: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Các hàm nghiệp vụ nhận dữ liệu qua tham số, trả kết quả hoặc báo `ValueError`; chúng không đọc bàn phím và không in màn hình. Danh sách chờ luôn được lưu bằng các node liên kết đơn có `head` và `tail`.

## 2. Luồng chương trình

1. Tạo cửa hàng mẫu: quầy 1 có `101 -> 104 -> 105 -> 109`; quầy 2 có `103 -> 106 -> 107 -> 108 -> 110`; số tiếp theo là 111.
2. In menu rồi đọc lựa chọn trong vòng lặp cho đến khi chọn thoát hoặc đầu vào kết thúc.
3. Với chức năng xem, in chuỗi của hai quầy. Với khách vào quầy, kiểm tra quầy, nối số tiếp theo ở `tail` rồi tăng bộ đếm.
4. Với chức năng đóng quầy, đọc lựa chọn giải pháp và gọi `merge_v1` hoặc `merge_v2`; in số node đã chuyển.
5. Với phục vụ, kiểm tra quầy, bỏ node đầu; nếu quầy trống thì báo lỗi và tiếp tục vòng lặp.
6. Với chức năng đo, tạo cặp dữ liệu riêng cho từng cách gộp trước khi tính thời gian, sau đó in kết quả.

## 3. Hai giải pháp gộp

Hai quầy đầu vào đều đã được sắp tăng dần. Không cách nào tạo node mới hoặc lưu hàng chờ vào list Python; node được tháo khỏi quầy 2 và móc trực tiếp vào chuỗi kết quả.

### Giải pháp 1: chèn từng node vào vị trí phù hợp

Lấy lần lượt node đầu quầy 2, tháo liên kết khỏi quầy 2 rồi tìm vị trí chèn trong quầy 1. Trường hợp nhỏ hơn `head` thì cập nhật `head`; trường hợp lớn nhất thì nối vào `tail`; còn lại thì duyệt đến node đứng trước vị trí chèn. Vì mỗi node mới được tìm chỗ từ đầu, cách này dễ hình dung nhưng có thể quét lại phần lớn quầy 1 nhiều lần.

Ví dụ:

```text
Quầy 1: 101 -> 104 -> 109 -> None
Quầy 2: 103 -> 106 -> 110 -> None

Lần lượt chèn: 103, 106, 110
Kết quả:      101 -> 103 -> 104 -> 106 -> 109 -> 110 -> None
```

Với `n` node ở quầy 1 và `m` node ở quầy 2, mỗi lần chèn có thể phải duyệt đến `n + m` node. Thời gian xấu nhất `O(m(n + m))` (trường hợp hai hàng xen kẽ, tương đương `O(nm + m²)`); bộ nhớ phụ `O(1)`. Nếu quầy 1 rỗng hoặc tất cả khách quầy 2 đứng sau `tail`, mỗi node chỉ cần nối cuối nên thời gian là `O(m)`.

### Giải pháp 2: trộn hai chuỗi đã sắp xếp

Giữ hai con trỏ ở đầu hai quầy. Mỗi lượt lấy node có số nhỏ hơn, nối node đó vào cuối chuỗi kết quả và tiến con trỏ tương ứng. Khi một quầy hết node, móc phần còn lại của quầy kia vào cuối. Cập nhật `head`, `tail` và đặt `head`, `tail` quầy 2 về `None`.

```text
Quầy 1: 101 -> 104 -> 109 -> None   (con trỏ trái)
Quầy 2: 103 -> 106 -> 110 -> None   (con trỏ phải)

Chọn: 101, 103, 104, 106, 109, 110
Kết quả: 101 -> 103 -> 104 -> 106 -> 109 -> 110 -> None
```

Mỗi node của hai quầy được đi qua tối đa một lần: tối đa `n + m` lượt, thời gian `O(n + m)`, bộ nhớ phụ `O(1)`. Các node cũ được nối lại trực tiếp nên các tham chiếu node mà màn hình giữ vẫn hợp lệ.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | Xấu nhất `O(m(n+m))`; trên dữ liệu xen kẽ chậm rõ khi tăng kích thước | `O(n+m)`; mỗi node được xét một lần, nhanh với hàng lớn |
| Bộ nhớ phụ | `O(1)` | `O(1)` |
| Độ dễ đọc | Dễ hiểu theo thao tác lấy từng khách rồi tìm chỗ | Cần hiểu cách trộn hai chuỗi đã sắp xếp, nhưng vòng lặp có quy tắc rõ ràng |
| Dễ bảo trì | Nhiều nhánh cập nhật đầu, cuối và node giữa; dễ sai liên kết | Một quy trình trộn thống nhất, chỉ cập nhật đầu/cuối kết quả |
| Phù hợp ngày đông khách | Không phù hợp do phải tìm lại vị trí cho từng node | Phù hợp vì thời gian tuyến tính và đạt yêu cầu 100.000 khách mỗi quầy dưới 1 giây |

Số đo dưới đây chạy trên Windows với Python 3.12.4; mỗi cặp quầy có `n` số chẵn ở quầy 1 và `n` số lẻ ở quầy 2. Thời gian dựng dữ liệu nằm ngoài khoảng đo. Kết quả có thể dao động giữa các lần chạy.

| n mỗi quầy | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 500 | 8.60 | 0.08 |
| 1.000 | 34.86 | 0.18 |
| 2.000 | 147.24 | 0.33 |

Khi `n` tăng gấp đôi, giải pháp 1 tăng khoảng 4 lần, phù hợp với tăng trưởng bậc hai trên hai hàng xen kẽ. Giải pháp 2 tăng xấp xỉ 2 lần, phù hợp với `O(n+m)`. Chọn giải pháp 2 để đóng quầy trong vận hành vì tốc độ tốt trên dữ liệu lớn, vẫn dùng `O(1)` bộ nhớ phụ và giữ nguyên các node đang được tham chiếu.
