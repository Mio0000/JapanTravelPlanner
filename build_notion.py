#!/usr/bin/env python3
"""
Japan Travel Planner — Notion Workspace Builder

Creates 8 databases with properties, relations, and sample data.
Usage: python build_notion.py <parent_page_id>
"""

import requests
import time
import sys
import os

NOTION_TOKEN = os.environ.get("NOTION_TOKEN", "")
NOTION_VERSION = "2022-06-28"
BASE_URL = "https://api.notion.com/v1"

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": NOTION_VERSION,
}

CITY_OPTIONS = [
    {"name": "Tokyo",     "color": "red"},
    {"name": "Kyoto",     "color": "purple"},
    {"name": "Osaka",     "color": "orange"},
    {"name": "Hiroshima", "color": "pink"},
    {"name": "Nara",      "color": "green"},
    {"name": "Hakone",    "color": "blue"},
    {"name": "Nikko",     "color": "brown"},
    {"name": "Kamakura",  "color": "yellow"},
    {"name": "Other",     "color": "gray"},
]


# ── API helpers ────────────────────────────────────────────────────────

def req(method, endpoint, data=None):
    url = f"{BASE_URL}/{endpoint}"
    r = getattr(requests, method)(url, headers=HEADERS, json=data)
    if r.status_code not in (200, 201):
        print(f"\n❌ API Error {r.status_code} on {endpoint}:")
        print(r.text)
        sys.exit(1)
    time.sleep(0.4)  # stay within rate limit
    return r.json()


def create_db(parent_id, emoji, title_text, props):
    print(f"  Creating: {emoji} {title_text}...")
    result = req("post", "databases", {
        "parent": {"type": "page_id", "page_id": parent_id},
        "icon": {"type": "emoji", "emoji": emoji},
        "title": [{"type": "text", "text": {"content": title_text}}],
        "is_inline": False,
        "properties": props,
    })
    return result["id"]


def update_db(db_id, props):
    req("patch", f"databases/{db_id}", {"properties": props})


def add_row(db_id, props):
    return req("post", "pages", {
        "parent": {"database_id": db_id},
        "properties": props,
    })


# ── Property value helpers ─────────────────────────────────────────────

def title(t): return {"title": [{"text": {"content": t}}]}
def txt(t):   return {"rich_text": [{"text": {"content": t}}]}
def num(n):   return {"number": n}
def sel(s):   return {"select": {"name": s}}
def date(d):  return {"date": {"start": d}}
def chk(b):   return {"checkbox": b}


# ── Main builder ───────────────────────────────────────────────────────

def build(parent_page_id):
    print("\n🗾 Building Japan Travel Planner workspace...\n")

    # ── 1. ITINERARY PLANNER ──────────────────────────────────────────
    itinerary_id = create_db(parent_page_id, "📅", "Itinerary Planner", {
        "Day":              {"title": {}},
        "Date":             {"date": {}},
        "Day #":            {"number": {"format": "number"}},
        "City":             {"select": {"options": CITY_OPTIONS}},
        "Theme":            {"rich_text": {}},
        "Morning":          {"rich_text": {}},
        "Afternoon":        {"rich_text": {}},
        "Evening":          {"rich_text": {}},
        "Daily Budget (¥)": {"number": {"format": "yen"}},
        "Daily Spent (¥)":  {"number": {"format": "yen"}},
        "Notes":            {"rich_text": {}},
    })

    # ── 2. SPOTS & ATTRACTIONS ────────────────────────────────────────
    spots_id = create_db(parent_page_id, "📍", "Spots & Attractions", {
        "Name": {"title": {}},
        "Category": {"select": {"options": [
            {"name": "Temple",       "color": "orange"},
            {"name": "Shrine",       "color": "red"},
            {"name": "Castle",       "color": "gray"},
            {"name": "Museum",       "color": "blue"},
            {"name": "Park",         "color": "green"},
            {"name": "Market",       "color": "yellow"},
            {"name": "Viewpoint",    "color": "purple"},
            {"name": "Neighborhood", "color": "pink"},
            {"name": "Theme Park",   "color": "red"},
            {"name": "Onsen",        "color": "blue"},
            {"name": "Day Trip",     "color": "brown"},
            {"name": "Other",        "color": "gray"},
        ]}},
        "City": {"select": {"options": CITY_OPTIONS}},
        "Status": {"select": {"options": [
            {"name": "💭 Want to Visit", "color": "gray"},
            {"name": "📅 Planned",       "color": "blue"},
            {"name": "✅ Visited",       "color": "green"},
            {"name": "⏭️ Skipped",      "color": "red"},
        ]}},
        "Priority": {"select": {"options": [
            {"name": "⭐ Must-do",       "color": "red"},
            {"name": "🌟 High",          "color": "orange"},
            {"name": "💫 Nice to have",  "color": "gray"},
        ]}},
        "Entry Fee (¥)":    {"number": {"format": "yen"}},
        "Opening Hours":    {"rich_text": {}},
        "Booking Required?":{"checkbox": {}},
        "Booked?":          {"checkbox": {}},
        "Tips":             {"rich_text": {}},
        "Google Maps":      {"url": {}},
    })

    # ── 3. ACCOMMODATION TRACKER ──────────────────────────────────────
    accommodation_id = create_db(parent_page_id, "🏨", "Accommodation Tracker", {
        "Name": {"title": {}},
        "Type": {"select": {"options": [
            {"name": "Hotel",         "color": "blue"},
            {"name": "Hostel",        "color": "green"},
            {"name": "Ryokan",        "color": "orange"},
            {"name": "Airbnb",        "color": "red"},
            {"name": "Capsule Hotel", "color": "purple"},
        ]}},
        "City":     {"select": {"options": CITY_OPTIONS}},
        "Check-in": {"date": {}},
        "Check-out":{"date": {}},
        "Nights":              {"number": {"format": "number"}},
        "Price per Night (¥)": {"number": {"format": "yen"}},
        "Total Cost (¥)":      {"number": {"format": "yen"}},
        "Booking Status": {"select": {"options": [
            {"name": "To Book",   "color": "red"},
            {"name": "Booked",    "color": "blue"},
            {"name": "Paid",      "color": "green"},
            {"name": "Cancelled", "color": "gray"},
        ]}},
        "Confirmation #":  {"rich_text": {}},
        "Address":         {"rich_text": {}},
        "Booking Platform":{"select": {"options": [
            {"name": "Booking.com", "color": "blue"},
            {"name": "Agoda",       "color": "red"},
            {"name": "Airbnb",      "color": "pink"},
            {"name": "Direct",      "color": "green"},
            {"name": "Other",       "color": "gray"},
        ]}},
        "Booking Link": {"url": {}},
        "Notes":        {"rich_text": {}},
    })

    # ── 4. BUDGET TRACKER ─────────────────────────────────────────────
    budget_id = create_db(parent_page_id, "💴", "Budget Tracker", {
        "Item": {"title": {}},
        "Category": {"select": {"options": [
            {"name": "🏨 Accommodation",    "color": "blue"},
            {"name": "✈️ Flights",          "color": "purple"},
            {"name": "🚄 Transport",        "color": "orange"},
            {"name": "🍜 Food",             "color": "red"},
            {"name": "🎟️ Activities",       "color": "green"},
            {"name": "🛍️ Shopping",        "color": "pink"},
            {"name": "🏥 Health & Insurance","color": "gray"},
            {"name": "📶 Connectivity",     "color": "yellow"},
            {"name": "💳 Fees",             "color": "brown"},
            {"name": "Other",               "color": "gray"},
        ]}},
        "Amount (¥)":   {"number": {"format": "yen"}},
        "Amount (USD)": {"number": {"format": "dollar"}},
        "Amount (AUD)": {"number": {"format": "dollar"}},
        "Date": {"date": {}},
        "City": {"select": {"options": CITY_OPTIONS}},
        "Payment Method": {"select": {"options": [
            {"name": "Cash",          "color": "green"},
            {"name": "Credit Card",   "color": "blue"},
            {"name": "IC Card",       "color": "orange"},
            {"name": "PayPay",        "color": "red"},
        ]}},
        "Paid?": {"checkbox": {}},
        "Pre-trip or On-trip": {"select": {"options": [
            {"name": "Pre-trip", "color": "purple"},
            {"name": "On-trip",  "color": "blue"},
        ]}},
        "Notes": {"rich_text": {}},
    })

    # ── 5. TRANSPORT PLANNER ──────────────────────────────────────────
    transport_id = create_db(parent_page_id, "🚄", "Transport Planner", {
        "Route": {"title": {}},
        "From":  {"rich_text": {}},
        "To":    {"rich_text": {}},
        "Type":  {"select": {"options": [
            {"name": "Shinkansen",       "color": "blue"},
            {"name": "Local Train",      "color": "green"},
            {"name": "Airport Express",  "color": "purple"},
            {"name": "Bus",              "color": "orange"},
            {"name": "Flight",           "color": "red"},
            {"name": "Taxi / Uber",      "color": "yellow"},
            {"name": "Ferry",            "color": "blue"},
        ]}},
        "Date":             {"date": {}},
        "Departure Time":   {"rich_text": {}},
        "Arrival Time":     {"rich_text": {}},
        "Duration":         {"rich_text": {}},
        "Train / Flight #": {"rich_text": {}},
        "Cost (¥)":         {"number": {"format": "yen"}},
        "JR Pass Covered?": {"checkbox": {}},
        "Booking Required?":{"checkbox": {}},
        "Booked?":          {"checkbox": {}},
        "Notes":            {"rich_text": {}},
    })

    # ── 6. FOOD BUCKET LIST ───────────────────────────────────────────
    food_id = create_db(parent_page_id, "🍜", "Food Bucket List", {
        "Dish / Restaurant": {"title": {}},
        "Type": {"select": {"options": [
            {"name": "Dish",       "color": "orange"},
            {"name": "Restaurant", "color": "blue"},
        ]}},
        "Cuisine": {"select": {"options": [
            {"name": "Ramen",             "color": "red"},
            {"name": "Sushi",             "color": "blue"},
            {"name": "Tempura",           "color": "yellow"},
            {"name": "Yakitori",          "color": "orange"},
            {"name": "Yakiniku",          "color": "brown"},
            {"name": "Okonomiyaki",       "color": "pink"},
            {"name": "Kaiseki",           "color": "purple"},
            {"name": "Takoyaki",          "color": "orange"},
            {"name": "Udon",              "color": "yellow"},
            {"name": "Soba",              "color": "brown"},
            {"name": "Wagyu",             "color": "red"},
            {"name": "Convenience Store", "color": "blue"},
            {"name": "Izakaya",           "color": "green"},
            {"name": "Café",              "color": "gray"},
            {"name": "Dessert",           "color": "pink"},
        ]}},
        "City":                {"select": {"options": CITY_OPTIONS}},
        "Restaurant Name":     {"rich_text": {}},
        "Area / Neighborhood": {"rich_text": {}},
        "Tried?":              {"checkbox": {}},
        "Rating": {"select": {"options": [
            {"name": "⭐",     "color": "gray"},
            {"name": "⭐⭐",   "color": "yellow"},
            {"name": "⭐⭐⭐", "color": "orange"},
            {"name": "⭐⭐⭐⭐","color": "red"},
            {"name": "⭐⭐⭐⭐⭐","color":"purple"},
        ]}},
        "Price Range": {"select": {"options": [
            {"name": "¥",    "color": "green"},
            {"name": "¥¥",   "color": "yellow"},
            {"name": "¥¥¥",  "color": "orange"},
            {"name": "¥¥¥¥", "color": "red"},
        ]}},
        "Reservation Needed?": {"checkbox": {}},
        "Notes":               {"rich_text": {}},
    })

    # ── 7. SHOPPING LIST ──────────────────────────────────────────────
    shopping_id = create_db(parent_page_id, "🛍️", "Shopping List", {
        "Item": {"title": {}},
        "Category": {"select": {"options": [
            {"name": "Cosmetics / Skincare", "color": "pink"},
            {"name": "Electronics",          "color": "blue"},
            {"name": "Fashion",              "color": "purple"},
            {"name": "Food / Snacks",        "color": "orange"},
            {"name": "Souvenirs",            "color": "red"},
            {"name": "Books / Stationery",   "color": "yellow"},
            {"name": "Pharmacy",             "color": "green"},
            {"name": "Other",                "color": "gray"},
        ]}},
        "Shop / Brand":        {"rich_text": {}},
        "City":                {"select": {"options": CITY_OPTIONS}},
        "Estimated Cost (¥)":  {"number": {"format": "yen"}},
        "For": {"select": {"options": [
            {"name": "Me",   "color": "blue"},
            {"name": "Gift", "color": "pink"},
        ]}},
        "Bought?": {"checkbox": {}},
        "Notes":   {"rich_text": {}},
    })

    # ── 8. PACKING LIST ───────────────────────────────────────────────
    packing_id = create_db(parent_page_id, "🧳", "Packing List", {
        "Item": {"title": {}},
        "Category": {"select": {"options": [
            {"name": "📄 Documents",    "color": "blue"},
            {"name": "👔 Clothing",     "color": "purple"},
            {"name": "👟 Footwear",     "color": "brown"},
            {"name": "💊 Health",       "color": "red"},
            {"name": "🔌 Electronics",  "color": "gray"},
            {"name": "🧴 Toiletries",   "color": "green"},
            {"name": "💳 Money & Cards","color": "yellow"},
            {"name": "🎒 Bag & Gear",   "color": "orange"},
            {"name": "Misc",            "color": "gray"},
        ]}},
        "Packed?":        {"checkbox": {}},
        "Japan-specific?":{"checkbox": {}},
        "Notes":          {"rich_text": {}},
    })

    print("\n✅ All 8 databases created!")

    # ── ADD RELATIONS ─────────────────────────────────────────────────
    print("\n🔗 Adding relations between databases...")
    update_db(itinerary_id, {
        "Spots":         {"relation": {"database_id": spots_id,         "type": "dual_property", "dual_property": {}}},
        "Accommodation": {"relation": {"database_id": accommodation_id, "type": "dual_property", "dual_property": {}}},
        "Transport":     {"relation": {"database_id": transport_id,     "type": "dual_property", "dual_property": {}}},
    })
    print("  ✅ Itinerary ↔ Spots, Accommodation, Transport")

    # ── SAMPLE DATA ───────────────────────────────────────────────────
    print("\n📝 Adding sample data...\n")

    # Itinerary (5 rows)
    print("  📅 Itinerary Planner...")
    add_row(itinerary_id, {
        "Day": title("Day 1 — Tokyo Arrival"),
        "Date": date("2025-04-01"), "Day #": num(1), "City": sel("Tokyo"),
        "Theme": txt("Arrival & orientation"),
        "Morning":   txt("Arrive NRT, Narita Express to Shinjuku, check in"),
        "Afternoon": txt("Shinjuku wander, Omoide Yokocho (Memory Lane)"),
        "Evening":   txt("Ramen dinner near hotel, early night"),
        "Daily Budget (¥)": num(15000),
    })
    add_row(itinerary_id, {
        "Day": title("Day 2 — Tokyo East Side"),
        "Date": date("2025-04-02"), "Day #": num(2), "City": sel("Tokyo"),
        "Theme": txt("Traditional Tokyo"),
        "Morning":   txt("Senso-ji Temple & Nakamise Shopping Street"),
        "Afternoon": txt("Akihabara electronics & anime"),
        "Evening":   txt("TeamLab Planets (pre-booked)"),
        "Daily Budget (¥)": num(20000),
    })
    add_row(itinerary_id, {
        "Day": title("Day 3 — Tokyo West Side"),
        "Date": date("2025-04-03"), "Day #": num(3), "City": sel("Tokyo"),
        "Theme": txt("Pop culture & parks"),
        "Morning":   txt("Harajuku takeshita street, Meiji Shrine"),
        "Afternoon": txt("Shibuya crossing & lunch"),
        "Evening":   txt("Shinjuku, Golden Gai for drinks"),
        "Daily Budget (¥)": num(18000),
    })
    add_row(itinerary_id, {
        "Day": title("Day 4 — Hakone Day Trip"),
        "Date": date("2025-04-04"), "Day #": num(4), "City": sel("Hakone"),
        "Theme": txt("Nature, Mt. Fuji views & onsen"),
        "Morning":   txt("Romancecar train to Hakone"),
        "Afternoon": txt("Lake Ashi cruise, Mt. Fuji viewpoint"),
        "Evening":   txt("Onsen ryokan dinner, outdoor bath"),
        "Daily Budget (¥)": num(40000),
    })
    add_row(itinerary_id, {
        "Day": title("Day 5 — Kyoto Arrival"),
        "Date": date("2025-04-05"), "Day #": num(5), "City": sel("Kyoto"),
        "Theme": txt("Temples & first impressions of Kyoto"),
        "Morning":   txt("Shinkansen to Kyoto, hotel check-in"),
        "Afternoon": txt("Fushimi Inari Shrine — hike the torii gates"),
        "Evening":   txt("Nishiki Market, Gion district walk"),
        "Daily Budget (¥)": num(20000),
    })

    # Spots (5 rows)
    print("  📍 Spots & Attractions...")
    add_row(spots_id, {
        "Name": title("Senso-ji Temple"),
        "Category": sel("Temple"), "City": sel("Tokyo"),
        "Status": sel("📅 Planned"), "Priority": sel("⭐ Must-do"),
        "Entry Fee (¥)": num(0),
        "Opening Hours": txt("Always open (main hall 6:00–17:00)"),
        "Tips": txt("Go before 8am to avoid crowds. Beautiful lanterns at night."),
    })
    add_row(spots_id, {
        "Name": title("Fushimi Inari Shrine"),
        "Category": sel("Shrine"), "City": sel("Kyoto"),
        "Status": sel("📅 Planned"), "Priority": sel("⭐ Must-do"),
        "Entry Fee (¥)": num(0),
        "Opening Hours": txt("Open 24 hours"),
        "Tips": txt("Full hike takes 2–3 hours. Go early for fewer crowds and misty atmosphere."),
    })
    add_row(spots_id, {
        "Name": title("TeamLab Planets"),
        "Category": sel("Museum"), "City": sel("Tokyo"),
        "Status": sel("📅 Planned"), "Priority": sel("🌟 High"),
        "Entry Fee (¥)": num(3200),
        "Opening Hours": txt("10:00–21:00, last entry 20:00"),
        "Booking Required?": chk(True),
        "Tips": txt("Book weeks in advance online. Wear shorts or roll up pants — you walk through water."),
    })
    add_row(spots_id, {
        "Name": title("Arashiyama Bamboo Grove"),
        "Category": sel("Park"), "City": sel("Kyoto"),
        "Status": sel("💭 Want to Visit"), "Priority": sel("⭐ Must-do"),
        "Entry Fee (¥)": num(0),
        "Opening Hours": txt("Always open"),
        "Tips": txt("Visit at 7am before tourists arrive. Combine with Tenryu-ji Garden next door."),
    })
    add_row(spots_id, {
        "Name": title("Dotonbori"),
        "Category": sel("Neighborhood"), "City": sel("Osaka"),
        "Status": sel("💭 Want to Visit"), "Priority": sel("⭐ Must-do"),
        "Entry Fee (¥)": num(0),
        "Opening Hours": txt("Always open (shops/restaurants vary)"),
        "Tips": txt("Best at night for neon lights. Street food heaven — takoyaki, okonomiyaki, kushikatsu."),
    })

    # Accommodation (3 rows)
    print("  🏨 Accommodation Tracker...")
    add_row(accommodation_id, {
        "Name": title("Shinjuku Granbell Hotel"),
        "Type": sel("Hotel"), "City": sel("Tokyo"),
        "Check-in": date("2025-04-01"), "Check-out": date("2025-04-04"),
        "Price per Night (¥)": num(18000),
        "Booking Status": sel("Booked"), "Booking Platform": sel("Booking.com"),
        "Notes": txt("Check-in from 15:00. 5 min walk from Shinjuku Station south exit."),
    })
    add_row(accommodation_id, {
        "Name": title("Hakone Kowakien Yunessun"),
        "Type": sel("Ryokan"), "City": sel("Hakone"),
        "Check-in": date("2025-04-04"), "Check-out": date("2025-04-05"),
        "Price per Night (¥)": num(35000),
        "Booking Status": sel("To Book"),
        "Notes": txt("Includes dinner & breakfast. Private onsen rooms available. Book 2 months ahead."),
    })
    add_row(accommodation_id, {
        "Name": title("The Screen Kyoto"),
        "Type": sel("Hotel"), "City": sel("Kyoto"),
        "Check-in": date("2025-04-05"), "Check-out": date("2025-04-09"),
        "Price per Night (¥)": num(22000),
        "Booking Status": sel("To Book"), "Booking Platform": sel("Booking.com"),
        "Notes": txt("Boutique design hotel near Kyoto Imperial Palace. Free bicycle rental."),
    })

    # Budget (5 rows)
    print("  💴 Budget Tracker...")
    add_row(budget_id, {
        "Item": title("Japan Airlines return flights"),
        "Category": sel("✈️ Flights"), "Amount (¥)": num(120000),
        "Payment Method": sel("Credit Card"), "Paid?": chk(True),
        "Pre-trip or On-trip": sel("Pre-trip"),
    })
    add_row(budget_id, {
        "Item": title("JR Pass 14-day"),
        "Category": sel("🚄 Transport"), "Amount (¥)": num(50000),
        "Payment Method": sel("Credit Card"), "Paid?": chk(True),
        "Pre-trip or On-trip": sel("Pre-trip"),
        "Notes": txt("Must buy outside Japan. Exchange voucher at JR ticket office on arrival."),
    })
    add_row(budget_id, {
        "Item": title("TeamLab Planets tickets x2"),
        "Category": sel("🎟️ Activities"), "Amount (¥)": num(6400),
        "Date": date("2025-04-02"), "City": sel("Tokyo"),
        "Payment Method": sel("Credit Card"), "Paid?": chk(True),
        "Pre-trip or On-trip": sel("Pre-trip"),
    })
    add_row(budget_id, {
        "Item": title("Ichiran ramen dinner"),
        "Category": sel("🍜 Food"), "Amount (¥)": num(2000),
        "Date": date("2025-04-01"), "City": sel("Tokyo"),
        "Payment Method": sel("Cash"), "Paid?": chk(False),
        "Pre-trip or On-trip": sel("On-trip"),
    })
    add_row(budget_id, {
        "Item": title("Pocket WiFi rental (15 days)"),
        "Category": sel("📶 Connectivity"), "Amount (¥)": num(10500),
        "Payment Method": sel("Credit Card"), "Paid?": chk(False),
        "Pre-trip or On-trip": sel("Pre-trip"),
        "Notes": txt("~¥700/day. Pick up at NRT arrival lobby."),
    })

    # Transport (3 rows)
    print("  🚄 Transport Planner...")
    add_row(transport_id, {
        "Route": title("NRT Airport → Shinjuku"),
        "From": txt("Narita Airport T1"), "To": txt("Shinjuku Station"),
        "Type": sel("Airport Express"), "Date": date("2025-04-01"),
        "Departure Time": txt("14:30"), "Arrival Time": txt("15:48"),
        "Duration": txt("1h 18m"), "Train / Flight #": txt("N'EX Narita Express"),
        "Cost (¥)": num(3070), "JR Pass Covered?": chk(True),
        "Booking Required?": chk(False), "Booked?": chk(False),
    })
    add_row(transport_id, {
        "Route": title("Tokyo → Kyoto (Shinkansen)"),
        "From": txt("Tokyo Station"), "To": txt("Kyoto Station"),
        "Type": sel("Shinkansen"), "Date": date("2025-04-05"),
        "Departure Time": txt("10:00"), "Arrival Time": txt("12:18"),
        "Duration": txt("2h 18m"), "Train / Flight #": txt("Hikari 511"),
        "Cost (¥)": num(0), "JR Pass Covered?": chk(True),
        "Booking Required?": chk(True), "Booked?": chk(False),
        "Notes": txt("Reserve seats free at JR ticket office (midorimado). Ask for window seat."),
    })
    add_row(transport_id, {
        "Route": title("Kyoto → Osaka"),
        "From": txt("Kyoto Station"), "To": txt("Osaka Umeda"),
        "Type": sel("Local Train"), "Date": date("2025-04-09"),
        "Departure Time": txt("10:00"), "Arrival Time": txt("10:28"),
        "Duration": txt("28m"),
        "Cost (¥)": num(0), "JR Pass Covered?": chk(True),
        "Booking Required?": chk(False), "Booked?": chk(False),
    })

    # Food Bucket List (5 rows)
    print("  🍜 Food Bucket List...")
    add_row(food_id, {
        "Dish / Restaurant": title("Tonkotsu ramen at Ichiran"),
        "Type": sel("Restaurant"), "Cuisine": sel("Ramen"), "City": sel("Tokyo"),
        "Restaurant Name": txt("Ichiran Shinjuku"), "Area / Neighborhood": txt("Shinjuku"),
        "Tried?": chk(False), "Price Range": sel("¥"),
        "Notes": txt("Solo dining booths — perfect for solo travelers. Order by vending machine ticket."),
    })
    add_row(food_id, {
        "Dish / Restaurant": title("Takoyaki at Wanaka"),
        "Type": sel("Restaurant"), "Cuisine": sel("Takoyaki"), "City": sel("Osaka"),
        "Restaurant Name": txt("Wanaka"), "Area / Neighborhood": txt("Dotonbori"),
        "Tried?": chk(False), "Price Range": sel("¥"),
        "Notes": txt("Osaka's signature street food. Octopus balls, bonito flakes, mayo & sauce."),
    })
    add_row(food_id, {
        "Dish / Restaurant": title("Kaiseki dinner"),
        "Type": sel("Restaurant"), "Cuisine": sel("Kaiseki"), "City": sel("Kyoto"),
        "Restaurant Name": txt("Kikunoi Honten"), "Area / Neighborhood": txt("Higashiyama"),
        "Tried?": chk(False), "Price Range": sel("¥¥¥¥"),
        "Reservation Needed?": chk(True),
        "Notes": txt("Traditional multi-course Japanese haute cuisine. Book 2 months ahead via website."),
    })
    add_row(food_id, {
        "Dish / Restaurant": title("7-Eleven egg salad sandwich"),
        "Type": sel("Dish"), "Cuisine": sel("Convenience Store"),
        "Area / Neighborhood": txt("Any 7-Eleven in Japan"),
        "Tried?": chk(False), "Price Range": sel("¥"),
        "Notes": txt("A Japan rite of passage. Genuinely one of the best sandwiches you will eat."),
    })
    add_row(food_id, {
        "Dish / Restaurant": title("A5 Wagyu beef"),
        "Type": sel("Dish"), "Cuisine": sel("Wagyu"), "City": sel("Kyoto"),
        "Area / Neighborhood": txt("Gion"),
        "Tried?": chk(False), "Price Range": sel("¥¥¥"),
        "Notes": txt("Significantly cheaper in Japan than abroad. Gion has several excellent yakiniku spots."),
    })

    # Shopping List (4 rows)
    print("  🛍️ Shopping List...")
    add_row(shopping_id, {
        "Item": title("Shiseido Ultimune serum"),
        "Category": sel("Cosmetics / Skincare"), "Shop / Brand": txt("Matsumoto Kiyoshi"),
        "City": sel("Tokyo"), "Estimated Cost (¥)": num(8000), "For": sel("Me"),
        "Bought?": chk(False),
        "Notes": txt("30–40% cheaper than overseas. Show passport for 10% tax-free discount."),
    })
    add_row(shopping_id, {
        "Item": title("Japanese Kit Kat assortment box"),
        "Category": sel("Food / Snacks"), "Shop / Brand": txt("Don Quijote or any konbini"),
        "Estimated Cost (¥)": num(2000), "For": sel("Gift"),
        "Bought?": chk(False),
        "Notes": txt("Matcha, sake, wasabi, sakura flavors. Perfect omiyage (souvenir gift)."),
    })
    add_row(shopping_id, {
        "Item": title("Muji travel organizer set"),
        "Category": sel("Fashion"), "Shop / Brand": txt("Muji"),
        "Estimated Cost (¥)": num(3000), "For": sel("Me"),
        "Bought?": chk(False),
    })
    add_row(shopping_id, {
        "Item": title("Stationery from Itoya Ginza"),
        "Category": sel("Books / Stationery"), "Shop / Brand": txt("Itoya"),
        "City": sel("Tokyo"), "Estimated Cost (¥)": num(3000), "For": sel("Gift"),
        "Bought?": chk(False),
        "Notes": txt("12-floor stationery paradise in Ginza. Notebooks, washi tape, pens."),
    })

    # Packing List (15 items)
    print("  🧳 Packing List...")
    packing_items = [
        ("Passport (valid 6+ months)",          "📄 Documents",     False, ""),
        ("Travel insurance documents",           "📄 Documents",     False, ""),
        ("JR Pass voucher (exchange before trip)","📄 Documents",    True,  "Exchange at major JR stations on arrival"),
        ("IC Card — Suica or Pasmo",             "💳 Money & Cards", True,  "Works on trains, buses, convenience stores nationwide"),
        ("Yen cash ¥50,000 minimum",             "💳 Money & Cards", True,  "Many small restaurants and shrines are cash-only"),
        ("Credit card (notify bank before trip)","💳 Money & Cards", False, ""),
        ("Pocket WiFi or SIM card",              "🔌 Electronics",   True,  "Collect at airport arrival lobby"),
        ("Power adapter (Type A — same as US)",  "🔌 Electronics",   True,  "Australia/EU plugs need adapter"),
        ("Portable phone charger",               "🔌 Electronics",   False, ""),
        ("Comfortable walking shoes",            "👟 Footwear",      False, "Expect 15,000–25,000 steps/day"),
        ("Slip-on shoes (for temples & ryokan)", "👟 Footwear",      True,  "You remove shoes constantly at temples and traditional restaurants"),
        ("Small towel (for onsen)",              "🧴 Toiletries",    True,  "Some onsen don't provide towels. Bring a small tenugui."),
        ("Sunscreen",                            "🧴 Toiletries",    False, ""),
        ("Travel umbrella",                      "🎒 Bag & Gear",    False, "Or buy a cheap one at a konbini if it rains"),
        ("Medications & prescription copies",   "💊 Health",        False, "Japan has strict customs rules on some medications"),
    ]
    for item_name, category, japan_specific, notes in packing_items:
        row = {
            "Item":             title(item_name),
            "Category":         sel(category),
            "Packed?":          chk(False),
            "Japan-specific?":  chk(japan_specific),
        }
        if notes:
            row["Notes"] = txt(notes)
        add_row(packing_id, row)

    # ── DONE ──────────────────────────────────────────────────────────
    print("\n" + "=" * 55)
    print("🎉  Japan Travel Planner workspace is ready!")
    print("=" * 55)
    print("\nOpen Notion and find these databases:")
    print(f"  📅 Itinerary Planner    → notion.so/{itinerary_id.replace('-','')}")
    print(f"  📍 Spots & Attractions  → notion.so/{spots_id.replace('-','')}")
    print(f"  🏨 Accommodation        → notion.so/{accommodation_id.replace('-','')}")
    print(f"  💴 Budget Tracker       → notion.so/{budget_id.replace('-','')}")
    print(f"  🚄 Transport Planner    → notion.so/{transport_id.replace('-','')}")
    print(f"  🍜 Food Bucket List     → notion.so/{food_id.replace('-','')}")
    print(f"  🛍️  Shopping List        → notion.so/{shopping_id.replace('-','')}")
    print(f"  🧳 Packing List         → notion.so/{packing_id.replace('-','')}")


# ── Entry point ────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not NOTION_TOKEN:
        print("❌ Set NOTION_TOKEN environment variable first.")
        print("   export NOTION_TOKEN=your_token_here")
        sys.exit(1)

    if len(sys.argv) < 2:
        print("Usage: python build_notion.py <parent_page_id>")
        print()
        print("How to get your parent page ID:")
        print("  1. Open Notion and go to the page where you want the workspace")
        print("  2. Click '...' menu → Copy link")
        print("  3. URL: https://www.notion.so/Your-Page-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")
        print("  4. The ID is the last 32 characters of the URL")
        sys.exit(0)

    raw = sys.argv[1].strip().split("?")[0]  # strip query params if URL pasted
    # extract last 32 hex chars
    clean = raw.replace("-", "")[-32:]
    page_id = f"{clean[:8]}-{clean[8:12]}-{clean[12:16]}-{clean[16:20]}-{clean[20:]}"

    build(page_id)
