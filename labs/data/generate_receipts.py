"""Sinh ảnh phiếu nhập kho (như ảnh scan) và đáp án. Chạy SAU generate.py. Cần: pip install pillow"""
import csv, random, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
R = random.Random(20261215)
FONT = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"  # font có dấu tiếng Việt, đổi đường dẫn nếu không dùng macOS
big, mid, small = (ImageFont.truetype(FONT, s) for s in (30, 20, 18))
money = lambda v: f"{v:,}".replace(",", ".")

products = list(csv.DictReader(next((HERE / "raw/products").glob("*/*.csv")).open()))
by_supplier = {}
for p in products:
    by_supplier.setdefault(p["supplier_id"], []).append(p)
missing = [p for p in products if not p["cost_price"]]  # danh mục thiếu giá vốn, phiếu nhập có

out = HERE / "receipts"
shutil.rmtree(out, ignore_errors=True); out.mkdir()
truth = []
for n in range(1, 13):
    supplier = missing[n - 1]["supplier_id"] if n <= len(missing) else f"NCC{(n - 1) % 8 + 1:02d}"
    lines = R.sample([p for p in by_supplier[supplier] if p["cost_price"]], R.randint(2, 4))
    if n <= len(missing):
        lines.insert(1, missing[n - 1])
    rid, day = f"PN{n:03d}", f"{R.randint(1, 28):02d}/{R.choice([9, 10, 11]):02d}/2026"
    img = Image.new("RGB", (1000, 360 + 44 * len(lines)), "#fbfaf4"); d = ImageDraw.Draw(img)
    d.text((340, 30), "PHIẾU NHẬP KHO", font=big, fill="#222")
    d.text((50, 95), f"Số phiếu: {rid}", font=mid, fill="#222"); d.text((650, 95), f"Ngày nhập: {day}", font=mid, fill="#222")
    d.text((50, 130), f"Nhà cung cấp: {supplier}", font=mid, fill="#222")
    xs = (50, 150, 560, 640, 730, 860)
    for x, t in zip(xs, ("Mã hàng", "Tên hàng", "Size", "SL", "Đơn giá", "Thành tiền")): d.text((x, 185), t, font=small, fill="#222")
    d.line((45, 215, 960, 215), fill="#444", width=2)
    y, total = 226, 0
    for p in lines:
        cost = int(p["cost_price"] or round(int(p["list_price"]) * 0.55, -3)); size, qty = R.choice("SML"), R.randint(1, 8) * 10
        for x, t in zip(xs, (p["product_id"], p["product_name"], size, str(qty), money(cost), money(cost * qty))): d.text((x, y), t, font=small, fill="#1b2a4a")
        truth.append([rid, supplier, p["product_id"], size, qty, cost]); total += cost * qty; y += 44
    printed = total + 1_000_000 if n == 7 else total  # phiếu số 7 cộng sai, như lỗi gõ tay
    d.line((45, y, 960, y), fill="#444", width=2); d.text((640, y + 14), "Tổng cộng:", font=mid, fill="#222"); d.text((800, y + 14), money(printed), font=mid, fill="#222")
    img.rotate(R.uniform(-1.5, 1.5), expand=True, fillcolor="#d9d7d0").save(out / f"{rid}.png", optimize=True)

with (HERE / "truth/receipt_truth.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["receipt_id", "supplier_id", "product_id", "size", "quantity", "unit_cost"]); w.writerows(truth)
print(f"12 phiếu, {len(truth)} dòng hàng. Thiếu giá vốn:", [(p["product_id"]) for p in missing])
