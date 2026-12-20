def normalize(value):
    return value.strip().upper()


class PromoManager:
    def __init__(self):
        self._remaining = {}
        self._used = set()

    def add_code(self, code, max_uses):
        code = normalize(code)
        if code in self._remaining:
            return f"Mã đã tồn tại: {code}"
        if max_uses < 1:
            return f"Số lượt không hợp lệ: {max_uses}"

        self._remaining[code] = max_uses
        return f"Đã thêm mã {code} ({max_uses} lượt)"

    def use(self, customer, code):
        customer = normalize(customer)
        code = normalize(code)
        # Tra dict và set trung bình O(1) với mã có độ dài giới hạn.
        if code not in self._remaining:
            return f"Mã không tồn tại: {code}"

        pair = (customer, code)
        if pair in self._used:
            return f"{customer} đã dùng mã {code}"
        if self._remaining[code] == 0:
            return f"Mã {code} đã hết lượt"

        # Chỉ cập nhật hai cấu trúc sau khi mọi kiểm tra đều đạt.
        self._remaining[code] -= 1
        self._used.add(pair)
        return f"Áp dụng {code} cho {customer} (còn {self._remaining[code]} lượt)"

    def remaining(self, code):
        return self._remaining.get(normalize(code), -1)


if __name__ == "__main__":
    manager = PromoManager()
    print(manager.add_code("XANH50", 2))
    print(manager.add_code(" xanh50 ", 5))
    print(manager.add_code("TET2026", 0))
    print(manager.use(" kh001 ", "xanh50"))
    print(manager.use("KH001", "XANH50"))
    print(manager.use("KH002", "XANH50"))
    print(manager.use("KH003", "XANH50"))
    print(manager.use("KH003", "TET2026"))
    print("Còn lại:", manager.remaining("XANH50"), manager.remaining("TET2026"))
