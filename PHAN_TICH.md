# Phân tích và thiết kế giải pháp: Dọn danh sách đơn hàng cuối ngày

## 1. Phân tích Input / Output

| Hàm | Đầu vào | Đầu ra & Tác động | Xử lý biên (Edge Cases) |
| :--- | :--- | :--- | :--- |
| `remove_cancelled(orders)` | `orders`: list các tuple `(mã, trạng thái)` | Số đơn đã xóa (`int`). Sửa trực tiếp trên `orders`. | - Đơn hủy liền nhau: xóa hết, không sót.<br>- Không có đơn hủy: trả `0`, giữ nguyên list.<br>- Toàn bộ hủy / rỗng: trả `len(orders)`, list thành `[]`. |
| `keep_last(orders, k)` | `orders`: list đơn hàng, `k`: `int` | Số đơn cũ đã bỏ (`int`). Sửa trực tiếp trên `orders`. | - `k >= len(orders)`: trả `0`, giữ nguyên list.<br>- `k <= 0`: trả `len(orders)`, list thành `[]`. |
| `cleanup_message(orders, k)` | `orders`: list đơn hàng, `k`: `int` | Chuỗi `"Đã xóa {x} đơn hủy, bỏ {y} đơn cũ, còn {z} đơn."` | Sửa tại chỗ nên biến list gốc bên ngoài vẫn trỏ đúng vùng nhớ cũ (`is` trả về `True`). |

---

## 2. Thiết kế giải pháp

### Chạy tay bản cũ (`for` + `remove`)
Với list 7 đơn `[GF1(DONE), GF2(CANCELLED), GF3(CANCELLED), GF4(DONE), GF5(PENDING), GF6(CANCELLED), GF7(DONE)]`:
- `i = 0` (`GF1`): giữ nguyên.
- `i = 1` (`GF2`): hủy -> gọi `remove(GF2)`. Tìm từ đầu (2 bước) và dịch 5 phần tử sau sang trái (**5 lần dịch**). Lúc này `GF3` dồn lên vị trí `1`.
- `i = 2`: vòng lặp nhảy sang chỉ số `2` (đang là `GF4`) -> **bỏ sót `GF3` ở vị trí `1`**.
- `i = 3` (`GF5`): giữ nguyên.
- `i = 4` (`GF6`): hủy -> gọi `remove(GF6)`. Tìm từ đầu (5 bước) và dịch `GF7` sang trái (**1 lần dịch**).

Tổng cộng tốn **6 lần dịch** và sót mất `GF3`. Với 200.000 đơn, số lần dịch lên tới O(n^2).

### Giải pháp duyệt một lần (2 chỉ số `read` và `write`)
Dùng `write = 0` đánh dấu vị trí sẽ ghi đơn hợp lệ tiếp theo, còn `read` chạy từ `0` đến `n - 1`:
- Nếu `orders[read]` không hủy: gán `orders[write] = orders[read]`, tăng `write += 1`.
- Nếu đã hủy: bỏ qua, giữ nguyên `write`.
- Hết vòng lặp, cắt phần thừa phía sau bằng `del orders[write:]` và trả về `n - write`.

**Chạy tay trên 7 đơn:**
- `read = 0` (`GF1`): ghi `orders[0]`, `write = 1`
- `read = 1, 2` (`GF2, GF3` hủy): bỏ qua, `write = 1`
- `read = 3` (`GF4`): ghi `orders[1]`, `write = 2`
- `read = 4` (`GF5`): ghi `orders[2]`, `write = 3`
- `read = 5` (`GF6` hủy): bỏ qua, `write = 3`
- `read = 6` (`GF7`): ghi `orders[3]`, `write = 4`
- Cắt `del orders[4:]` -> còn `[GF1, GF4, GF5, GF7]`, trả về `7 - 4 = 3`.

### Kiểm tra ghi đè trong `keep_last(orders, k)`
Khi dời `k` đơn cuối (từ vị trí `start = n - k`) lên đầu mảng (`orders[i] = orders[start + i]` với `i` từ `0` đến `k - 1`):
- **Không bị ghi đè** vì `start >= 0`, nên chỉ số ghi `i` luôn nhỏ hơn hoặc bằng chỉ số đọc `start + i`. Các ô từ `0` đến `start - 1` là đơn cũ cần bỏ đi, khi `i` chạy tới vùng `start` thì phần tử ở đó đã được chép lên đầu từ trước.

### Đánh giá cách viết `orders = [o for o in orders if not is_cancelled(o[1])]`
- **Sai yêu cầu sửa tại chỗ.** Phép gán `orders = ...` chỉ tạo một list mới và gán cho biến cục bộ bên trong hàm, còn biến list bên ngoài vẫn giữ nguyên dữ liệu cũ (`orig is orders` sẽ ra `False`).

### Chi phí lệnh cắt đuôi `del orders[write:]`
- Xóa đoạn ở cuối list không làm dồn các phần tử phía sau (vì không còn phần tử nào sau `write`). Python chỉ giải phóng tham chiếu của `c` phần tử bị cắt (`c <= n`) và cập nhật lại độ dài list, tốn O(c) thao tác. Cộng với vòng lặp O(n) trước đó vẫn giữ nguyên độ phức tạp tổng thể là O(n).

---

## 3. Bộ dữ liệu thử

| STT | Trường hợp | Đầu vào | Kết quả mong đợi | Kết quả thực tế |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Đơn hủy liền nhau | `[('GF1','DONE'), ('GF2','CANCELLED'), ('GF3',' cancelled '), ('GF4','DONE')]`, `k=2` | Xóa `2`, bỏ `0`, còn `[('GF1','DONE'), ('GF4','DONE')]` | Đạt |
| 2 | Không có đơn hủy | `[('GF1','DONE'), ('GF2','PENDING')]`, `k=2` | `remove_cancelled` trả về `0`, list giữ nguyên | Đạt |
| 3 | Toàn bộ đều hủy | `[('GF1','Cancelled'), ('GF2','CANCELLED')]`, `k=3` | `remove_cancelled` trả về `2`, list thành `[]` | Đạt |
| 4 | `k >= len(orders)` | `[('GF1','DONE'), ('GF2','DONE')]`, `k=5` | `keep_last` trả về `0`, list giữ nguyên 2 đơn | Đạt |
| 5 | `k <= 0` | `[('GF1','DONE'), ('GF2','DONE')]`, `k=0` và `k=-2` | `keep_last` trả về `2`, list thành `[]` | Đạt |
| 6 | Sửa tại chỗ & 200.000 đơn | `200.000` đơn (1/3 hủy), `k=1000` | `is` trả về `True`; xóa `66667`, bỏ `132333`, còn `1000` đơn, chạy < 1s | Đạt (~0.04s) |

---

## 4. Độ phức tạp thuật toán (Big-O)

| Giải thuật / Hàm | Thời gian | Bộ nhớ phụ |
| :--- | :---: | :---: |
| Bản cũ (`for` + `remove`) | O(n^2) | O(1) |
| `remove_cancelled(orders)` | O(n) | O(1) |
| `keep_last(orders, k)` | O(n) | O(1) |