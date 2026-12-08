# Phân tích lỗi: nút "Bài trước" và "Bài tiếp theo" của trình phát Zing MP3

Danh sách phát là danh sách liên kết đôi (mỗi node có `prev` và `next`); `Player.current` là con trỏ tới node bài đang phát, `None` khi chưa phát bài nào. Mình dựng lại mã cũ nguyên văn, chạy lại kịch bản của đề và đối chiếu: kết quả trùng khớp với phần "Kết quả hiển thị trên Console" của đề.

## 1. `prev_song` của mã cũ dời `current` theo liên kết nào?

Sau `play_first()` thì `current` ở node **ZM001**; sau `next_song()` thì `current` ở node **ZM002**.

`prev_song()` của mã cũ là `self.current = self.current.next` (chép nguyên từ `next_song`), nên dời `current` theo liên kết **`next`**: từ ZM002 sang **ZM003**. Vì vậy dòng thứ ba hiện `Đang phát: ZM003` thay vì `ZM001`.

**Sửa:** đổi dòng đó thành `self.current = self.current.prev` để lùi đúng chiều.

## 2. Lần bấm "Bài trước" thứ hai: vì sao `AttributeError`?

Lúc đó `current` đang ở **ZM003**, là bài cuối nên `ZM003.next` là `None`. Sau lệnh `self.current = self.current.next`, `current` có giá trị **`None`**. Dòng `return "Đang phát: " + self.current.value` truy cập `.value` của `None`, nên báo `AttributeError: 'NoneType' object has no attribute 'value'`.

**Sau lỗi đó trình phát không còn biết bài đang phát là bài nào.** `current` đã bị ghi đè bằng `None`, trong khi chính nó là nơi duy nhất ghi nhớ bài đang phát (node ZM003 vẫn còn trong danh sách, nhưng trình phát không còn con trỏ tới nó). Đây là lý do phải **kiểm tra biên trước khi dời `current`**, không phải sau: dời xong mới phát hiện thì giá trị cũ đã mất, không thể "hoàn lại"; kiểm tra trước thì khi không dời được, `current` giữ nguyên.

## 3. Điều kiện nhận biết biên, chỉ bằng `current`

| Đang ở | Điều kiện | Việc làm |
|---|---|---|
| Bài cuối | `current.next is None` | Không dời; trả `Đã ở bài cuối, không thể chuyển tiếp.` |
| Bài đầu | `current.prev is None` | Không dời; trả `Đã ở bài đầu, không thể lùi.` |

Không cần `head` hay `tail`: nhờ liên kết hai chiều, mỗi node tự cho biết nó có bài đứng trước, đứng sau hay không. (Danh sách một bài thỏa cả hai điều kiện.)

## 4. Trình phát mới mở

Với trình phát mới mở, `current` là **`None`**. `next_song()` của mã cũ báo `AttributeError: 'NoneType' object has no attribute 'next'` ở dòng đầu tiên của hàm, **`self.current = self.current.next`**, vì `None.next` không tồn tại.

**Sửa:** kiểm tra `self.current is None` đầu tiên trong cả `next_song` và `prev_song`, trả về `Chưa phát bài nào.`

## 5. `play_first()` khi danh sách chưa có bài

Mã cũ gán `self.current = self.head` (tức `None` vì danh sách trống), rồi `self.current.value` báo `AttributeError: 'NoneType' object has no attribute 'value'`.

**Sửa:** kiểm tra `self.head is None` trước, trả về `Danh sách phát đang trống.` mà không gán `current`.

## 6. Bản sửa: thứ tự kiểm tra của từng phương thức

| Phương thức | Kiểm tra theo thứ tự | Nếu không dời được | Nếu dời được |
|---|---|---|---|
| `play_first` | `head is None` | `Danh sách phát đang trống.` | `current = head`, trả `Đang phát: <mã>` |
| `next_song` | (1) `current is None`; (2) `current.next is None` | `Chưa phát bài nào.` / `Đã ở bài cuối, không thể chuyển tiếp.` | `current = current.next` |
| `prev_song` | (1) `current is None`; (2) `current.prev is None` | `Chưa phát bài nào.` / `Đã ở bài đầu, không thể lùi.` | `current = current.prev` |

Kiểm tra `current is None` phải đứng **trước** kiểm tra biên, vì `None.next` và `None.prev` đều lỗi.

Kịch bản của đề, chạy bản sửa (đã chạy thật):

| Thao tác | Kết quả | `current` sau thao tác |
|---|---|---|
| `play_first()` | `Đang phát: ZM001` | ZM001 |
| `next_song()` | `Đang phát: ZM002` | ZM002 |
| `prev_song()` | `Đang phát: ZM001` | ZM001 |
| `prev_song()` | `Đã ở bài đầu, không thể lùi.` | ZM001 (giữ nguyên) |
| `next_song()` | `Đang phát: ZM002` | ZM002 |
| `next_song()` | `Đang phát: ZM003` | ZM003 |
| `next_song()` | `Đã ở bài cuối, không thể chuyển tiếp.` | ZM003 (giữ nguyên) |
| `next_song()` | `Đã ở bài cuối, không thể chuyển tiếp.` | ZM003 (giữ nguyên) |
| Trình phát mới: `next_song()` | `Chưa phát bài nào.` | None |
| Trình phát mới: `play_first()` | `Danh sách phát đang trống.` | None |

## 7. Chi phí mỗi lần bấm

- **Danh sách liên kết đôi:** mỗi lần bấm chỉ **1 bước** (đi theo một liên kết `next` hoặc `prev` rồi gán `current`), dù danh sách có 3 bài hay 3.000 bài: **O(1)**. Phần kiểm tra biên cũng chỉ là vài phép so sánh với `None`.
- **Nếu danh sách là liên kết đơn** (chỉ có `next`): nút "Bài tiếp theo" vẫn 1 bước, nhưng nút **"Bài trước" phải tìm node đứng trước `current`**. Node không biết ai đứng trước nó, nên phải duyệt từ `head` cho tới khi gặp node có `next` là `current`. Khi đang ở bài cuối của danh sách 3.000 bài, cần khoảng **2.999 bước**: **O(n)**. Đây là lý do trình phát dùng danh sách liên kết đôi: thêm con trỏ `prev` (tốn thêm một tham chiếu mỗi node) để đổi O(n) thành O(1) cho nút lùi.

## 8. Kiểm tra bằng thực nghiệm

`test_trinh_phat.py` có 5 test: lùi về bài trước đúng chiều; ở bài cuối bấm nhiều lần vẫn giữ nguyên bài đang phát (và sau đó vẫn lùi được); ở bài đầu tương tự, kể cả danh sách một bài; trình phát chưa phát bài nào và danh sách trống; và kịch bản của đề cùng một bài kiểm tra ngẫu nhiên so với mô hình theo chỉ số (độ dài 1 đến 7, 500 thao tác mỗi độ dài) kiểm tra `current` luôn đúng bài và không bao giờ là `None` sau khi đã phát. (Mô hình theo chỉ số chỉ dùng trong test để đối chiếu, không dùng list để lưu bài trong `Player`.)
