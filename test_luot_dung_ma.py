from time import perf_counter

from luot_dung_ma import PromoManager


def test_them_ma():
    app = PromoManager()
    assert app.add_code(" xanh50 ", 2) == "Đã thêm mã XANH50 (2 lượt)"
    assert app.add_code("XANH50", 9) == "Mã đã tồn tại: XANH50"
    assert app.remaining(" xanh50 ") == 2
    for n in (0, -1):
        assert app.add_code("TET", n) == f"Số lượt không hợp lệ: {n}"
        assert app.remaining("TET") == -1


def test_ma_khong_ton_tai():
    app = PromoManager()
    assert app.use("A", " tet ") == "Mã không tồn tại: TET"
    assert app.remaining("TET") == -1
    app.add_code("TET", 1)
    assert app.use("A", "TET") == "Áp dụng TET cho A (còn 0 lượt)"


def test_chuan_hoa_va_dung_lai():
    app = PromoManager()
    app.add_code("X", 2)
    assert app.use(" kh001 ", " x ") == "Áp dụng X cho KH001 (còn 1 lượt)"
    assert app.use("KH001", "X") == "KH001 đã dùng mã X"
    assert app.remaining("x") == 1


def test_cung_khach_hai_ma():
    app = PromoManager()
    for code in ("X", "Y"):
        app.add_code(code, 1)
        assert app.use("A", code) == f"Áp dụng {code} cho A (còn 0 lượt)"
        assert app.remaining(code) == 0


def test_ba_khach_hai_luot():
    app = PromoManager()
    assert app.add_code("TET", 2) == "Đã thêm mã TET (2 lượt)"
    expected = [
        ("A", "Áp dụng TET cho A (còn 1 lượt)", 1),
        ("A", "A đã dùng mã TET", 1),
        ("B", "Áp dụng TET cho B (còn 0 lượt)", 0),
        ("C", "Mã TET đã hết lượt", 0),
        ("A", "A đã dùng mã TET", 0),
    ]
    for customer, message, left in expected:
        assert app.use(customer, "TET") == message
        assert app.remaining("TET") == left
    assert app._used == {("A", "TET"), ("B", "TET")}


def test_dot_tet():
    app = PromoManager()
    app.add_code("TET", 60_000)
    accepted = repeated = exhausted = 0
    start = perf_counter()
    for i in range(100_000):
        message = app.use(f"KH{i % 80_000}", "TET")
        if message.startswith("Áp dụng "):
            accepted += 1
        elif message.endswith("đã dùng mã TET"):
            repeated += 1
        elif message == "Mã TET đã hết lượt":
            exhausted += 1
    elapsed = perf_counter() - start
    print(accepted, repeated, exhausted, app.remaining("TET"), elapsed)
    assert (accepted, repeated, exhausted) == (60_000, 20_000, 20_000)
    assert app.remaining("TET") == 0
    assert len(app._used) == 60_000
    assert elapsed < 2
