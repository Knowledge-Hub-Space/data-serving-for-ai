"""Sinh dữ liệu giả cho chuỗi lab: một shop thời trang online hư cấu.

Chạy:  python3 generate.py        (chỉ dùng thư viện chuẩn, seed cố định nên lần nào cũng ra cùng kết quả)

raw/     dữ liệu "nguồn" để upload lên Ceph, có cài sẵn lỗi giống thực tế
day2/    file của ngày hôm sau, dùng cho bài nạp tăng dần
truth/   đáp án để chấm AI. KHÔNG đưa cho model xem
Mọi tên, email, số điện thoại đều là dữ liệu giả.
"""
import csv, json, random, shutil, unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

R = random.Random(20261215)
HERE = Path(__file__).parent
RAW, DAY2, TRUTH = HERE / "raw", HERE / "day2", HERE / "truth"
for d in (RAW, DAY2, TRUTH):
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir()
START, END = datetime(2026, 6, 1), datetime(2026, 12, 14)
LOST_DAY = datetime(2026, 12, 9).date()  # đơn kênh app của ngày này bị rớt khỏi file nguồn


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


# ------------------------------------------------------------------ sản phẩm
# loại: (danh mục, giá từ, giá đến, dịp dùng, mùa, [chất liệu], [câu mô tả của nhà cung cấp])
TYPES = {
    "Áo phao": ("Áo khoác", 590, 990, "giu_am", "dong", ["lông vũ", "bông nhân tạo"], ["Ruột dày, cản gió tốt, mặc thoải mái khi nhiệt độ dưới 15 độ.", "Mũ tháo rời, túi trong lót nỉ, hợp vùng cao."]),
    "Áo len": ("Áo len", 320, 560, "giu_am", "dong", ["len lông cừu", "len acrylic"], ["Sợi dệt dày, cổ cao ôm vừa, mặc trong áo khoác khi trời lạnh.", "Không xù lông, giữ nhiệt tốt buổi tối."]),
    "Áo hoodie": ("Áo khoác", 290, 490, "giu_am", "thu", ["nỉ bông"], ["Lót nỉ bên trong, mũ hai lớp, hợp những ngày se lạnh.", "Form rộng, bo tay dày."]),
    "Áo thun": ("Áo thun", 120, 260, "hang_ngay", "he", ["cotton", "cotton pha spandex"], ["Thấm mồ hôi, mặc mát cả ngày.", "Cổ tròn, co giãn nhẹ, dễ phối."]),
    "Áo sơ mi": ("Áo sơ mi", 280, 480, "cong_so", "quanh_nam", ["cotton", "lụa", "linen"], ["Ít nhăn, phom đứng, mặc đi làm lịch sự.", "Cổ đức, cúc chìm, hợp gặp khách hàng."]),
    "Quần jean": ("Quần jean", 380, 620, "hang_ngay", "quanh_nam", ["denim", "denim co giãn"], ["Ống đứng, lưng cao, bền màu.", "Wash nhẹ, năm túi cổ điển."]),
    "Quần tây": ("Quần tây", 350, 590, "cong_so", "quanh_nam", ["tuyết mưa", "kaki"], ["Ống suông, giữ nếp, mặc văn phòng.", "Cạp chun ẩn, ngồi lâu không cấn."]),
    "Quần short": ("Quần short", 180, 320, "di_bien", "he", ["dù", "linen"], ["Vải nhanh khô, có lưng thun, hợp nơi nhiều nắng và cát.", "Nhẹ, túi có khoá kéo, xuống nước thoải mái."]),
    "Váy maxi": ("Váy đầm", 390, 690, "di_bien", "he", ["voan", "lụa"], ["Hai dây, tà bay, lên hình đẹp dưới nắng.", "Hoạ tiết nhiệt đới, vải mỏng nhẹ, hợp kỳ nghỉ hè."]),
    "Đầm dạ hội": ("Váy đầm", 790, 1490, "tiec", "quanh_nam", ["satin", "ren"], ["Dáng đuôi cá, đính đá tay, nổi bật trong sự kiện buổi tối.", "Trễ vai, tôn dáng, dành cho dịp sang trọng."]),
    "Bộ pyjama": ("Đồ ngủ", 250, 450, "o_nha", "quanh_nam", ["cotton", "lụa"], ["Mềm, rộng rãi, ngủ ngon giấc.", "Quần dài lưng thun, không hằn da."]),
    "Quần legging": ("Đồ thể thao", 220, 390, "the_thao", "quanh_nam", ["nylon pha spandex"], ["Co giãn bốn chiều, không lộ khi squat.", "Thấm hút nhanh, nâng đỡ khi chạy bộ."]),
}
STYLES = ["basic", "dáng rộng", "dáng ôm", "cổ điển", "trẻ trung", "tối giản", "Hàn Quốc", "phối viền", "in hoạ tiết", "trơn"]
COLORS = ["đen", "trắng", "be", "xanh navy", "xám", "nâu", "hồng phấn", "xanh rêu"]
SUPPLIERS = [f"NCC{i:02d}" for i in range(1, 9)]
products, ptruth = [], []
for i in range(120):
    kind = list(TYPES)[i % 12]
    cat, lo, hi, use, season, mats, descs = TYPES[kind]
    mat, style, color = R.choice(mats), STYLES[(i // 12) % 10], R.choice(COLORS)
    sup = R.choice(SUPPLIERS)
    if kind == "Quần jean":
        sup = "NCC04" if i // 12 < 4 else R.choice(["NCC01", "NCC02"])
    if kind == "Áo thun":
        sup = "NCC07" if i // 12 < 3 else R.choice(["NCC03", "NCC05"])
    price = R.randrange(lo, hi, 10) * 1000
    pid = f"P{i + 1:03d}"
    desc = f"{R.choice(descs)} Vải {mat}. Màu {color}."
    if R.random() < 0.25:
        desc = "HÀNG MỚI VỀ!!! " + desc + " <br>LH NCC để biết thêm"  # rác từ nhà cung cấp
    products.append(dict(product_id=pid, product_name=f"{kind} {style} {color}", category=cat, supplier_id=sup,
                         description=desc, list_price=price, cost_price=int(price * R.uniform(0.42, 0.6) // 1000 * 1000),
                         launched_at=(START - timedelta(days=R.randrange(10, 300))).date().isoformat(), kind=kind))
    ptruth.append(dict(product_id=pid, chat_lieu=mat, mua=season, dip_dung=use))
P = {p["product_id"]: p for p in products}
raw_products = []
for n, p in enumerate(products):
    r = {k: v for k, v in p.items() if k != "kind"}
    if n % 9 == 4:
        r["category"] = r["category"].upper()  # danh mục viết hoa lẫn lộn
    if n in (17, 58, 93):
        r["cost_price"] = ""  # thiếu giá vốn
    raw_products.append(r)

# ------------------------------------------------------------------ khách hàng
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Hồ"]
DEM = ["Thị", "Văn", "Minh", "Ngọc", "Thu", "Gia", "Hoài", "Anh"]
TEN = ["An", "Bình", "Chi", "Dung", "Giang", "Hà", "Khoa", "Linh", "Mai", "Nam", "Phương", "Quân", "Trang", "Tú", "Vy", "Yến"]
CITY = [("Hồ Chí Minh", ["Hồ Chí Minh", "TP.HCM", "HCM", "Sài Gòn"], 36), ("Hà Nội", ["Hà Nội", "HN", "Ha Noi"], 28),
        ("Đà Nẵng", ["Đà Nẵng", "Da Nang"], 14), ("Cần Thơ", ["Cần Thơ"], 12), ("Hải Phòng", ["Hải Phòng"], 10)]
customers = []
for i in range(600):
    _, names, _ = R.choices(CITY, [c[2] for c in CITY])[0]
    reg = START - timedelta(days=R.randrange(0, 500)) if R.random() < 0.6 else START + timedelta(days=R.randrange(0, 190))
    customers.append(dict(customer_id=f"C{i + 1:04d}", full_name=f"{R.choice(HO)} {R.choice(DEM)} {R.choice(TEN)}",
                          email=f"khach{i + 1:04d}@example.com", city=R.choice(names),
                          acquisition_source=R.choice(["facebook", "tiktok", "google", "ban_be", "cua_hang"]),
                          registered_at=reg.date().isoformat(), updated_at=reg.strftime("%Y-%m-%d 08:00:00")))
reg_of = {c["customer_id"]: datetime.fromisoformat(c["registered_at"]) for c in customers}
dups = []
for c in R.sample(customers, 30):  # cùng khách, hai phiên bản: khách đổi thành phố
    d = dict(c, city=R.choice(["Đà Nẵng", "Hà Nội", "Cần Thơ"]), updated_at="2026-11-20 09:30:00")
    dups.append(d)
raw_customers = customers + dups
R.shuffle(raw_customers)

# ------------------------------------------------------------------ đơn hàng
taste = {c["customer_id"]: R.sample(list(TYPES), 3) for c in customers}
activity = {c["customer_id"]: min(R.paretovariate(1.3), 6) for c in customers}
by_kind = defaultdict(list)
for p in products:
    by_kind[p["kind"]].append(p["product_id"])
WARM, BEACH = {"Áo phao", "Áo len", "Áo hoodie"}, {"Quần short", "Váy maxi"}


def pick_product(cid, month):
    while True:
        k = R.choice(taste[cid]) if R.random() < 0.65 else R.choice(list(TYPES))
        if k in WARM and month < 9 and R.random() < 0.85:
            continue
        if k in BEACH and month > 9 and R.random() < 0.7:
            continue
        return R.choice(by_kind[k])


orders, items, returns, oid = [], [], [], 0
day = START
while day <= END:
    n = 9 + (day - START).days * 0.022 + (3 if day.weekday() >= 5 else 0) + R.gauss(0, 1.2)
    n *= {(11, 11): 4.0, (12, 12): 3.0}.get((day.month, day.day), 1)
    pool = [c for c in activity if reg_of[c] <= day]
    for _ in range(max(4, round(n))):
        oid += 1
        o = f"DH{oid:05d}"
        cid = R.choices(pool, [activity[c] for c in pool])[0]
        ts = day + timedelta(hours=R.choice([8, 9, 10, 11, 12, 14, 15, 19, 20, 20, 21, 21, 22]), minutes=R.randrange(60), seconds=R.randrange(60))
        ch = R.choices(["app", "web", "store"], [45, 35, 20])[0]
        lines, seen = [], set()
        for ln in range(1, R.choices([1, 2, 3], [58, 30, 12])[0] + 1):
            pid = pick_product(cid, day.month)
            if pid in seen:
                continue
            seen.add(pid)
            lines.append(dict(order_id=o, line_no=ln, product_id=pid, size=R.choice("SMLXL"[:3]) if R.random() < 0.8 else "XL",
                              quantity=R.choices([1, 2], [88, 12])[0], unit_price=P[pid]["list_price"]))
        gross = sum(l["quantity"] * l["unit_price"] for l in lines)
        sale = (day.month, day.day) in ((11, 11), (12, 12))
        disc = int(gross * (0.25 if sale else 0.1) // 1000 * 1000) if sale or R.random() < 0.22 else 0
        recent = (END - day).days < 3
        st = R.choices(["delivered", "cancelled", "shipping"], [35, 8, 57] if recent else [91, 9, 0])[0]
        orders.append(dict(order_id=o, customer_id=cid, order_ts=ts, channel=ch, status=st, discount_amount=disc,
                           shipping_fee=0 if ch == "store" or gross >= 500000 else 30000,
                           payment_method=R.choice(["cod", "momo", "card"]) if ch != "store" else R.choice(["cash", "card"])))
        items += lines
        if st == "delivered":
            for l in lines:
                p = P[l["product_id"]]
                bad_fit = p["supplier_id"] == "NCC04" and p["kind"] == "Quần jean"
                fade = p["supplier_id"] == "NCC07" and p["kind"] == "Áo thun"
                rts = ts + timedelta(days=R.randrange(3, 10))
                if R.random() < (0.38 if bad_fit else 0.2 if fade else 0.05) and rts <= END + timedelta(hours=23):
                    returns.append(dict(return_id=f"TH{len(returns) + 1:04d}", order_id=o, line_no=l["line_no"], product_id=l["product_id"],
                                        returned_at=rts.strftime("%Y-%m-%d %H:%M:%S"),
                                        reason_code=R.choices(["khac", "khong_vua", "doi_y", "loi_san_pham"], [72, 10, 10, 8])[0],
                                        refund_amount=int(l["quantity"] * l["unit_price"] * (1 - disc / gross))))
    day += timedelta(days=1)
O = {o["order_id"]: o for o in orders}


def src_order(o):
    r = dict(o)
    # cửa hàng xuất file từ Excel: ngày kiểu Việt Nam; app và web xuất ISO
    r["order_ts"] = o["order_ts"].strftime("%d/%m/%Y %H:%M" if o["channel"] == "store" else "%Y-%m-%d %H:%M:%S")
    return r


lost = [o for o in orders if o["channel"] == "app" and o["order_ts"].date() == LOST_DAY]
lost_ids = {o["order_id"] for o in lost}
kept = [src_order(o) for o in orders if o["order_id"] not in lost_ids]
raw_orders = kept + R.sample(kept, 28)  # hệ thống nguồn gửi lại, dòng trùng y hệt
R.shuffle(raw_orders)
raw_items = [i for i in items if i["order_id"] not in lost_ids]
for k in R.sample(range(len(raw_items)), 5):
    raw_items[k] = dict(raw_items[k], product_id="P999")  # sản phẩm không tồn tại trong danh mục
orphan = {(i["order_id"], i["line_no"]) for i in raw_items if i["product_id"] == "P999"}
raw_returns = [r for r in returns if r["order_id"] not in lost_ids and (r["order_id"], r["line_no"]) not in orphan]

# ------------------------------------------------------------------ review
OPEN = ["", "", "Shop ơi, ", "Mình ", "Nhận hàng hôm qua, ", "Lần đầu mua ở đây, ", "Mua tặng người nhà, "]
TXT = {
    "chat_size": ["mặc size {s} như mọi khi mà kéo khoá không lên nổi", "form nhỏ hơn bảng size nhiều, phải tăng hai size mới vừa", "ống bó cứng, ngồi xuống không được, {s} mà như size trẻ em",
                  "đặt {s} đúng số đo mà chật bụng, đổi lại mất cả tuần", "đẹp mà bé quá, ai định mua nhớ lấy dư size"],
    "ra_mau": ["giặt lần đầu nước đen thui, lem sang cả áo trắng", "mới hai lần giặt mà bạc như áo cũ", "màu xuống nhanh kinh khủng, giặt tay vẫn phai", "mặc ra mồ hôi là dính màu lên da"],
    "giao_hang": ["đợi mười ngày mới tới, gọi shipper không nghe máy", "hộp móp méo, túi rách, may mà đồ bên trong không sao", "hẹn giao sáng mà tối mịt mới có", "giao nhầm màu, nhắn shop hai hôm mới trả lời"],
    "chat_luong": ["đường chỉ bung ngay nách sau một lần mặc", "vải mỏng hơn hình, nhìn xuyên thấu", "cúc rơi ra khi vừa mở hộp"],
    "hai_long": ["vải mềm, mặc lên đúng như hình", "đóng gói cẩn thận, giao nhanh, sẽ quay lại", "chất ổn trong tầm giá, đứa bạn cũng hỏi chỗ mua", "đường may chắc chắn, mặc cả ngày vẫn thoải mái", "size {s} vừa in, màu đẹp hơn ảnh"],
}
TAIL = ["", "", ".", " nha.", " :(", "!!", ", 1 sao cho chừa"]
reviews, rtruth = [], []
returned = {(r["order_id"], r["line_no"]) for r in returns}
for l in raw_items:
    o = O[l["order_id"]]
    if o["status"] != "delivered" or l["product_id"] == "P999":
        continue
    p = P[l["product_id"]]
    is_ret = (l["order_id"], l["line_no"]) in returned
    if R.random() > (0.75 if is_ret else 0.13):
        continue
    if is_ret and p["supplier_id"] == "NCC04" and p["kind"] == "Quần jean":
        why = R.choices(["chat_size", "chat_luong"], [92, 8])[0]
    elif is_ret and p["supplier_id"] == "NCC07" and p["kind"] == "Áo thun":
        why = R.choices(["ra_mau", "chat_luong"], [90, 10])[0]
    elif is_ret:
        why = R.choice(["giao_hang", "chat_luong", "chat_size"])
    else:
        why = R.choices(["hai_long", "giao_hang", "chat_luong"], [85, 10, 5])[0]
    ts = o["order_ts"] + timedelta(days=R.randrange(3, 12))
    if ts > END + timedelta(hours=23):
        continue
    body = R.choice(OPEN) + R.choice(TXT[why]).format(s=l["size"]) + (R.choice(TAIL[:6] if why != "hai_long" else TAIL[:4]))
    rating = R.choice([4, 5, 5]) if why == "hai_long" else R.choice([1, 2, 2, 3])
    if R.random() < 0.06:
        rating = 5  # khách chê nhưng vẫn bấm 5 sao: điểm số không đáng tin bằng chữ
    if R.random() < 0.15:
        body = "".join(c for c in unicodedata.normalize("NFD", body.replace("đ", "d").replace("Đ", "D")) if unicodedata.category(c) != "Mn")  # gõ không dấu
    rid = f"RV{len(reviews) + 1:04d}"
    reviews.append(dict(review_id=rid, product_id=l["product_id"], order_id=l["order_id"], customer_id=o["customer_id"], rating=rating,
                        review_text=body[0].upper() + body[1:], created_at=ts.strftime("%Y-%m-%d %H:%M:%S")))
    rtruth.append(dict(review_id=rid, ly_do=why))

# ------------------------------------------------------------------ hành vi web/app
NAT = {"áo ấm đi Đà Lạt": "giu_am", "đồ mặc trời lạnh": "giu_am", "đồ đi biển": "di_bien", "váy dự tiệc cưới": "tiec", "đồ công sở nữ thanh lịch": "cong_so",
       "đồ mặc ở nhà cho thoải mái": "o_nha", "quần áo tập gym": "the_thao"}
KEY = ["áo thun", "quần jean", "áo len", "sơ mi", "áo phao", "váy maxi", "áo hoodie", "quần short"]


def keyword_hits(q):  # ô tìm kiếm hiện tại: mọi từ phải nằm trong tên sản phẩm
    return sum(all(w in p["product_name"].lower().split() for w in q.lower().split()) for p in products)


events, sid = [], 0


def ev(ts, s, cid, dev, typ, pid=None, q=None, hits=None, order=None):
    events.append(dict(event_id=f"E{len(events) + 1:05d}", event_ts=ts.strftime("%Y-%m-%dT%H:%M:%S+07:00"), session_id=s, customer_id=cid, platform=dev, event_type=typ,
                       product_id=pid, search={"query": q, "result_count": hits} if q else None, order_id=order))


ilines = defaultdict(list)
for l in items:
    ilines[l["order_id"]].append(l["product_id"])
EV_START = datetime(2026, 11, 1)
for o in orders:
    if o["channel"] == "store" or o["order_ts"] < EV_START:
        continue
    sid += 1
    s, t = f"S{sid:05d}", o["order_ts"] - timedelta(minutes=12)
    for k, pid in enumerate(ilines[o["order_id"]]):
        ev(t + timedelta(minutes=k), s, o["customer_id"], o["channel"], "view_product", pid)
        ev(t + timedelta(minutes=k, seconds=30), s, o["customer_id"], o["channel"], "add_to_cart", pid)
    ev(o["order_ts"], s, o["customer_id"], o["channel"], "purchase", order=o["order_id"])
day = EV_START
while day <= END:
    for _ in range(R.randrange(16, 26)):
        sid += 1
        s, dev = f"S{sid:05d}", R.choice(["app", "app", "web"])
        cid = R.choices(list(activity), list(activity.values()))[0] if R.random() < 0.6 else None
        if cid and reg_of[cid] > day:
            cid = None
        t = day + timedelta(hours=R.randrange(7, 23), minutes=R.randrange(60))
        if R.random() < 0.55:
            q = R.choice(list(NAT)) if R.random() < 0.42 else R.choice(KEY)
            h = keyword_hits(q)
            ev(t, s, cid, dev, "search", q=q, hits=h)
            if h == 0 and R.random() < 0.7:
                continue  # không có kết quả thì phần lớn khách thoát
        for k in range(R.randrange(1, 5)):
            kind = R.choice(taste[cid]) if cid else R.choice(list(TYPES))
            ev(t + timedelta(minutes=1 + k), s, cid, dev, "view_product", R.choice(by_kind[kind]))
            if R.random() < 0.12:
                ev(t + timedelta(minutes=1 + k, seconds=20), s, cid, dev, "add_to_cart", events[-1]["product_id"])
    day += timedelta(days=1)
events.sort(key=lambda e: (e["event_ts"], e["event_id"]))
for n, e in enumerate(events):
    e["event_id"] = f"E{n + 1:05d}"

# ------------------------------------------------------------------ tồn kho
inv = [dict(snapshot_date="2026-12-14", product_id=p["product_id"], size=s, on_hand=0 if R.random() < 0.12 else R.randrange(1, 60)) for p in products for s in ("S", "M", "L", "XL")]

# ------------------------------------------------------------------ chính sách
POL = {
    "doi-tra.txt": """CHÍNH SÁCH ĐỔI TRẢ (áp dụng từ 01/10/2026)
1. Thời hạn: khách được đổi hoặc trả trong 15 ngày kể từ ngày nhận hàng.
2. Điều kiện: còn tem mác, chưa giặt, chưa sửa. Đồ ngủ và đồ thể thao chỉ được đổi size, không hoàn tiền, vì lý do vệ sinh.
3. Phí: shop chịu phí vận chuyển nếu lỗi do shop (giao sai, lỗi sản phẩm). Khách đổi ý thì tự trả phí 30.000 đồng mỗi chiều.
4. Hàng mua trong chương trình giảm từ 25% trở lên chỉ được đổi size, không hoàn tiền.
5. Hoàn tiền trong 5 ngày làm việc kể từ khi kho nhận lại hàng.""",
    "doi-tra-cu-2025.txt": """CHÍNH SÁCH ĐỔI TRẢ (áp dụng tới hết 30/09/2026, ĐÃ HẾT HIỆU LỰC)
1. Thời hạn: khách được đổi trong 7 ngày kể từ ngày nhận hàng. Không hỗ trợ hoàn tiền.
2. Phí đổi hàng: 50.000 đồng mỗi lần.""",
    "giao-hang.txt": """CHÍNH SÁCH GIAO HÀNG
1. Miễn phí giao hàng cho đơn từ 500.000 đồng. Đơn nhỏ hơn: 30.000 đồng toàn quốc.
2. Thời gian dự kiến: nội thành Hồ Chí Minh và Hà Nội 1 đến 2 ngày; tỉnh thành khác 3 đến 5 ngày.
3. Khách được kiểm hàng trước khi thanh toán COD, không được mặc thử.
4. Quá 7 ngày chưa nhận được hàng, khách có quyền huỷ đơn và được tặng mã giảm 50.000 đồng.""",
    "bang-size.txt": """HƯỚNG DẪN CHỌN SIZE
Áo: S cho người 45-52 kg, M 53-60 kg, L 61-68 kg, XL 69-78 kg.
Quần: S vòng eo 64-68 cm, M 69-74 cm, L 75-80 cm, XL 81-88 cm.
Nếu số đo nằm giữa hai size, shop khuyên chọn size lớn hơn. Áo khoác phao nên lấy đúng size vì đã tính chỗ cho lớp áo bên trong.""",
    "thanh-vien.txt": """CHƯƠNG TRÌNH THÀNH VIÊN
1. Bạc: tổng mua từ 2.000.000 đồng trong 12 tháng, giảm 3%. Vàng: từ 5.000.000 đồng, giảm 5%. Kim cương: từ 12.000.000 đồng, giảm 8%.
2. Đơn đã trả hàng không được tính vào tổng mua.
3. Ưu đãi thành viên không cộng dồn với chương trình giảm từ 25% trở lên.""",
    "bao-hanh.txt": """BẢO HÀNH SẢN PHẨM
1. Áo khoác được bảo hành khoá kéo và đường may 6 tháng. Sản phẩm khác: đường may 30 ngày.
2. Không bảo hành phai màu do ngâm thuốc tẩy hoặc giặt nước nóng trên 40 độ.
3. Khách mang sản phẩm tới cửa hàng hoặc gửi về kho; shop trả lời trong 3 ngày làm việc.""",
}
(RAW / "policies").mkdir()
for name, text in POL.items():
    (RAW / "policies" / name).write_text(text + "\n", encoding="utf-8")

# ------------------------------------------------------------------ ngày hôm sau: đơn đổi trạng thái, đơn app bị rớt gửi bù, đơn mới
d2_orders = [src_order(dict(o, status="delivered")) for o in orders if o["status"] == "shipping" and o["order_ts"].date() < END.date()]
d2_orders += [src_order(o) for o in lost]
d2_items = [i for i in items if i["order_id"] in lost_ids]
for _ in range(14):
    oid += 1
    cid = R.choices(list(activity), list(activity.values()))[0]
    pid = pick_product(cid, 12)
    d2_orders.append(src_order(dict(order_id=f"DH{oid:05d}", customer_id=cid, order_ts=datetime(2026, 12, 15, R.randrange(8, 22), R.randrange(60)), channel=R.choice(["app", "web", "store"]),
                                    status="shipping", discount_amount=0, shipping_fee=0 if P[pid]["list_price"] >= 500000 else 30000, payment_method="momo")))
    d2_items.append(dict(order_id=f"DH{oid:05d}", line_no=1, product_id=pid, size="M", quantity=1, unit_price=P[pid]["list_price"]))

D = "dt=2026-12-14"
write_csv(RAW / f"products/{D}/products.csv", raw_products)
write_csv(RAW / f"customers/{D}/customers.csv", raw_customers)
write_csv(RAW / f"orders/{D}/orders.csv", raw_orders)
write_csv(RAW / f"order_items/{D}/order_items.csv", raw_items)
write_csv(RAW / f"returns/{D}/returns.csv", raw_returns)
write_csv(RAW / f"inventory/{D}/inventory.csv", inv)
write_jsonl(RAW / f"reviews/{D}/reviews.jsonl", reviews)
write_jsonl(RAW / f"web_events/{D}/web_events.jsonl", events)
write_csv(DAY2 / "orders/dt=2026-12-15/orders.csv", d2_orders)
write_csv(DAY2 / "order_items/dt=2026-12-15/order_items.csv", d2_items)
write_csv(TRUTH / "review_truth.csv", rtruth)
write_csv(TRUTH / "product_truth.csv", ptruth)
write_csv(TRUTH / "search_truth.csv", [dict(query=q, dip_dung=u) for q, u in NAT.items()])
for f in sorted(HERE.glob("*/**/*")):
    if f.is_file() and f.suffix != ".py":
        n = sum(1 for _ in open(f, encoding="utf-8")) - (f.suffix == ".csv")
        print(f"{f.relative_to(HERE)!s:55} {n:>6} dòng {f.stat().st_size / 1024:>8.0f} KB")
