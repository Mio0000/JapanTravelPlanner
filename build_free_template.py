#!/usr/bin/env python3
"""
Japan Travel Planner — Free Template (Card Dashboard Design)
"""

import requests, time, os, sys

TOKEN   = os.environ.get("NOTION_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json",
           "Notion-Version": "2022-06-28"}
DEV_PAGE = "32391c68-c67f-80f8-b5cc-fc35bbd1f826"

def api(method, endpoint, data=None):
    r = getattr(requests, method)(f"https://api.notion.com/v1/{endpoint}",
                                   headers=HEADERS, json=data)
    if r.status_code not in (200, 201):
        print(f"❌ {r.status_code}: {r.text[:300]}"); sys.exit(1)
    time.sleep(0.35)
    return r.json()

def add_blocks(pid, blocks):
    for i in range(0, len(blocks), 95):
        api("patch", f"blocks/{pid}/children", {"children": blocks[i:i+95]})

# ── Block primitives ───────────────────────────────────────────────────

def tx(s, bold=False, color="default", italic=False):
    obj = {"type": "text", "text": {"content": s}}
    ann = {}
    if bold:   ann["bold"]   = True
    if italic: ann["italic"] = True
    if color != "default": ann["color"] = color
    if ann: obj["annotations"] = ann
    return obj

def h1(s):
    return {"object":"block","type":"heading_1","heading_1":{"rich_text":[tx(s)]}}
def h2(s, color="default"):
    return {"object":"block","type":"heading_2","heading_2":{"rich_text":[tx(s)],"color":color}}
def h3(s, color="default"):
    return {"object":"block","type":"heading_3","heading_3":{"rich_text":[tx(s)],"color":color}}
def div():
    return {"object":"block","type":"divider","divider":{}}
def sp():
    return {"object":"block","type":"paragraph","paragraph":{"rich_text":[]}}
def para(items, color="default"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"paragraph","paragraph":{"rich_text":items,"color":color}}
def bullet(items, color="default"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"bulleted_list_item","bulleted_list_item":{"rich_text":items,"color":color}}
def numbered(items):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"numbered_list_item","numbered_list_item":{"rich_text":items}}
def quote(s):
    return {"object":"block","type":"quote","quote":{"rich_text":[tx(s)]}}

def callout(items, emoji="💡", color="blue_background"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"callout",
            "callout":{"rich_text":items,"icon":{"type":"emoji","emoji":emoji},"color":color}}

# ── Column layout ──────────────────────────────────────────────────────

def columns(*cols):
    """cols = list of [block, block, ...] per column"""
    return {
        "object": "block",
        "type":   "column_list",
        "column_list": {
            "children": [
                {"object":"block","type":"column","column":{"children": list(col)}}
                for col in cols
            ]
        }
    }

def card(emoji, title, body, color="gray_background"):
    """A callout styled as a card"""
    return callout([tx(title + "\n", bold=True), tx(body)], emoji=emoji, color=color)

def stat_card(emoji, label, value, color="gray_background"):
    return callout([tx(value + "\n", bold=True), tx(label)], emoji=emoji, color=color)

# ── DB helpers ─────────────────────────────────────────────────────────

CITY_OPTS = [
    {"name":"Tokyo","color":"red"},{"name":"Kyoto","color":"purple"},
    {"name":"Osaka","color":"orange"},{"name":"Hiroshima","color":"pink"},
    {"name":"Nara","color":"green"},{"name":"Hakone","color":"blue"},
    {"name":"Kamakura","color":"yellow"},{"name":"Other","color":"gray"},
]

def create_db(pid, emoji, name, props):
    r = api("post", "databases", {
        "parent":    {"type":"page_id","page_id":pid},
        "icon":      {"type":"emoji","emoji":emoji},
        "title":     [{"type":"text","text":{"content":name}}],
        "is_inline": False,
        "properties": props,
    })
    return r["id"]

def add_row(db_id, props):
    api("post","pages",{"parent":{"database_id":db_id},"properties":props})

def pv_title(s): return {"title":[{"text":{"content":s}}]}
def pv_txt(s):   return {"rich_text":[{"text":{"content":s}}]}
def pv_num(n):   return {"number":n}
def pv_sel(s):   return {"select":{"name":s}}
def pv_date(d):  return {"date":{"start":d}}
def pv_chk(b):   return {"checkbox":b}

# ── Main ───────────────────────────────────────────────────────────────

def build():
    # ── Create root page ───────────────────────────────────────────────
    print("📄 Creating Free Template page...")
    page = api("post","pages",{
        "parent":     {"type":"page_id","page_id":DEV_PAGE},
        "icon":       {"type":"emoji","emoji":"🗾"},
        "cover":      {"type":"external","external":{"url":
            "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=1500"}},
        "properties": {"title":{"title":[{"text":{"content":"🗾 Japan Travel Planner — Free"}}]}},
    })
    pid = page["id"]
    print(f"  ✅ {pid}")

    # ══════════════════════════════════════════════════════════════════
    # SECTION 1 — HERO
    # ══════════════════════════════════════════════════════════════════
    blocks = [
        callout([
            tx("Japan Travel Planner\n", bold=True),
            tx("Your complete trip planning workspace — all in one place.\n"),
            tx("Free Template  ·  8 Databases  ·  Duplicate to get started", italic=True),
        ], emoji="🗾", color="blue_background"),

        sp(),

        # ── 4 stat cards ──────────────────────────────────────────────
        columns(
            [stat_card("🗓️", "Trip Dates",   "Apr 1 – 15, 2025", "yellow_background")],
            [stat_card("💴", "Total Budget", "¥450,000",          "green_background")],
            [stat_card("🏙️", "Cities",       "5 cities",          "purple_background")],
            [stat_card("👥", "Travelers",    "2 people",          "orange_background")],
        ),

        sp(),
        div(),

        # ══════════════════════════════════════════════════════════════
        # SECTION 2 — NAVIGATION CARDS
        # ══════════════════════════════════════════════════════════════
        h2("🗺️   Your Planning Hub"),
        quote("Click any database below to start planning. Everything is connected."),
        sp(),

        # Row 1 — Itinerary / Spots / Accommodation
        columns(
            [card("📅", "Itinerary Planner",
                  "Day-by-day plan with morning, afternoon & evening slots. Linked to spots and accommodation.",
                  "blue_background")],
            [card("📍", "Spots & Attractions",
                  "100-point wishlist organized by city, category, and priority. Mark as Planned → Visited.",
                  "orange_background")],
            [card("🏨", "Accommodation Tracker",
                  "Hotels, ryokans & hostels. Auto-calculates total cost. Track booking status.",
                  "purple_background")],
        ),
        sp(),

        # Row 2 — Budget / Transport / Food
        columns(
            [card("💴", "Budget Tracker",
                  "Log every expense in ¥. Auto-converts to USD & AUD. Filter by category or city.",
                  "green_background")],
            [card("🚄", "Transport Planner",
                  "Every journey from shinkansen to airport bus. JR Pass coverage checkbox included.",
                  "red_background")],
            [card("🍜", "Food Bucket List",
                  "Dishes and restaurants to try. Check them off as you eat your way across Japan.",
                  "yellow_background")],
        ),
        sp(),

        # Row 3 — Shopping / Packing (2 wide + empty)
        columns(
            [card("🛍️", "Shopping List",
                  "Cosmetics, electronics, souvenirs. Track what to buy and estimated costs.",
                  "pink_background")],
            [card("🧳", "Packing List",
                  "Pre-filled Japan-specific checklist. Filter Packed? = Unchecked to see what's left.",
                  "gray_background")],
            [sp()],   # empty 3rd column for visual balance
        ),

        sp(),
        div(),

        # ══════════════════════════════════════════════════════════════
        # SECTION 3 — HOW TO USE
        # ══════════════════════════════════════════════════════════════
        h2("🚀   Get Started in 3 Steps"),
        sp(),

        columns(
            [callout([
                tx("Duplicate This Page\n", bold=True),
                tx("Click "),tx("···",bold=True),tx(" → "),tx("Duplicate",bold=True),
                tx("\nat the top right of this page.\n\n"),
                tx("Your own private copy will appear in your sidebar — ready to edit."),
            ], emoji="1️⃣", color="blue_background")],

            [callout([
                tx("Set Your Trip Dates\n", bold=True),
                tx("Update the "),tx("stat cards above",bold=True),
                tx(" with your actual dates, budget, and traveler count.\n\n"),
                tx("Then set dates in the Itinerary and Accommodation databases."),
            ], emoji="2️⃣", color="green_background")],

            [callout([
                tx("Start Planning!\n", bold=True),
                tx("Open "),tx("Spots & Attractions",bold=True),
                tx(" → mark places as 📅 Planned.\n\n"),
                tx("Drag them into Itinerary days using the relation property. You're set."),
            ], emoji="3️⃣", color="orange_background")],
        ),

        sp(),
        div(),

        # ══════════════════════════════════════════════════════════════
        # SECTION 4 — TIPS
        # ══════════════════════════════════════════════════════════════
        h2("💡   Quick Tips"),
        sp(),

        columns(
            [callout([
                tx("Cash is King\n", bold=True),
                tx("Bring ¥50,000+ in cash. Many restaurants, temples, and small shops are cash-only. "
                   "Use 7-Eleven or Japan Post ATMs for international cards."),
            ], emoji="💴", color="yellow_background")],
            [callout([
                tx("Get a Suica IC Card\n", bold=True),
                tx("Pick one up at the airport on arrival. Works on almost every train, "
                   "bus, and subway nationwide — plus convenience stores."),
            ], emoji="🚇", color="blue_background")],
            [callout([
                tx("Buy JR Pass Before You Fly\n", bold=True),
                tx("The JR Pass CANNOT be purchased inside Japan. "
                   "Order online before departure and exchange the voucher at major JR stations on arrival."),
            ], emoji="🚄", color="red_background")],
        ),

        sp(),

        columns(
            [callout([
                tx("No Tipping — Ever\n", bold=True),
                tx("Tipping is not part of Japanese culture and can even be considered rude. "
                   "Great service is simply the standard."),
            ], emoji="🙅", color="gray_background")],
            [callout([
                tx("Trash Cans Are Rare\n", bold=True),
                tx("Carry a small plastic bag for your rubbish. "
                   "Convenience stores have bins — that's usually your best bet."),
            ], emoji="🗑️", color="gray_background")],
            [callout([
                tx("Slip-On Shoes\n", bold=True),
                tx("You remove shoes constantly — temples, ryokans, some restaurants. "
                   "Bring shoes you can slip on and off without untying."),
            ], emoji="👟", color="gray_background")],
        ),

        sp(),
        div(),

        # ══════════════════════════════════════════════════════════════
        # SECTION 5 — UPGRADE CALLOUT
        # ══════════════════════════════════════════════════════════════
        callout([
            tx("✨  Want the Full Experience?\n", bold=True),
            tx("Upgrade to the "),tx("Full Template ($19)",bold=True),tx(" and get:\n\n"),
            tx("·  📍 64 pre-filled spots across Tokyo, Kyoto, Osaka, Hiroshima & more\n"),
            tx("·  🍜 33 must-eat dishes and restaurants with tips\n"),
            tx("·  📅 3 complete itineraries (7-day, 10-day & 14-day Golden Routes)\n"),
            tx("·  🧳 41-item Japan-specific packing list\n"),
            tx("·  💰 Budget Calculator with auto USD/AUD conversion\n"),
            tx("·  🚨 Emergency & Safety Guide with Japanese phrases\n\n"),
            tx("Everything is pre-researched — just edit dates and go.", italic=True),
        ], emoji="⭐", color="purple_background"),

        sp(),
        div(),

        # ══════════════════════════════════════════════════════════════
        # SECTION 6 — DB LABEL
        # ══════════════════════════════════════════════════════════════
        h2("📂   Databases"),
        para([tx("Your 8 planning databases live below. Scroll down or click the nav cards above to jump in.",
                 italic=True, color="gray")]),
        sp(),
    ]

    add_blocks(pid, blocks)
    print("  ✅ Dashboard blocks added")

    # ══════════════════════════════════════════════════════════════════
    # CREATE DATABASES (appear below the dashboard content)
    # ══════════════════════════════════════════════════════════════════
    print("🗄️  Creating databases...")

    it_id = create_db(pid, "📅", "Itinerary Planner", {
        "Day":   {"title":{}}, "Date":{"date":{}}, "Day #":{"number":{"format":"number"}},
        "City":  {"select":{"options":CITY_OPTS}}, "Theme":{"rich_text":{}},
        "Morning":{"rich_text":{}}, "Afternoon":{"rich_text":{}}, "Evening":{"rich_text":{}},
        "Daily Budget (¥)":{"number":{"format":"yen"}}, "Notes":{"rich_text":{}},
    })
    sp_id = create_db(pid, "📍", "Spots & Attractions", {
        "Name":    {"title":{}},
        "Category":{"select":{"options":[
            {"name":"Temple","color":"orange"},{"name":"Shrine","color":"red"},
            {"name":"Castle","color":"gray"},{"name":"Museum","color":"blue"},
            {"name":"Park","color":"green"},{"name":"Market","color":"yellow"},
            {"name":"Viewpoint","color":"purple"},{"name":"Neighborhood","color":"pink"},
            {"name":"Onsen","color":"blue"},{"name":"Day Trip","color":"brown"},
            {"name":"Other","color":"gray"},
        ]}},
        "City":    {"select":{"options":CITY_OPTS}},
        "Status":  {"select":{"options":[
            {"name":"💭 Want to Visit","color":"gray"},{"name":"📅 Planned","color":"blue"},
            {"name":"✅ Visited","color":"green"},{"name":"⏭️ Skipped","color":"red"},
        ]}},
        "Priority":{"select":{"options":[
            {"name":"⭐ Must-do","color":"red"},{"name":"🌟 High","color":"orange"},
            {"name":"💫 Nice to have","color":"gray"},
        ]}},
        "Entry Fee (¥)":{"number":{"format":"yen"}},
        "Opening Hours":{"rich_text":{}}, "Tips":{"rich_text":{}}, "Google Maps":{"url":{}},
    })
    ac_id = create_db(pid, "🏨", "Accommodation Tracker", {
        "Name":{"title":{}},
        "Type":{"select":{"options":[
            {"name":"Hotel","color":"blue"},{"name":"Hostel","color":"green"},
            {"name":"Ryokan","color":"orange"},{"name":"Capsule Hotel","color":"purple"},
        ]}},
        "City":{"select":{"options":CITY_OPTS}},
        "Check-in":{"date":{}}, "Check-out":{"date":{}},
        "Nights":{"formula":{"expression":'dateBetween(prop("Check-out"), prop("Check-in"), "days")'}},
        "Price per Night (¥)":{"number":{"format":"yen"}},
        "Total Cost (¥)":{"formula":{"expression":'dateBetween(prop("Check-out"), prop("Check-in"), "days") * prop("Price per Night (¥)")'}},
        "Booking Status":{"select":{"options":[
            {"name":"To Book","color":"red"},{"name":"Booked","color":"blue"},
            {"name":"Paid","color":"green"},{"name":"Cancelled","color":"gray"},
        ]}},
        "Confirmation #":{"rich_text":{}}, "Booking Link":{"url":{}}, "Notes":{"rich_text":{}},
    })
    bu_id = create_db(pid, "💴", "Budget Tracker", {
        "Item":{"title":{}},
        "Category":{"select":{"options":[
            {"name":"🏨 Accommodation","color":"blue"},{"name":"✈️ Flights","color":"purple"},
            {"name":"🚄 Transport","color":"orange"},{"name":"🍜 Food","color":"red"},
            {"name":"🎟️ Activities","color":"green"},{"name":"🛍️ Shopping","color":"pink"},
            {"name":"📶 Connectivity","color":"yellow"},{"name":"Other","color":"gray"},
        ]}},
        "Amount (¥)":{"number":{"format":"yen"}},
        "Amount (USD)":{"formula":{"expression":'round(prop("Amount (¥)") / 150 * 100) / 100'}},
        "Amount (AUD)":{"formula":{"expression":'round(prop("Amount (¥)") / 97 * 100) / 100'}},
        "Date":{"date":{}}, "City":{"select":{"options":CITY_OPTS}},
        "Payment Method":{"select":{"options":[
            {"name":"Cash","color":"green"},{"name":"Credit Card","color":"blue"},
            {"name":"IC Card","color":"orange"},
        ]}},
        "Paid?":{"checkbox":{}}, "Notes":{"rich_text":{}},
    })
    tr_id = create_db(pid, "🚄", "Transport Planner", {
        "Route":{"title":{}}, "From":{"rich_text":{}}, "To":{"rich_text":{}},
        "Type":{"select":{"options":[
            {"name":"Shinkansen","color":"blue"},{"name":"Local Train","color":"green"},
            {"name":"Airport Express","color":"purple"},{"name":"Bus","color":"orange"},
            {"name":"Flight","color":"red"},{"name":"Taxi / Uber","color":"yellow"},
        ]}},
        "Date":{"date":{}}, "Departure Time":{"rich_text":{}}, "Arrival Time":{"rich_text":{}},
        "Cost (¥)":{"number":{"format":"yen"}},
        "JR Pass Covered?":{"checkbox":{}}, "Booking Required?":{"checkbox":{}},
        "Booked?":{"checkbox":{}}, "Notes":{"rich_text":{}},
    })
    fo_id = create_db(pid, "🍜", "Food Bucket List", {
        "Dish / Restaurant":{"title":{}},
        "Cuisine":{"select":{"options":[
            {"name":"Ramen","color":"red"},{"name":"Sushi","color":"blue"},
            {"name":"Takoyaki","color":"orange"},{"name":"Okonomiyaki","color":"pink"},
            {"name":"Kaiseki","color":"purple"},{"name":"Wagyu","color":"brown"},
            {"name":"Tempura","color":"yellow"},{"name":"Yakitori","color":"orange"},
            {"name":"Udon","color":"yellow"},{"name":"Soba","color":"brown"},
            {"name":"Convenience Store","color":"gray"},{"name":"Izakaya","color":"green"},
            {"name":"Dessert","color":"pink"},{"name":"Street Food","color":"red"},
        ]}},
        "City":{"select":{"options":CITY_OPTS}},
        "Restaurant Name":{"rich_text":{}}, "Tried?":{"checkbox":{}},
        "Price Range":{"select":{"options":[
            {"name":"¥","color":"green"},{"name":"¥¥","color":"yellow"},
            {"name":"¥¥¥","color":"orange"},{"name":"¥¥¥¥","color":"red"},
        ]}},
        "Reservation Needed?":{"checkbox":{}}, "Notes":{"rich_text":{}},
    })
    sh_id = create_db(pid, "🛍️", "Shopping List", {
        "Item":{"title":{}},
        "Category":{"select":{"options":[
            {"name":"Cosmetics / Skincare","color":"pink"},{"name":"Electronics","color":"blue"},
            {"name":"Fashion","color":"purple"},{"name":"Food / Snacks","color":"orange"},
            {"name":"Souvenirs","color":"red"},{"name":"Books / Stationery","color":"yellow"},
            {"name":"Pharmacy","color":"green"},{"name":"Other","color":"gray"},
        ]}},
        "Shop / Brand":{"rich_text":{}}, "City":{"select":{"options":CITY_OPTS}},
        "Estimated Cost (¥)":{"number":{"format":"yen"}},
        "For":{"select":{"options":[{"name":"Me","color":"blue"},{"name":"Gift","color":"pink"}]}},
        "Bought?":{"checkbox":{}}, "Notes":{"rich_text":{}},
    })
    pa_id = create_db(pid, "🧳", "Packing List", {
        "Item":{"title":{}},
        "Category":{"select":{"options":[
            {"name":"📄 Documents","color":"blue"},{"name":"👔 Clothing","color":"purple"},
            {"name":"👟 Footwear","color":"brown"},{"name":"💊 Health","color":"red"},
            {"name":"🔌 Electronics","color":"gray"},{"name":"🧴 Toiletries","color":"green"},
            {"name":"💳 Money & Cards","color":"yellow"},{"name":"🎒 Bag & Gear","color":"orange"},
            {"name":"Misc","color":"gray"},
        ]}},
        "Packed?":{"checkbox":{}}, "Japan-specific?":{"checkbox":{}}, "Notes":{"rich_text":{}},
    })
    print("  ✅ All 8 databases created")

    # Relations
    api("patch", f"databases/{it_id}", {"properties":{
        "Spots":         {"relation":{"database_id":sp_id,"type":"dual_property","dual_property":{}}},
        "Accommodation": {"relation":{"database_id":ac_id,"type":"dual_property","dual_property":{}}},
        "Transport":     {"relation":{"database_id":tr_id,"type":"dual_property","dual_property":{}}},
    }})
    print("  ✅ Relations added")

    # ── Sample data ────────────────────────────────────────────────────
    print("📝 Adding sample data...")

    # Spots — 5 must-dos
    for name, cat, city, fee, hours, tips in [
        ("Senso-ji Temple",         "Temple",       "Tokyo",  0,    "Always open (6:00–17:00)",  "Go before 8am to avoid crowds."),
        ("Fushimi Inari Shrine",    "Shrine",       "Kyoto",  0,    "Open 24 hours",             "Full hike takes 2–3 hours. Go at dawn."),
        ("Arashiyama Bamboo Grove", "Park",         "Kyoto",  0,    "Always open",               "7am for no crowds. Combine with Tenryu-ji."),
        ("Dotonbori",               "Neighborhood", "Osaka",  0,    "Always open",               "Best at night. Street food paradise."),
        ("TeamLab Planets",         "Museum",       "Tokyo",  3200, "10:00–21:00",               "Book weeks ahead. Wear shorts — you walk through water."),
    ]:
        add_row(sp_id, {"Name":pv_title(name),"Category":pv_sel(cat),"City":pv_sel(city),
                        "Status":pv_sel("💭 Want to Visit"),"Priority":pv_sel("⭐ Must-do"),
                        "Entry Fee (¥)":pv_num(fee),"Opening Hours":pv_txt(hours),"Tips":pv_txt(tips)})

    # Itinerary — 3 sample days
    for num, day, dt, city, theme, morn, aft, eve, budget in [
        (1,"Day 1 — Tokyo Arrival",    "2025-04-01","Tokyo","Arrival & orientation",
         "Arrive NRT, Narita Express to hotel","Shinjuku wander, Omoide Yokocho","Ramen dinner",10000),
        (2,"Day 2 — Tokyo: Asakusa",   "2025-04-02","Tokyo","Old Tokyo & pop culture",
         "Senso-ji Temple (7am!), Nakamise Street","Akihabara exploration","TeamLab Planets",20000),
        (3,"Day 3 — Kyoto Arrival",    "2025-04-03","Kyoto","Ancient capital first look",
         "Shinkansen to Kyoto, check in","Fushimi Inari Shrine (hike the gates)","Gion evening walk",20000),
    ]:
        add_row(it_id, {"Day":pv_title(day),"Date":pv_date(dt),"Day #":pv_num(num),
                        "City":pv_sel(city),"Theme":pv_txt(theme),"Morning":pv_txt(morn),
                        "Afternoon":pv_txt(aft),"Evening":pv_txt(eve),"Daily Budget (¥)":pv_num(budget)})

    # Accommodation — 2 rows
    for name, typ, city, ci, co, ppn, status in [
        ("Shinjuku Granbell Hotel", "Hotel",  "Tokyo", "2025-04-01","2025-04-03", 18000,"Booked"),
        ("The Screen Kyoto",        "Hotel",  "Kyoto", "2025-04-03","2025-04-06", 22000,"To Book"),
    ]:
        add_row(ac_id, {"Name":pv_title(name),"Type":pv_sel(typ),"City":pv_sel(city),
                        "Check-in":pv_date(ci),"Check-out":pv_date(co),
                        "Price per Night (¥)":pv_num(ppn),"Booking Status":pv_sel(status)})

    # Budget — 3 rows
    for item, cat, amt in [
        ("Return flights",    "✈️ Flights",    120000),
        ("JR Pass 14-day",    "🚄 Transport",   50000),
        ("Pocket WiFi rental","📶 Connectivity",10500),
    ]:
        add_row(bu_id, {"Item":pv_title(item),"Category":pv_sel(cat),
                        "Amount (¥)":pv_num(amt),"Paid?":pv_chk(False)})

    # Transport — 2 rows
    add_row(tr_id, {"Route":pv_title("NRT Airport → Shinjuku"),"From":pv_txt("Narita T1"),
                    "To":pv_txt("Shinjuku"),"Type":pv_sel("Airport Express"),
                    "Cost (¥)":pv_num(3070),"JR Pass Covered?":pv_chk(True),"Booked?":pv_chk(False)})
    add_row(tr_id, {"Route":pv_title("Tokyo → Kyoto (Shinkansen)"),"From":pv_txt("Tokyo Station"),
                    "To":pv_txt("Kyoto Station"),"Type":pv_sel("Shinkansen"),
                    "Cost (¥)":pv_num(0),"JR Pass Covered?":pv_chk(True),
                    "Booking Required?":pv_chk(True),"Booked?":pv_chk(False)})

    # Food — 5 rows
    for dish, cuisine, city, rest, price, notes in [
        ("Tonkotsu ramen",          "Ramen",       "Tokyo",     "Ichiran Shinjuku",   "¥",    "Solo booths. Order by ticket machine."),
        ("Takoyaki",                "Takoyaki",    "Osaka",     "Wanaka Dotonbori",   "¥",    "Osaka's signature street food."),
        ("7-Eleven egg salad sandwich","Convenience Store","Tokyo","Any 7-Eleven",    "¥",    "A Japan rite of passage."),
        ("Kaiseki dinner",          "Kaiseki",     "Kyoto",     "Kikunoi Honten",     "¥¥¥¥","Book 2 months ahead."),
        ("A5 Wagyu beef",           "Wagyu",       "Kyoto",     "Gion area",          "¥¥¥", "Significantly cheaper than overseas."),
    ]:
        add_row(fo_id, {"Dish / Restaurant":pv_title(dish),"Cuisine":pv_sel(cuisine),
                        "City":pv_sel(city),"Restaurant Name":pv_txt(rest),
                        "Tried?":pv_chk(False),"Price Range":pv_sel(price),"Notes":pv_txt(notes)})

    # Packing — 10 rows
    for item, cat, jp in [
        ("Passport (valid 6+ months)","📄 Documents",    False),
        ("JR Pass voucher",           "📄 Documents",    True),
        ("IC Card — Suica or Pasmo",  "💳 Money & Cards",True),
        ("Yen cash ¥50,000+",         "💳 Money & Cards",True),
        ("Pocket WiFi or SIM card",   "🔌 Electronics",  True),
        ("Power adapter (Type A)",    "🔌 Electronics",  True),
        ("Comfortable walking shoes", "👟 Footwear",     False),
        ("Slip-on shoes (for temples)","👟 Footwear",    True),
        ("Portable phone charger",    "🔌 Electronics",  False),
        ("Travel insurance documents","📄 Documents",    False),
    ]:
        add_row(pa_id, {"Item":pv_title(item),"Category":pv_sel(cat),
                        "Packed?":pv_chk(False),"Japan-specific?":pv_chk(jp)})

    # Shopping — 3 rows
    for item, cat, shop, cost in [
        ("Japanese Kit Kat assortment","Food / Snacks",       "Don Quijote",       2000),
        ("Shiseido skincare",          "Cosmetics / Skincare","Matsumoto Kiyoshi",  8000),
        ("Muji travel organizer",      "Fashion",             "Muji",               3000),
    ]:
        add_row(sh_id, {"Item":pv_title(item),"Category":pv_sel(cat),
                        "Shop / Brand":pv_txt(shop),"Estimated Cost (¥)":pv_num(cost),
                        "Bought?":pv_chk(False)})

    clean = pid.replace("-","")
    print(f"\n🎉 Free Template ready!")
    print(f"   → notion.so/{clean}")
    return pid


if __name__ == "__main__":
    if not TOKEN:
        print("❌ Set NOTION_TOKEN"); sys.exit(1)
    build()
