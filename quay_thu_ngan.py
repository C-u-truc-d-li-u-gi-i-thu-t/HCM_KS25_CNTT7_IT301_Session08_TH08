"""Nghiệp vụ gộp hàng chờ khi đóng quầy thu ngân ở siêu thị Co.opmart.

Khách lấy số thứ tự đến (số nguyên tăng dần) rồi vào quầy 1 hoặc 2; mỗi quầy là danh sách liên kết đơn có head, tail,
khách đứng theo số tăng dần. Đóng quầy 2 thì chuyển khách sang quầy 1, giữ thứ tự theo số.
Không dùng list Python để lưu hàng chờ.
"""
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class Lane:
    """Danh sách liên kết đơn có head, tail."""

    def __init__(self):
        self.head = None
        self.tail = None

    def add_last(self, value):
        """Có sẵn. Thêm value sau tail."""
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def remove_first(self):
        """Có sẵn. Lấy giá trị ở head; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        return value

    def to_text(self):
        """Có sẵn. Chuỗi dạng "101 -> 104 -> None"."""
        parts, current = [], self.head
        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return " -> ".join(parts + ["None"])


class Store:
    """Có sẵn. Hai quầy và số thứ tự sẽ cấp tiếp theo."""

    def __init__(self):
        self.lanes = (Lane(), Lane())
        self.next_number = 101


def make_store():
    """Có sẵn. Siêu thị mẫu: số 101 đến 110 đã vào hai quầy."""
    store = Store()
    for number, lane in [(101, 0), (102, 1), (103, 1), (104, 0), (105, 0), (106, 1), (107, 1), (108, 1), (109, 0), (110, 1)]:
        store.lanes[lane].add_last(number)
    store.next_number = 111
    store.lanes[1].remove_first()                # khách 102 đã được phục vụ trước đó
    return store


def make_big_lanes(n):
    """Có sẵn. Hai quầy giả lập, mỗi quầy n khách: quầy 1 số chẵn, quầy 2 số lẻ."""
    a, b = Lane(), Lane()
    for k in range(n):
        a.add_last(2 * k)
        b.add_last(2 * k + 1)
    return a, b


def lane_index(text):
    """Có sẵn. "1" -> 0, "2" -> 1; sai báo ValueError("Quầy phải là 1 hoặc 2")."""
    text = text.strip()
    if text not in ("1", "2"):
        raise ValueError("Quầy phải là 1 hoặc 2")
    return int(text) - 1


def join(store, lane_text):
    """Cấp số tiếp theo cho khách vào quầy lane_text, trả về số đó."""
    lane_number = lane_index(lane_text)
    number = store.next_number
    store.lanes[lane_number].add_last(number)
    store.next_number += 1
    return number


def serve(store, lane_text):
    """Quầy lane_text phục vụ khách đầu hàng, trả về số; quầy trống báo ValueError("Quầy <k> không có khách")."""
    lane_number = lane_index(lane_text)
    try:
        return store.lanes[lane_number].remove_first()
    except IndexError:
        raise ValueError(f"Quầy {lane_number + 1} không có khách") from None


def merge_v1(a, b):
    """Giải pháp 1. Chuyển mọi node của b sang a để a tăng dần theo số; b thành rỗng; không tạo node mới, không dùng list;
    head, tail của cả hai đúng. Trả về số khách đã chuyển."""
    moved = 0
    # Lấy node đầu quầy b và chèn tuần tự vào đúng vị trí trong a.
    while b.head is not None:
        node = b.head
        b.head = node.next
        if b.head is None:
            b.tail = None
        node.next = None
        moved += 1

        if a.head is None:
            a.head = node
            a.tail = node
        elif node.value < a.head.value:
            node.next = a.head
            a.head = node
        elif node.value >= a.tail.value:
            a.tail.next = node
            a.tail = node
        else:
            previous = a.head
            while previous.next.value < node.value:
                previous = previous.next
            node.next = previous.next
            previous.next = node

    return moved


def merge_v2(a, b):
    """Giải pháp 2: cùng kết quả, cách làm khác, nhanh hơn rõ rệt; hai quầy 100.000 khách mỗi quầy trong 1 giây."""
    moved = 0
    right = b.head
    if right is None:
        return 0
    moved = 0
    left = a.head
    merged_head = None
    merged_tail = None

    # Chọn lần lượt node nhỏ hơn từ hai đầu hàng, không cấp phát node mới.
    while left is not None and right is not None:
        if left.value <= right.value:
            chosen = left
            left = left.next
        else:
            chosen = right
            right = right.next
            moved += 1
        chosen.next = None
        if merged_head is None:
            merged_head = chosen
        else:
            merged_tail.next = chosen
        merged_tail = chosen

    remaining = left if left is not None else right
    if merged_head is None:
        merged_head = remaining
    else:
        merged_tail.next = remaining

    # Đếm node quầy b còn lại để trả chính xác số khách đã chuyển.
    current = right
    while current is not None:
        moved += 1
        current = current.next

    a.head = merged_head
    a.tail = merged_tail if merged_tail is not None else remaining
    while a.tail is not None and a.tail.next is not None:
        a.tail = a.tail.next
    b.head = None
    b.tail = None
    return moved


def benchmark(sizes, number=1):
    """Với từng n: đo (ms) mỗi giải pháp trên một cặp make_big_lanes(n) mới (thời gian tạo không tính). Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    for n in sizes:
        # Chuẩn bị từng cặp ở ngoài khoảng đo để chỉ so sánh thao tác gộp.
        pairs_v1 = [make_big_lanes(n) for _ in range(number)]
        pairs_v2 = [make_big_lanes(n) for _ in range(number)]

        def run_v1():
            for lane_a, lane_b in pairs_v1:
                merge_v1(lane_a, lane_b)

        def run_v2():
            for lane_a, lane_b in pairs_v2:
                merge_v2(lane_a, lane_b)

        first_ms = timeit.timeit(run_v1, number=1) * 1000 / number
        second_ms = timeit.timeit(run_v2, number=1) * 1000 / number
        rows.append((n, first_ms, second_ms))
    return rows
