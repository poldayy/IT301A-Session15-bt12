# Bài 12 · Giới hạn lượt dùng mã khuyến mãi Tết của Xanh SM

Bản triển khai dùng lớp `PromoManager` và sáu bài kiểm thử tự viết vì đề không kèm tệp khởi đầu. Các yêu cầu được xử lý tuần tự. Các phương thức trả kết quả cho bên gọi, chỉ đoạn chạy thử in ra màn hình.

## 1. Đầu vào và đầu ra

| Hàm hoặc phương thức | Đầu vào | Kết quả |
|---|---|---|
| `normalize(value)` | `value: str` | Trả chuỗi đã bỏ khoảng trắng hai đầu và chuyển thành chữ hoa. Ví dụ `" kh001 "` thành `"KH001"`. |
| `__init__()` | Không có đối số ngoài `self` | Khởi tạo dict và set rỗng. Phương thức trả `None`. |
| `add_code(code, max_uses)` | `code: str`, `max_uses: int` | Trả chuỗi `Đã thêm mã XANH50 (2 lượt)` khi thành công. Trùng mã trả `Mã đã tồn tại: XANH50`, giữ nguyên lượt. Mã mới có số lượt dưới 1 trả thông báo như `Số lượt không hợp lệ: 0` và không tạo mã. |
| `use(customer, code)` | Hai chuỗi mã khách và mã khuyến mãi | Thành công trả chuỗi như `Áp dụng XANH50 cho KH001 (còn 1 lượt)`. Cùng khách vẫn có thể dùng mã khác. Ba trường hợp từ chối lần lượt trả thông báo như `Mã không tồn tại: TET2026`, `KH001 đã dùng mã XANH50` hoặc `Mã XANH50 đã hết lượt`. |
| `remaining(code)` | `code: str` | Trả số nguyên dương khi còn lượt, 0 khi hết và -1 nếu mã chưa tồn tại. |

Mọi thao tác đều chuẩn hóa mã trước khi tra cứu. Với 100.000 yêu cầu ở mục 7, mỗi lần gọi vẫn trả một chuỗi. Vòng lặp kiểm thử đếm các chuỗi theo lý do để việc từ chối không thay đổi trạng thái của đối tượng.

## 2. Thiết kế dữ liệu

- `_remaining` là dict ánh xạ mã đã chuẩn hóa tới số lượt còn lại. Ví dụ `{"XANH50": 1}`.
- `_used` là set chứa các cặp đã áp dụng thành công. Ví dụ `{("KH001", "XANH50")}`. Hai cặp cùng khách nhưng khác mã là hai phần tử khác nhau.
- Tuple gồm hai chuỗi có giá trị bất biến và băm được nên dùng được trong set. List có thể thay đổi và không băm được. Dict và set đều dùng bảng băm, cho phép tra cứu trung bình O(1) khi độ dài mã có giới hạn.

Mỗi lần thành công giảm đúng một lượt và thêm đúng một cặp. Số lượt còn lại cộng số cặp đã ghi nhận cho cùng mã luôn bằng hạn mức ban đầu. Mọi nhánh từ chối đều trả về trước khi ghi dữ liệu.

## 3. Chạy tay các lệnh use

Sau ba lệnh thêm mã, XANH50 có 2 lượt. TET2026 bị từ chối do hạn mức bằng 0 nên luôn có kết quả tra cứu -1. Mẫu chỉ in năm kết quả của `use`. Dòng 6 là phép thử bổ sung, không in trong kịch bản mẫu.

Quy ước X = XANH50, T = TET2026, A = KH001, B = KH002 và C = KH003. Các cặp trong bảng đã được chuẩn hóa.

| Lần | Yêu cầu | Kết quả | X còn | T còn | Tập đã dùng |
|---|---|---|---:|---:|---|
| 1 | `use(" kh001 ", "xanh50")` | Thành công | 1 | -1 | {(A, X)} |
| 2 | use(A, X) | Đã dùng | 1 | -1 | {(A, X)} |
| 3 | use(B, X) | Thành công | 0 | -1 | {(A, X), (B, X)} |
| 4 | use(C, X) | Hết lượt | 0 | -1 | {(A, X), (B, X)} |
| 5 | use(C, T) | Mã không tồn tại | 0 | -1 | {(A, X), (B, X)} |
| 6 | use(A, X) | Đã dùng | 0 | -1 | {(A, X), (B, X)} |

## 4. Thứ tự kiểm tra

Kiểm tra mã tồn tại trước để tránh truy cập khóa thiếu. Tiếp theo kiểm tra cặp đã dùng, cuối cùng mới kiểm tra số lượt. Ở dòng 6, KH001 đã dùng XANH50 và XANH50 cũng hết lượt. Theo mục 2.2, kết quả là `KH001 đã dùng mã XANH50`. Nếu kiểm tra số lượt trước, kết quả sẽ là `Mã XANH50 đã hết lượt`. Đổi thứ tự sẽ làm sai thống kê lý do từ chối dù số lượt vẫn bằng 0.

## 5. Chi phí nếu dùng list

Giả sử mỗi mã lưu một list khách theo thứ tự dùng thành công và kiểm tra thành viên từ đầu list trước khi kiểm tra hết lượt. Dùng đúng thứ tự yêu cầu ở mục 7, mỗi lần so một mã khách tính là một phép so sánh.

| Nhóm yêu cầu | Số phép so sánh |
|---|---:|
| 60.000 khách đầu tiên chưa có trong list | 0 + … + 59.999 = 1.799.970.000 |
| 20.000 khách mới khi hết lượt | 20.000 × 60.000 = 1.200.000.000 |
| 20.000 khách đầu tiên quay lại | 1 + … + 20.000 = 200.010.000 |
| **Tổng** | **3.199.980.000** |

Ước tính khoảng 3,2 tỷ phép so sánh. Con số phụ thuộc vào thứ tự khách quay lại. Với n yêu cầu và tối đa u khách đã dùng một mã, chi phí dò list có thể lên đến O(nu), tức O(n²) khi u tăng tỷ lệ với n.

## 6. Kịch bản riêng với ba khách và hai lượt

Khởi tạo đối tượng mới. Khách A thử dùng lại cả trước và sau khi B lấy lượt cuối. C là khách mới khi mã đã hết. Các dự đoán được viết trong `test_ba_khach_hai_luot` trước khi chạy.

| Lệnh | Dự đoán | Thực tế | Lượt còn |
|---|---|---|---:|
| add_code("TET", 2) | Đã thêm mã TET (2 lượt) | Đã thêm mã TET (2 lượt) | 2 |
| use("A", "TET") | Áp dụng TET cho A (còn 1 lượt) | Áp dụng TET cho A (còn 1 lượt) | 1 |
| use("A", "TET") | A đã dùng mã TET | A đã dùng mã TET | 1 |
| use("B", "TET") | Áp dụng TET cho B (còn 0 lượt) | Áp dụng TET cho B (còn 0 lượt) | 0 |
| use("C", "TET") | Mã TET đã hết lượt | Mã TET đã hết lượt | 0 |
| use("A", "TET") | A đã dùng mã TET | A đã dùng mã TET | 0 |

Tập cuối cùng chỉ chứa `("A", "TET")` và `("B", "TET")`. C không bị ghi nhận nhầm.

## 7. Đối chiếu dữ liệu thử

Mỗi dòng bắt đầu với đối tượng mới. Bảng ghi kết quả trọng tâm của từng test. Các thông báo đầy đủ được kiểm tra trong tệp kiểm thử.

| Bẫy | Đầu vào và thao tác | Mong đợi | Thực tế |
|---|---|---|---|
| 3, 4 | Thêm `" xanh50 "` 2 lượt, thêm XANH50 9 lượt, thêm TET với 0 rồi -1 lượt | Trùng mã, XANH50 còn 2. TET bị từ chối cả hai lần, tra được -1 | XANH50 còn 2. TET trả lỗi với 0 và -1, tra được -1 |
| Mã thiếu | A dùng `" tet "`, sau đó thêm TET 1 lượt và thử lại | Mã không tồn tại, tra được -1, sau đó dùng thành công còn 0 | Mã không tồn tại, -1, thành công còn 0 |
| 1, 3 | X có 2 lượt. `" kh001 "` dùng `" x "`, sau đó KH001 dùng X | Thành công rồi báo đã dùng, còn 1 | KH001 đã dùng mã X, còn 1 sau lần thử lại |
| 1 | A dùng X và Y, mỗi mã 1 lượt | Thành công 2 lần, cả hai còn 0 | Thành công 2 lần, còn 0 và 0 |
| 1, 2 | TET có 2 lượt, khách lần lượt A, A, B, C, A | Lượt còn 1, 1, 0, 0, 0. Chỉ A và B được ghi nhận | 1, 1, 0, 0, 0. Tập khách gồm A và B |
| 5 | TET có 60.000 lượt, 100.000 yêu cầu của 80.000 khách | 60.000 thành công, 20.000 đã dùng, 20.000 hết lượt, còn 0, dưới 2 giây | 60.000 thành công, 20.000 đã dùng, 20.000 hết lượt, còn 0, khoảng 0,149 giây |

Test tải tạo khách `KH{i % 80000}` với i từ 0 đến 99.999. Sau 80.000 khách khác nhau, 20.000 khách đầu quay lại. Thời gian đo bằng `perf_counter()` gồm tạo mã khách, gọi phương thức và phân loại thông báo. Kết quả là một lần đo trên máy chạy thử, có thể thay đổi theo máy.

## 8. Độ phức tạp

Gọi c là độ dài mã khuyến mãi, h là độ dài mã khách, s là độ dài chuỗi bất kỳ, m là số mã và p là số cặp đã dùng. Coi số lượt có kích thước cố định. Bảng xét thời gian trung bình, tính khấu hao cho thao tác thêm vào bảng băm. Cột bộ nhớ tạm tính cả chuỗi chuẩn hóa và thông báo tạo ra trong một lần gọi, tách riêng dữ liệu giữ lại lâu dài.

| Hàm | Thời gian | Bộ nhớ tạm | Lý do |
|---|---|---|---|
| `normalize` | O(s) | O(s) | Duyệt và tạo chuỗi khi bỏ khoảng trắng, đổi chữ hoa |
| `__init__` | O(1) | O(1) | Tạo hai cấu trúc rỗng |
| `add_code` | O(c) | O(c) | Chuẩn hóa, băm mã, tra hoặc thêm một khóa và tạo thông báo |
| `use` | O(h + c) | O(h + c) | Chuẩn hóa hai chuỗi, băm cặp, tra cứu và cập nhật số lần cố định |
| `remaining` | O(c) | O(c) | Chuẩn hóa rồi tra dict một lần |

Với độ dài mã giới hạn, mỗi phương thức tốn O(1) thời gian trung bình và O(1) bộ nhớ tạm. Mỗi mã mới thêm một mục dict, mỗi lần dùng thành công thêm một cặp. Tổng bộ nhớ lưu trạng thái là O(m + p) khi mã có độ dài giới hạn, hoặc O(mc + p(h + c)) nếu tính cả độ dài tối đa của chuỗi. Xử lý n yêu cầu tuần tự mất O(n) trung bình với mã có độ dài giới hạn.
