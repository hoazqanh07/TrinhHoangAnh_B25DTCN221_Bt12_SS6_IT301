"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    total = len(orders)
    write = 0
    # Duyệt 1 lượt O(n) bằng 2 chỉ số read/write để ghi đè đơn hợp lệ lên đầu
    for read in range(total):
        if not is_cancelled(orders[read][1]):
            orders[write] = orders[read]
            write += 1
    # Cắt bỏ phần dư ở đuôi trên chính list gốc, O(1) bộ nhớ phụ
    del orders[write:]
    return total - write


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    total = len(orders)
    if k >= total:
        return 0
    if k <= 0:
        del orders[:]
        return total

    start = total - k
    # Dời k đơn cuối lên đầu mảng theo chiều tăng chỉ số (không ghi đè dữ liệu chưa đọc)
    for i in range(k):
        orders[i] = orders[start + i]
    # Cắt bỏ phần thừa phía sau k đơn đã giữ
    del orders[k:]
    return start


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    removed = remove_cancelled(orders)
    dropped = keep_last(orders, k)
    return f"Đã xóa {removed} đơn hủy, bỏ {dropped} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
    ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])