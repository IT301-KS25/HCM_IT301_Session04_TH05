"""Nghiệp vụ lịch sử giao dịch ví ZaloPay của một người dùng.

Mỗi giao dịch là một list: [mã giao dịch, loại "NAP" hoặc "CHI", số tiền (đồng)]. Lịch sử xếp theo thời gian.
Số dư = tổng NAP - tổng CHI. Có hai cách cài: ĐỆ QUY (theo chỉ số, không cắt list) và VÒNG LẶP.
"""
import timeit

RECURSION_SAFE = 500           # lịch sử dài hơn mức này thì không dùng bản đệ quy
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. 411000 -> "411.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Số dư của txs[i:]. Đệ quy theo chỉ số i (không cắt list), không vòng lặp."""
    # trường hợp cơ sở: i đã đi hết list thì không còn giao dịch nào
    if i == len(txs):
        return 0
    tx = txs[i]
    # NAP thì cộng, CHI thì trừ
    if tx[1] == "NAP":
        value = tx[2]
    else:
        value = -tx[2]
    # cộng với số dư của các giao dịch phía sau
    return value + net_rec(txs, i + 1)


def net_loop(txs):
    """Số dư, viết bằng vòng lặp."""
    total = 0
    for tx in txs:
        if tx[1] == "NAP":
            total += tx[2]
        else:
            total -= tx[2]
    return total


def balance(txs):
    """Trả về bộ (số dư, "đệ quy" hoặc "vòng lặp"): dùng net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    if len(txs) <= RECURSION_SAFE:
        return (net_rec(txs), "đệ quy")
    return (net_loop(txs), "vòng lặp")


def largest_spend(txs, i=0):
    """Khoản CHI lớn nhất trong txs[i:] (giao dịch, list) hoặc None; bằng nhau lấy khoản đứng trước.
    Đệ quy theo chỉ số, không vòng lặp, không max()."""
    # trường hợp cơ sở: hết list thì chưa có khoản chi nào
    if i == len(txs):
        return None
    # khoản chi lớn nhất trong phần phía sau
    rest = largest_spend(txs, i + 1)
    tx = txs[i]
    # giao dịch hiện tại là NAP thì bỏ qua
    if tx[1] != "CHI":
        return rest
    # phía sau không có khoản chi nào thì lấy giao dịch này
    if rest is None:
        return tx
    # bằng nhau thì lấy khoản đứng trước, tức là tx
    if tx[2] >= rest[2]:
        return tx
    return rest


def add_tx(txs, kind_text, amount_text):
    """Ghi giao dịch vào cuối lịch sử, mã "ZP" + số thứ tự 3 chữ số; trả về giao dịch. Lỗi (lịch sử giữ nguyên):
    "Loại phải là NAP hoặc CHI", "Số tiền phải là số nguyên dương", "Số dư không đủ: còn <tiền>"."""
    kind = kind_text.strip().upper()
    if kind != "NAP" and kind != "CHI":
        raise ValueError("Loại phải là NAP hoặc CHI")
    amount_text = amount_text.strip()
    # isdecimal() loại được "-5", "1.5" và chuỗi rỗng
    if not amount_text.isdecimal() or int(amount_text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(amount_text)
    current = net_loop(txs)
    # chi đúng bằng số dư thì được, chỉ báo lỗi khi chi nhiều hơn
    if kind == "CHI" and amount > current:
        raise ValueError("Số dư không đủ: còn " + money(current))
    # mã tiếp theo = số giao dịch hiện có + 1, đủ 3 chữ số
    code = "ZP" + str(len(txs) + 1).zfill(3)
    tx = [code, kind, amount]
    txs.append(tx)
    return tx


def benchmark(sizes, number=20):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần net_rec và net_loop (ms).
    Trả về list bộ (n, ms đệ quy, ms vòng lặp)."""
    rows = []
    for n in sizes:
        txs = make_big_txs(n)
        # timeit trả về tổng thời gian của number lần chạy (giây), chia number rồi nhân 1000 ra ms một lần
        rec_ms = timeit.timeit(lambda: net_rec(txs), number=number) / number * 1000
        loop_ms = timeit.timeit(lambda: net_loop(txs), number=number) / number * 1000
        rows.append((n, rec_ms, loop_ms))
    return rows


def recursion_fails(n):
    """True nếu net_rec trên make_big_txs(n) gặp RecursionError, False nếu chạy được."""
    txs = make_big_txs(n)
    try:
        net_rec(txs)
    except RecursionError:
        return True
    return False