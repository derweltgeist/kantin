from django.contrib import messages
from django.shortcuts import redirect, render

from src.home.views import LOCATIONS


STALLS = [
    {"slug": "warung-bu-sri", "name": "Warung Bu Sri", "location": "gku-2", "icon": "🍛"},
    {"slug": "bakso-pak-eko", "name": "Bakso Pak Eko", "location": "gku-2", "icon": "🍜"},
    {"slug": "kopi-koica", "name": "Kopi Koica", "location": "koica", "icon": "☕"},
    {"slug": "ayam-geprek-tb2", "name": "Ayam Geprek TB 2", "location": "asrama-tb-2", "icon": "🍗"},
    {"slug": "dapur-tb3", "name": "Dapur TB 3", "location": "asrama-tb-3", "icon": "🍱"},
]

# Data contoh. Ganti dengan model database saat sudah tersedia.
MENUS = {
    "warung-bu-sri": [
        {"id": 1, "name": "Nasi Ayam Goreng", "price": 18000, "in_stock": True},
        {"id": 2, "name": "Nasi Telur Balado", "price": 14000, "in_stock": True},
        {"id": 3, "name": "Es Teh Manis", "price": 4000, "in_stock": False},
    ],
    "bakso-pak-eko": [
        {"id": 1, "name": "Bakso Urat", "price": 16000, "in_stock": True},
        {"id": 2, "name": "Mie Ayam Bakso", "price": 17000, "in_stock": True},
    ],
    "kopi-koica": [
        {"id": 1, "name": "Kopi Susu", "price": 15000, "in_stock": True},
        {"id": 2, "name": "Roti Bakar Cokelat", "price": 12000, "in_stock": True},
    ],
    "ayam-geprek-tb2": [
        {"id": 1, "name": "Ayam Geprek", "price": 17000, "in_stock": True},
        {"id": 2, "name": "Tempe Mendoan", "price": 6000, "in_stock": True},
    ],
    "dapur-tb3": [
        {"id": 1, "name": "Nasi Rames", "price": 15000, "in_stock": True},
        {"id": 2, "name": "Soto Ayam", "price": 16000, "in_stock": True},
    ],
}

ORDERS = [
    {
        "id": 101, "stall": "warung-bu-sri", "buyer": "Dina", "time": "11:42",
        "status": "diterima", "paid": True,
        "items": [{"name": "Nasi Ayam Goreng", "price": 18000, "qty": 2}],
    },
    {
        "id": 102, "stall": "warung-bu-sri", "buyer": "Raka", "time": "11:45",
        "status": "diproses", "paid": True,
        "items": [
            {"name": "Nasi Telur Balado", "price": 14000, "qty": 1},
            {"name": "Es Teh Manis", "price": 4000, "qty": 1},
        ],
    },
    {
        "id": 103, "stall": "warung-bu-sri", "buyer": "Salsa", "time": "11:30",
        "status": "siap", "paid": True,
        "items": [{"name": "Nasi Ayam Goreng", "price": 18000, "qty": 1}],
    },
    {
        "id": 104, "stall": "warung-bu-sri", "buyer": "Bima", "time": "10:58",
        "status": "selesai", "paid": True,
        "items": [{"name": "Nasi Telur Balado", "price": 14000, "qty": 1}],
    },
    {
        "id": 105, "stall": "warung-bu-sri", "buyer": "Nisa", "time": "10:40",
        "status": "dibatalkan", "paid": True,
        "items": [{"name": "Es Teh Manis", "price": 4000, "qty": 3}],
    },
    {
        "id": 201, "stall": "bakso-pak-eko", "buyer": "Fajar", "time": "11:50",
        "status": "diterima", "paid": True,
        "items": [{"name": "Bakso Urat", "price": 16000, "qty": 1}],
    },
]

STATUS_LABELS = {
    "diterima": "Diterima",
    "diproses": "Diproses",
    "siap": "Siap",
    "selesai": "Selesai",
    "dibatalkan": "Dibatalkan",
}

# Alur status penjual: diterima -> diproses -> siap -> selesai.
NEXT_STEP = {
    "diterima": ("diproses", "Mulai masak"),
    "diproses": ("siap", "Tandai siap"),
    "siap": ("selesai", "Pesanan diambil"),
}
CANCELLABLE = {"diterima"}
ACTIVE_STATUSES = {"diterima", "diproses", "siap"}
HISTORY_STATUSES = {"selesai", "dibatalkan"}
TABS = ("pesanan", "stok", "riwayat")


def rupiah(amount):
    return "Rp" + f"{amount:,}".replace(",", ".")


def present_order(order):
    items = [
        {**item, "subtotal_display": rupiah(item["price"] * item["qty"])}
        for item in order["items"]
    ]
    total = sum(item["price"] * item["qty"] for item in order["items"])
    next_step = NEXT_STEP.get(order["status"])
    return {
        **order,
        "items": items,
        "total_display": rupiah(total),
        "status_label": STATUS_LABELS[order["status"]],
        "next_label": next_step[1] if next_step else None,
        "can_cancel": order["status"] in CANCELLABLE,
    }


def find_stall(slug):
    return next((stall for stall in STALLS if stall["slug"] == slug), None)


def find_order(stall, raw_id):
    try:
        order_id = int(raw_id)
    except (TypeError, ValueError):
        return None
    return next(
        (o for o in ORDERS if o["id"] == order_id and o["stall"] == stall["slug"]),
        None,
    )


def handle_post(request, stall):
    action = request.POST.get("action")

    if action == "advance":
        order = find_order(stall, request.POST.get("order_id"))
        if order is None or order["status"] not in NEXT_STEP:
            messages.error(request, "Status pesanan tidak bisa diubah.")
        else:
            order["status"] = NEXT_STEP[order["status"]][0]
            note = " Pembeli sudah diberi tahu." if order["status"] == "siap" else ""
            messages.success(
                request,
                f"Pesanan #{order['id']} sekarang {STATUS_LABELS[order['status']].lower()}.{note}",
            )

    elif action == "cancel":
        order = find_order(stall, request.POST.get("order_id"))
        if order is None or order["status"] not in CANCELLABLE:
            messages.error(request, "Pesanan ini sudah tidak bisa dibatalkan.")
        else:
            order["status"] = "dibatalkan"
            messages.success(
                request,
                f"Pesanan #{order['id']} dibatalkan. Dana dikembalikan ke pembeli.",
            )

    elif action == "toggle_stock":
        try:
            menu_id = int(request.POST.get("menu_id"))
        except (TypeError, ValueError):
            menu_id = None
        menu = next((m for m in MENUS[stall["slug"]] if m["id"] == menu_id), None)
        if menu is None:
            messages.error(request, "Menu tidak ditemukan.")
        else:
            menu["in_stock"] = not menu["in_stock"]
            state = "tersedia" if menu["in_stock"] else "habis"
            messages.success(request, f"{menu['name']} ditandai {state}.")

    return redirect(request.get_full_path())


def index(request):
    stall = find_stall(request.GET.get("kedai"))

    if request.method == "POST":
        if stall is None:
            return redirect("store")
        return handle_post(request, stall)

    if stall is None:
        groups = [
            {
                "location": location,
                "stalls": [s for s in STALLS if s["location"] == location["slug"]],
            }
            for location in LOCATIONS
        ]
        return render(
            request,
            "store/index.html",
            {"groups": [g for g in groups if g["stalls"]], "stall": None},
        )

    tab = request.GET.get("tab")
    if tab not in TABS:
        tab = "pesanan"

    own_orders = [o for o in ORDERS if o["stall"] == stall["slug"] and o["paid"]]
    active_orders = sorted(
        (o for o in own_orders if o["status"] in ACTIVE_STATUSES),
        key=lambda o: o["time"],
    )
    history_orders = sorted(
        (o for o in own_orders if o["status"] in HISTORY_STATUSES),
        key=lambda o: o["time"],
        reverse=True,
    )
    menus = [
        {**menu, "price_display": rupiah(menu["price"])}
        for menu in MENUS.get(stall["slug"], [])
    ]

    tabs = [
        {"key": "pesanan", "label": "Pesanan masuk", "count": len(active_orders)},
        {"key": "stok", "label": "Stok menu", "count": sum(1 for m in menus if not m["in_stock"])},
        {"key": "riwayat", "label": "Riwayat", "count": len(history_orders)},
    ]

    location = next(l for l in LOCATIONS if l["slug"] == stall["location"])

    return render(
        request,
        "store/index.html",
        {
            "stall": stall,
            "location": location,
            "tab": tab,
            "tabs": tabs,
            "active_orders": [present_order(o) for o in active_orders],
            "history_orders": [present_order(o) for o in history_orders],
            "menus": menus,
        },
    )
