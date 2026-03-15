#!/usr/bin/env python3
"""
Japan Travel Planner — Template Builder
Creates Template - Basic and Template - Full as siblings of the dev workspace.
Usage: NOTION_TOKEN=... python build_templates.py
"""

import requests, time, os, sys

TOKEN   = os.environ.get("NOTION_TOKEN", "")
VERSION = "2022-06-28"
BASE    = "https://api.notion.com/v1"
HEADERS = {"Authorization": f"Bearer {TOKEN}",
           "Content-Type": "application/json",
           "Notion-Version": VERSION}

DEV_PAGE = "32391c68-c67f-80f8-b5cc-fc35bbd1f826"   # existing dev workspace

# ── Core API ───────────────────────────────────────────────────────────

def api(method, endpoint, data=None):
    r = getattr(requests, method)(f"{BASE}/{endpoint}", headers=HEADERS, json=data)
    if r.status_code not in (200, 201):
        print(f"❌ {r.status_code} {endpoint}: {r.text[:300]}")
        sys.exit(1)
    time.sleep(0.35)
    return r.json()

def add_blocks(page_id, blocks):
    for i in range(0, len(blocks), 95):
        api("patch", f"blocks/{page_id}/children", {"children": blocks[i:i+95]})

# ── Block builders ─────────────────────────────────────────────────────

def tx(s, bold=False, color="default", italic=False, code=False):
    obj = {"type": "text", "text": {"content": s}}
    ann = {}
    if bold:   ann["bold"]   = True
    if italic: ann["italic"] = True
    if code:   ann["code"]   = True
    if color != "default": ann["color"] = color
    if ann: obj["annotations"] = ann
    return obj

def h1(s):  return {"object":"block","type":"heading_1","heading_1":{"rich_text":[tx(s)]}}
def h2(s):  return {"object":"block","type":"heading_2","heading_2":{"rich_text":[tx(s)]}}
def h3(s):  return {"object":"block","type":"heading_3","heading_3":{"rich_text":[tx(s)]}}
def div():  return {"object":"block","type":"divider","divider":{}}
def sp():   return {"object":"block","type":"paragraph","paragraph":{"rich_text":[]}}

def para(items, color="default"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"paragraph","paragraph":{"rich_text":items,"color":color}}

def callout(items, emoji="💡", color="blue_background"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"callout",
            "callout":{"rich_text":items,"icon":{"type":"emoji","emoji":emoji},"color":color}}

def bullet(items, color="default"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"bulleted_list_item",
            "bulleted_list_item":{"rich_text":items,"color":color}}

def numbered(items, color="default"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"numbered_list_item",
            "numbered_list_item":{"rich_text":items,"color":color}}

def quote(s): return {"object":"block","type":"quote","quote":{"rich_text":[tx(s)]}}

# ── Property value builders ────────────────────────────────────────────

def pv_title(s): return {"title":[{"text":{"content":s}}]}
def pv_txt(s):   return {"rich_text":[{"text":{"content":s}}]}
def pv_num(n):   return {"number":n}
def pv_sel(s):   return {"select":{"name":s}}
def pv_date(d):  return {"date":{"start":d}}
def pv_chk(b):   return {"checkbox":b}

# ── Shared DB schemas ──────────────────────────────────────────────────

CITY_OPTS = [
    {"name":"Tokyo","color":"red"},{"name":"Kyoto","color":"purple"},
    {"name":"Osaka","color":"orange"},{"name":"Hiroshima","color":"pink"},
    {"name":"Nara","color":"green"},{"name":"Hakone","color":"blue"},
    {"name":"Kamakura","color":"yellow"},{"name":"Nikko","color":"brown"},
    {"name":"Kanazawa","color":"gray"},{"name":"Other","color":"gray"},
]

def schema_itinerary():
    return {
        "Day":              {"title":{}},
        "Date":             {"date":{}},
        "Day #":            {"number":{"format":"number"}},
        "City":             {"select":{"options":CITY_OPTS}},
        "Theme":            {"rich_text":{}},
        "Morning":          {"rich_text":{}},
        "Afternoon":        {"rich_text":{}},
        "Evening":          {"rich_text":{}},
        "Daily Budget (¥)": {"number":{"format":"yen"}},
        "Notes":            {"rich_text":{}},
    }

def schema_spots():
    return {
        "Name":    {"title":{}},
        "Category":{"select":{"options":[
            {"name":"Temple","color":"orange"},{"name":"Shrine","color":"red"},
            {"name":"Castle","color":"gray"},{"name":"Museum","color":"blue"},
            {"name":"Park","color":"green"},{"name":"Market","color":"yellow"},
            {"name":"Viewpoint","color":"purple"},{"name":"Neighborhood","color":"pink"},
            {"name":"Onsen","color":"blue"},{"name":"Day Trip","color":"brown"},
            {"name":"Theme Park","color":"red"},{"name":"Other","color":"gray"},
        ]}},
        "City":    {"select":{"options":CITY_OPTS}},
        "Status":  {"select":{"options":[
            {"name":"💭 Want to Visit","color":"gray"},{"name":"📅 Planned","color":"blue"},
            {"name":"✅ Visited","color":"green"},{"name":"⏭️ Skipped","color":"red"},
        ]}},
        "Priority":{"select":{"options":[
            {"name":"⭐ Must-do","color":"red"},
            {"name":"🌟 High","color":"orange"},
            {"name":"💫 Nice to have","color":"gray"},
        ]}},
        "Entry Fee (¥)":    {"number":{"format":"yen"}},
        "Opening Hours":    {"rich_text":{}},
        "Booking Required?":{"checkbox":{}},
        "Tips":             {"rich_text":{}},
        "Google Maps":      {"url":{}},
    }

def schema_accommodation():
    return {
        "Name":  {"title":{}},
        "Type":  {"select":{"options":[
            {"name":"Hotel","color":"blue"},{"name":"Hostel","color":"green"},
            {"name":"Ryokan","color":"orange"},{"name":"Airbnb","color":"red"},
            {"name":"Capsule Hotel","color":"purple"},
        ]}},
        "City":              {"select":{"options":CITY_OPTS}},
        "Check-in":          {"date":{}},
        "Check-out":         {"date":{}},
        "Nights":            {"formula":{"expression":'dateBetween(prop("Check-out"), prop("Check-in"), "days")'}},
        "Price per Night (¥)":{"number":{"format":"yen"}},
        "Total Cost (¥)":    {"formula":{"expression":'dateBetween(prop("Check-out"), prop("Check-in"), "days") * prop("Price per Night (¥)")'}},
        "Booking Status":    {"select":{"options":[
            {"name":"To Book","color":"red"},{"name":"Booked","color":"blue"},
            {"name":"Paid","color":"green"},{"name":"Cancelled","color":"gray"},
        ]}},
        "Confirmation #":    {"rich_text":{}},
        "Booking Link":      {"url":{}},
        "Notes":             {"rich_text":{}},
    }

def schema_budget():
    return {
        "Item":     {"title":{}},
        "Category": {"select":{"options":[
            {"name":"🏨 Accommodation","color":"blue"},{"name":"✈️ Flights","color":"purple"},
            {"name":"🚄 Transport","color":"orange"},{"name":"🍜 Food","color":"red"},
            {"name":"🎟️ Activities","color":"green"},{"name":"🛍️ Shopping","color":"pink"},
            {"name":"📶 Connectivity","color":"yellow"},{"name":"💳 Fees","color":"brown"},
            {"name":"Other","color":"gray"},
        ]}},
        "Amount (¥)":   {"number":{"format":"yen"}},
        "Amount (USD)": {"formula":{"expression":'round(prop("Amount (¥)") / 150 * 100) / 100'}},
        "Amount (AUD)": {"formula":{"expression":'round(prop("Amount (¥)") / 97 * 100) / 100'}},
        "Date":         {"date":{}},
        "City":         {"select":{"options":CITY_OPTS}},
        "Payment Method":{"select":{"options":[
            {"name":"Cash","color":"green"},{"name":"Credit Card","color":"blue"},
            {"name":"IC Card","color":"orange"},{"name":"PayPay","color":"red"},
        ]}},
        "Paid?":        {"checkbox":{}},
        "Notes":        {"rich_text":{}},
    }

def schema_transport():
    return {
        "Route":            {"title":{}},
        "From":             {"rich_text":{}},
        "To":               {"rich_text":{}},
        "Type":             {"select":{"options":[
            {"name":"Shinkansen","color":"blue"},{"name":"Local Train","color":"green"},
            {"name":"Airport Express","color":"purple"},{"name":"Bus","color":"orange"},
            {"name":"Flight","color":"red"},{"name":"Taxi / Uber","color":"yellow"},
            {"name":"Ferry","color":"blue"},
        ]}},
        "Date":             {"date":{}},
        "Departure Time":   {"rich_text":{}},
        "Arrival Time":     {"rich_text":{}},
        "Duration":         {"rich_text":{}},
        "Cost (¥)":         {"number":{"format":"yen"}},
        "JR Pass Covered?": {"checkbox":{}},
        "Booking Required?":{"checkbox":{}},
        "Booked?":          {"checkbox":{}},
        "Notes":            {"rich_text":{}},
    }

def schema_food():
    return {
        "Dish / Restaurant": {"title":{}},
        "Type":    {"select":{"options":[{"name":"Dish","color":"orange"},{"name":"Restaurant","color":"blue"}]}},
        "Cuisine": {"select":{"options":[
            {"name":"Ramen","color":"red"},{"name":"Sushi","color":"blue"},
            {"name":"Tempura","color":"yellow"},{"name":"Yakitori","color":"orange"},
            {"name":"Yakiniku","color":"brown"},{"name":"Okonomiyaki","color":"pink"},
            {"name":"Kaiseki","color":"purple"},{"name":"Takoyaki","color":"orange"},
            {"name":"Udon","color":"yellow"},{"name":"Soba","color":"brown"},
            {"name":"Wagyu","color":"red"},{"name":"Convenience Store","color":"blue"},
            {"name":"Izakaya","color":"green"},{"name":"Café","color":"gray"},
            {"name":"Dessert","color":"pink"},{"name":"Gyoza","color":"orange"},
            {"name":"Shabu-shabu","color":"red"},{"name":"Street Food","color":"yellow"},
        ]}},
        "City":                {"select":{"options":CITY_OPTS}},
        "Restaurant Name":     {"rich_text":{}},
        "Area / Neighborhood": {"rich_text":{}},
        "Tried?":              {"checkbox":{}},
        "Price Range":         {"select":{"options":[
            {"name":"¥","color":"green"},{"name":"¥¥","color":"yellow"},
            {"name":"¥¥¥","color":"orange"},{"name":"¥¥¥¥","color":"red"},
        ]}},
        "Reservation Needed?": {"checkbox":{}},
        "Notes":               {"rich_text":{}},
    }

def schema_shopping():
    return {
        "Item":     {"title":{}},
        "Category": {"select":{"options":[
            {"name":"Cosmetics / Skincare","color":"pink"},{"name":"Electronics","color":"blue"},
            {"name":"Fashion","color":"purple"},{"name":"Food / Snacks","color":"orange"},
            {"name":"Souvenirs","color":"red"},{"name":"Books / Stationery","color":"yellow"},
            {"name":"Pharmacy","color":"green"},{"name":"Other","color":"gray"},
        ]}},
        "Shop / Brand":       {"rich_text":{}},
        "City":               {"select":{"options":CITY_OPTS}},
        "Estimated Cost (¥)": {"number":{"format":"yen"}},
        "For":                {"select":{"options":[
            {"name":"Me","color":"blue"},{"name":"Gift","color":"pink"},
        ]}},
        "Bought?": {"checkbox":{}},
        "Notes":   {"rich_text":{}},
    }

def schema_packing():
    return {
        "Item":     {"title":{}},
        "Category": {"select":{"options":[
            {"name":"📄 Documents","color":"blue"},{"name":"👔 Clothing","color":"purple"},
            {"name":"👟 Footwear","color":"brown"},{"name":"💊 Health","color":"red"},
            {"name":"🔌 Electronics","color":"gray"},{"name":"🧴 Toiletries","color":"green"},
            {"name":"💳 Money & Cards","color":"yellow"},{"name":"🎒 Bag & Gear","color":"orange"},
            {"name":"Misc","color":"gray"},
        ]}},
        "Packed?":         {"checkbox":{}},
        "Japan-specific?": {"checkbox":{}},
        "Notes":           {"rich_text":{}},
    }

# ── DB creator ─────────────────────────────────────────────────────────

def create_db(parent_id, emoji, name, schema, inline=False):
    r = api("post", "databases", {
        "parent":    {"type":"page_id","page_id":parent_id},
        "icon":      {"type":"emoji","emoji":emoji},
        "title":     [{"type":"text","text":{"content":name}}],
        "is_inline": inline,
        "properties":schema,
    })
    return r["id"]

def add_row(db_id, props):
    api("post", "pages", {"parent":{"database_id":db_id},"properties":props})

def add_relations(it_id, spots_id, acc_id, tr_id):
    api("patch", f"databases/{it_id}", {"properties":{
        "Spots":         {"relation":{"database_id":spots_id,"type":"dual_property","dual_property":{}}},
        "Accommodation": {"relation":{"database_id":acc_id,  "type":"dual_property","dual_property":{}}},
        "Transport":     {"relation":{"database_id":tr_id,   "type":"dual_property","dual_property":{}}},
    }})

# ── Shared sample data ─────────────────────────────────────────────────

BASIC_SPOTS = [
    ("Senso-ji Temple",         "Temple",       "Tokyo",     "⭐ Must-do", 0,      "Always open (main hall 6:00–17:00)", "Go before 8am. Most iconic temple in Tokyo."),
    ("Fushimi Inari Shrine",    "Shrine",       "Kyoto",     "⭐ Must-do", 0,      "Open 24 hours",                      "Hike the torii gate trail — takes 2–3 hours full loop."),
    ("Dotonbori",               "Neighborhood", "Osaka",     "⭐ Must-do", 0,      "Always open",                        "Best at night. Street food paradise — takoyaki, okonomiyaki."),
    ("Arashiyama Bamboo Grove", "Park",         "Kyoto",     "⭐ Must-do", 0,      "Always open",                        "Visit at 7am before crowds. Combine with Tenryu-ji."),
    ("TeamLab Planets",         "Museum",       "Tokyo",     "🌟 High",    3200,   "10:00–21:00",                        "Book weeks ahead online. Wear shorts — you walk through water."),
]

BASIC_FOOD = [
    ("Tonkotsu ramen at Ichiran",       "Ramen",             "Tokyo",     "Ichiran Shinjuku",   "¥", False, "Solo dining booths, order by ticket machine."),
    ("Takoyaki",                        "Takoyaki",          "Osaka",     "Wanaka Dotonbori",   "¥", False, "Osaka's signature street food. Octopus balls with bonito."),
    ("7-Eleven egg salad sandwich",     "Convenience Store", "Tokyo",     "Any 7-Eleven",       "¥", False, "A Japan rite of passage. Genuinely one of the best sandwiches."),
    ("Kaiseki dinner",                  "Kaiseki",           "Kyoto",     "Kikunoi Honten",     "¥¥¥¥", True, "Traditional multi-course cuisine. Book 2 months ahead."),
    ("A5 Wagyu beef",                   "Wagyu",             "Kyoto",     "Gion area",          "¥¥¥", False, "Significantly cheaper in Japan than abroad."),
]

BASIC_PACKING = [
    ("Passport (valid 6+ months)", "📄 Documents", False),
    ("JR Pass voucher",            "📄 Documents", True),
    ("IC Card — Suica or Pasmo",   "💳 Money & Cards", True),
    ("Yen cash ¥50,000+",          "💳 Money & Cards", True),
    ("Pocket WiFi or SIM card",    "🔌 Electronics", True),
    ("Power adapter (Type A)",     "🔌 Electronics", True),
    ("Comfortable walking shoes",  "👟 Footwear", False),
    ("Slip-on shoes (for temples)","👟 Footwear", True),
    ("Travel insurance docs",      "📄 Documents", False),
    ("Portable charger",           "🔌 Electronics", False),
]

# ── FULL version data ──────────────────────────────────────────────────

FULL_SPOTS = [
    # Tokyo
    ("Senso-ji Temple",           "Temple",       "Tokyo",     "⭐ Must-do", 0,    "Always open (6:00–17:00)",       "Go before 8am. Japan's most visited temple."),
    ("Meiji Shrine",              "Shrine",       "Tokyo",     "⭐ Must-do", 0,    "Sunrise–sunset",                  "Peaceful forested shrine in the heart of Harajuku."),
    ("Shibuya Crossing",          "Viewpoint",    "Tokyo",     "⭐ Must-do", 0,    "Always open",                     "Best viewed from Mag's Park or Starbucks 2F above."),
    ("Shinjuku Gyoen Garden",     "Park",         "Tokyo",     "⭐ Must-do", 500,  "9:00–16:30, closed Mon",          "Best cherry blossom spot in Tokyo. No alcohol allowed."),
    ("TeamLab Planets",           "Museum",       "Tokyo",     "🌟 High",    3200, "10:00–21:00",                    "Book weeks ahead. Wear shorts — you walk through water."),
    ("Akihabara",                 "Neighborhood", "Tokyo",     "🌟 High",    0,    "Always open (shops vary)",        "Electronics, anime, manga, retro games. Explore side streets."),
    ("Harajuku Takeshita Street", "Neighborhood", "Tokyo",     "🌟 High",    0,    "Always open",                     "Street fashion, crepe shops, quirky cafes."),
    ("Tokyo Tower",               "Viewpoint",    "Tokyo",     "🌟 High",    1200, "9:00–23:00",                     "Iconic landmark. Best viewed from Zojo-ji Temple below."),
    ("Tokyo Skytree",             "Viewpoint",    "Tokyo",     "🌟 High",    2100, "10:00–21:00",                    "World's 2nd tallest tower. Book tickets online to skip queues."),
    ("Tsukiji Outer Market",      "Market",       "Tokyo",     "⭐ Must-do", 0,    "5:00–14:00 (most stalls)",        "Fresh sushi breakfast. Arrive by 8am for best selection."),
    ("Ueno Park",                 "Park",         "Tokyo",     "🌟 High",    0,    "Always open",                     "Best in cherry blossom season. Multiple museums nearby."),
    ("Nakameguro",                "Neighborhood", "Tokyo",     "🌟 High",    0,    "Always open",                     "Canal walk lined with cafes. Beautiful in spring & autumn."),
    ("Shimokitazawa",             "Neighborhood", "Tokyo",     "💫 Nice to have", 0, "Always open",                 "Bohemian neighborhood. Vintage shops, live music, indie cafes."),
    ("Yanaka",                    "Neighborhood", "Tokyo",     "💫 Nice to have", 0, "Always open",                 "Old Tokyo feel. Traditional shotengai, cemetery walk."),
    ("Odaiba",                    "Neighborhood", "Tokyo",     "💫 Nice to have", 0, "Always open",                 "Futuristic waterfront island. TeamLab Borderless (new location)."),
    ("Imperial Palace East Gardens","Park",       "Tokyo",     "🌟 High",    0,    "9:00–16:30, closed Mon & Fri",   "Former Edo Castle grounds. Beautiful Japanese gardens."),
    ("Roppongi Hills & Mori Museum","Museum",     "Tokyo",     "🌟 High",    2000, "10:00–22:00",                   "Contemporary art + incredible Tokyo views from 53rd floor."),
    ("Ginza",                     "Neighborhood", "Tokyo",     "💫 Nice to have", 0, "Always open",                 "High-end shopping and galleries. Itoya stationery store is here."),
    ("Mount Takao",               "Day Trip",     "Tokyo",     "💫 Nice to have", 0, "Always open",                "45-min from Shinjuku. Easy hike, great Mt. Fuji views on clear days."),
    ("teamLab Borderless",        "Museum",       "Tokyo",     "🌟 High",    3800, "10:00–19:00",                   "New location in Azabudai Hills. Book well in advance."),
    # Kyoto
    ("Fushimi Inari Shrine",      "Shrine",       "Kyoto",     "⭐ Must-do", 0,    "Open 24 hours",                  "Hike the torii tunnel. Full loop 2–3 hrs. Go at dawn."),
    ("Arashiyama Bamboo Grove",   "Park",         "Kyoto",     "⭐ Must-do", 0,    "Always open",                    "7am for no crowds. Combine with Tenryu-ji Garden."),
    ("Kinkaku-ji Golden Pavilion","Temple",       "Kyoto",     "⭐ Must-do", 500,  "9:00–17:00",                     "Iconic gold-leaf temple. Buy the o-fuda paper charm."),
    ("Kiyomizu-dera Temple",      "Temple",       "Kyoto",     "⭐ Must-do", 500,  "6:00–18:00",                     "Dramatic wooden stage over the hillside. Stunning views."),
    ("Gion District",             "Neighborhood", "Kyoto",     "⭐ Must-do", 0,    "Always open",                    "Best at dusk for geisha spotting on Hanamikoji Street."),
    ("Nishiki Market",            "Market",       "Kyoto",     "⭐ Must-do", 0,    "9:00–18:00 (most stalls)",       "\"Kyoto's Kitchen\" — 400-year-old covered market. Try everything."),
    ("Philosopher's Path",        "Park",         "Kyoto",     "🌟 High",    0,    "Always open",                    "2km canal walk lined with cherry trees. Best in late March."),
    ("Tenryu-ji Garden",          "Park",         "Kyoto",     "🌟 High",    500,  "8:30–17:30",                     "UNESCO garden in Arashiyama. Combine with bamboo grove."),
    ("Nijo Castle",               "Castle",       "Kyoto",     "🌟 High",    1300, "8:45–17:00, closed Tue",         "Famous for its 'nightingale floors' that squeak when walked on."),
    ("Ryoan-ji Rock Garden",      "Temple",       "Kyoto",     "🌟 High",    600,  "8:00–17:00",                     "Japan's most famous Zen rock garden. Meditative and mysterious."),
    ("Pontocho Alley",            "Neighborhood", "Kyoto",     "🌟 High",    0,    "Always open (restaurants vary)", "Narrow lantern-lit alley. Best for dinner — book ahead."),
    ("Sanjusangen-do Temple",     "Temple",       "Kyoto",     "💫 Nice to have", 600, "8:00–17:00",               "1,001 golden Kannon statues. Extraordinary and eerie."),
    ("Daitoku-ji Complex",        "Temple",       "Kyoto",     "💫 Nice to have", 400, "9:00–16:30",               "24 sub-temples. Off the tourist trail. Incredible rock gardens."),
    ("Heian Shrine",              "Shrine",       "Kyoto",     "💫 Nice to have", 0, "6:00–18:00",                  "Large vermillion shrine. Beautiful garden behind (¥600)."),
    ("Byodo-in Temple",           "Temple",       "Kyoto",     "💫 Nice to have", 700, "8:30–17:30",               "45 min from Kyoto in Uji. On the ¥10 coin. Phoenix Hall."),
    ("Kurama Onsen",              "Onsen",        "Kyoto",     "💫 Nice to have", 1500,"10:00–21:00",              "Mountain village 30 min from Kyoto. Outdoor onsen in forest."),
    # Osaka
    ("Dotonbori",                 "Neighborhood", "Osaka",     "⭐ Must-do", 0,    "Always open",                    "Best at night for neon and street food. The Glico man."),
    ("Osaka Castle",              "Castle",       "Osaka",     "🌟 High",    600,  "9:00–17:00",                     "Beautiful exterior. Museum inside. Cherry blossoms in spring."),
    ("Kuromon Market",            "Market",       "Osaka",     "🌟 High",    0,    "8:00–18:00",                     "\"Osaka's Kitchen\" — 170 stalls of fresh food. Eat as you walk."),
    ("Shinsekai",                 "Neighborhood", "Osaka",     "🌟 High",    0,    "Always open",                    "Retro 1950s neighborhood. Tsutenkaku Tower. Kushikatsu central."),
    ("Shinsaibashi",              "Neighborhood", "Osaka",     "🌟 High",    0,    "11:00–21:00 (shops)",            "Major shopping street. Mix of luxury brands and affordable stores."),
    ("Osaka Aquarium Kaiyukan",   "Museum",       "Osaka",     "💫 Nice to have", 2400,"10:00–20:00",              "One of the world's largest aquariums. Whale sharks."),
    ("Abeno Harukas",             "Viewpoint",    "Osaka",     "💫 Nice to have", 2000,"9:00–22:00",               "Japan's tallest skyscraper (300m). Panoramic city views."),
    ("Universal Studios Japan",   "Theme Park",   "Osaka",     "💫 Nice to have", 8600,"Varies",                   "Super Nintendo World is incredible. Book tickets + timed entry."),
    ("Amerika-mura",              "Neighborhood", "Osaka",     "💫 Nice to have", 0, "Always open",                  "Osaka's Harajuku. Youth fashion, vintage shops, street art."),
    # Hiroshima / Miyajima
    ("Peace Memorial Museum",     "Museum",       "Hiroshima", "⭐ Must-do", 200,  "8:30–18:00",                     "Deeply moving. Allow 2 hours. Not suitable for young children."),
    ("Peace Memorial Park",       "Park",         "Hiroshima", "⭐ Must-do", 0,    "Always open",                    "Walk the park. Visit the Atomic Bomb Dome at dusk."),
    ("Itsukushima Shrine",        "Shrine",       "Hiroshima", "⭐ Must-do", 300,  "6:30–18:00",                     "The floating torii gate. Check tide times before visiting."),
    ("Miyajima Island",           "Day Trip",     "Hiroshima", "⭐ Must-do", 0,    "Always open",                    "30-min ferry from Hiroshima. Free-roaming deer. Stay overnight."),
    ("Mount Misen",               "Park",         "Hiroshima", "💫 Nice to have", 0,"Always open",                  "Hike or ropeway to the top of Miyajima for stunning views."),
    # Nara
    ("Todai-ji Temple",           "Temple",       "Nara",      "⭐ Must-do", 800,  "7:30–17:30",                     "World's largest wooden building. Giant bronze Buddha inside."),
    ("Nara Park",                 "Park",         "Nara",      "⭐ Must-do", 0,    "Always open",                    "1,200 free-roaming deer. Buy shika-senbei crackers to feed them."),
    ("Kasuga Taisha Shrine",      "Shrine",       "Nara",      "🌟 High",    500,  "6:00–18:00",                     "3,000 stone and bronze lanterns. Magical during lantern festivals."),
    # Hakone
    ("Lake Ashi",                 "Viewpoint",    "Hakone",    "⭐ Must-do", 0,    "Always open",                    "Best Mt. Fuji views. Take the pirate ship cruise across."),
    ("Owakudani",                 "Viewpoint",    "Hakone",    "🌟 High",    1000, "9:00–17:00",                     "Volcanic valley with black eggs. Check if open (sometimes closed by fumes)."),
    ("Hakone Open Air Museum",    "Museum",       "Hakone",    "🌟 High",    1600, "9:00–17:00",                     "Outdoor sculpture park with Picasso pavilion. Truly outstanding."),
    # Kamakura
    ("Great Buddha Kotoku-in",    "Temple",       "Kamakura",  "⭐ Must-do", 300,  "8:00–17:30",                     "13m bronze Buddha. Can walk inside for extra ¥20."),
    ("Tsurugaoka Hachimangu",     "Shrine",       "Kamakura",  "🌟 High",    0,    "6:00–21:00",                     "Kamakura's most important shrine. Climb the steep stairway."),
    ("Hasedera Temple",           "Temple",       "Kamakura",  "🌟 High",    400,  "8:00–17:30",                     "Beautiful garden and sea views. Giant Kannon statue."),
    # Nikko
    ("Nikko Tosho-gu Shrine",     "Shrine",       "Nikko",     "💫 Nice to have", 1300,"8:00–17:00",               "Incredibly ornate mausoleum. UNESCO World Heritage. 2 hrs from Tokyo."),
    ("Nikko National Park",       "Park",         "Nikko",     "💫 Nice to have", 0, "Always open",                 "Stunning waterfalls and mountain scenery in all seasons."),
    # Other
    ("Himeji Castle",             "Castle",       "Other",     "💫 Nice to have", 1000,"9:00–17:00",               "Japan's most beautiful castle. 'White Heron Castle'. Day trip from Osaka."),
    ("Kenroku-en Garden",         "Park",         "Kanazawa",  "💫 Nice to have", 320, "7:00–18:00",              "One of Japan's 3 great gardens. Kanazawa — 2.5 hrs from Tokyo/Osaka by Shinkansen."),
    ("Naoshima Art Island",       "Museum",       "Other",     "💫 Nice to have", 0,   "Varies",                   "Contemporary art island. Yayoi Kusama pumpkins. Day trip from Osaka/Hiroshima."),
]

FULL_FOOD = [
    # Ramen
    ("Tonkotsu ramen at Ichiran",     "Ramen",     "Tokyo",     "Ichiran Shinjuku",    "¥",    False, "Solo dining booths. Customize broth richness and spice."),
    ("Tsukemen at Fuunji",            "Ramen",     "Tokyo",     "Fuunji",              "¥",    False, "Best dipping ramen in Tokyo. Queue early — opens at 11am."),
    ("Sapporo-style miso ramen",      "Ramen",     "Tokyo",     "Sumire Nakameguro",   "¥¥",   False, "Thick miso broth from Hokkaido. Hearty and rich."),
    ("Wagyu beef ramen",              "Ramen",     "Kyoto",     "Kyoto Ramen Koji",    "¥¥",   False, "Upscale ramen in Kyoto Station. Multiple shops to choose from."),
    ("Osaka-style soy ramen",         "Ramen",     "Osaka",     "Kinryu Ramen",        "¥",    False, "Open 24 hours in Dotonbori. Iconic giant dragon outside."),
    # Sushi
    ("Tsukiji sushi breakfast",       "Sushi",     "Tokyo",     "Tsukiji Outer Market","¥¥",   False, "Fresh nigiri for breakfast. Arrive before 9am."),
    ("Conveyor belt sushi (kaiten)",  "Sushi",     "Tokyo",     "Sushiro",             "¥¥",   False, "Great quality for the price. Order premium items on tablet."),
    ("Omakase sushi",                 "Sushi",     "Tokyo",     "Various — book ahead","¥¥¥¥", True,  "Trust the chef. Book 1–2 months ahead via Tableall or Omakase."),
    # Osaka specialties
    ("Takoyaki",                      "Takoyaki",  "Osaka",     "Wanaka",              "¥",    False, "Osaka's signature street food. Get them scorching hot."),
    ("Okonomiyaki",                   "Okonomiyaki","Osaka",    "Mizuno Dotonbori",    "¥¥",   False, "DIY savory pancake. Osaka-style has noodles inside."),
    ("Kushikatsu",                    "Street Food","Osaka",    "Daruma Shinsekai",    "¥¥",   False, "Deep-fried skewers. Rule: NEVER double-dip the sauce."),
    ("Kitsune udon",                  "Udon",      "Osaka",     "Imai Honten",         "¥¥",   False, "Osaka's signature udon with sweet fried tofu. Since 1947."),
    # Kyoto specialties
    ("Kaiseki dinner",                "Kaiseki",   "Kyoto",     "Kikunoi Honten",      "¥¥¥¥", True,  "Traditional multi-course. Book 2 months ahead. Life-changing."),
    ("Yudofu (tofu hotpot)",          "Kaiseki",   "Kyoto",     "Tousuiro",            "¥¥¥",  True,  "Kyoto's classic vegetarian dish. Silken tofu in dashi broth."),
    ("Kyoto-style ramen",             "Ramen",     "Kyoto",     "Masutani",            "¥",    False, "Soy-based broth with chicken fat. Queue to get in."),
    ("Matcha desserts",               "Dessert",   "Kyoto",     "Nakamura Tokichi",    "¥¥",   False, "Ceremonial-grade matcha parfait and soft serve. Stunning presentation."),
    # Tokyo specialties
    ("Soba at a traditional restaurant","Soba",    "Tokyo",     "Kanda Matsuya",       "¥¥",   False, "Hand-cut buckwheat noodles. Order zaru soba (cold) in summer."),
    ("Tempura at Tsunahachi",         "Tempura",   "Tokyo",     "Tsunahachi Shinjuku", "¥¥",   False, "Classic tempura set. Counter seating — watch them fry."),
    ("Gyoza at Harajuku Gyoza-ro",    "Gyoza",     "Tokyo",     "Harajuku Gyoza-ro",   "¥",    False, "Crispy pan-fried gyoza. Tiny shop, always a queue. Worth it."),
    ("Yakitori under the tracks",     "Yakitori",  "Tokyo",     "Yurakucho station area","¥¥",  False, "Grilled skewers under train tracks near Yurakucho. Smoky, lively."),
    ("Shabu-shabu",                   "Shabu-shabu","Tokyo",    "Shabusen Ginza",      "¥¥¥",  False, "Cook thin wagyu slices in broth at your table. Very interactive."),
    # Convenience store
    ("7-Eleven egg salad sandwich",   "Convenience Store","Tokyo","Any 7-Eleven",      "¥",    False, "A Japan rite of passage. The egg salad is transcendent."),
    ("Onigiri",                       "Convenience Store","Tokyo","Any konbini",        "¥",    False, "Try all flavors. Salmon, tuna mayo, and kombu are classics."),
    ("Lawson premium sweets",         "Dessert",   "Tokyo",     "Any Lawson",           "¥",    False, "Baumkuchen, strawberry tarts, cream puffs. Outstanding quality."),
    # Street food
    ("Harajuku crepe",                "Street Food","Tokyo",    "Marion Crepes",        "¥",    False, "Giant crepes stuffed with fruit, cream, and ice cream."),
    ("Taiyaki",                       "Street Food","Tokyo",    "Naniwaya Sohonten",    "¥",    False, "Fish-shaped waffle filled with red bean paste. Perfect in winter."),
    ("Melonpan ice cream",            "Street Food","Kyoto",    "Kyoto Nishiki area",   "¥",    False, "Crispy melon bread with soft-serve inside. Nishiki Market specialty."),
    # Hiroshima
    ("Hiroshima-style okonomiyaki",   "Okonomiyaki","Hiroshima","Okonomimura Building", "¥¥",   False, "Hiroshima-style layers noodles AND rice. Different to Osaka style."),
    ("Momiji manju",                  "Dessert",   "Hiroshima", "Miyajima island",       "¥",    False, "Maple leaf-shaped cakes filled with bean paste. Hiroshima's #1 souvenir."),
    # Misc
    ("Morning set at a kissaten",     "Café",      "Tokyo",     "Hoshino Coffee",        "¥¥",   False, "Traditional Japanese coffee shop. Toast + egg set for ¥500–800."),
    ("Izakaya dinner",                "Izakaya",   "Tokyo",     "Torikizoku or local",   "¥¥",   False, "Order karaage, edamame, yakitori. Keep ordering — it's the style."),
    ("Wagyu A5 beef",                 "Wagyu",     "Kyoto",     "Gion Matsukura",        "¥¥¥¥", True,  "Melt-in-your-mouth wagyu at a fraction of overseas prices."),
    ("Nara deer crackers (shika-senbei)","Street Food","Nara",  "Nara Park stalls",      "¥",    False, "Feed the deer. They've learned to bow for crackers."),
]

FULL_PACKING = [
    # Documents
    ("Passport (valid 6+ months)",           "📄 Documents", False, ""),
    ("Travel insurance documents",           "📄 Documents", False, ""),
    ("JR Pass voucher",                      "📄 Documents", True,  "Exchange at JR office on arrival. Must buy before leaving home."),
    ("Hotel confirmation printouts",         "📄 Documents", False, ""),
    ("Emergency contact card",              "📄 Documents", False, "Laminated card with hotel addresses in Japanese."),
    # Money
    ("IC Card — Suica or Pasmo",             "💳 Money & Cards", True,  "Use on trains, buses, konbini. Get at airport or major station."),
    ("Yen cash ¥50,000+",                    "💳 Money & Cards", True,  "Many restaurants and shrines are cash-only."),
    ("Credit card (notify bank)",            "💳 Money & Cards", False, "Mastercard/Visa most accepted. Amex less so."),
    ("Backup debit card",                    "💳 Money & Cards", False, ""),
    # Electronics
    ("Pocket WiFi or SIM card",              "🔌 Electronics", True,  "Book in advance. Pick up at airport on arrival."),
    ("Power adapter (Type A — Japan)",       "🔌 Electronics", True,  "Japan uses Type A (same as USA). AU/EU plugs need adapter."),
    ("Portable phone charger (10,000mAh+)", "🔌 Electronics", False, "You'll need it — 20,000+ steps per day kills battery fast."),
    ("Camera + memory cards",               "🔌 Electronics", False, ""),
    ("Earphones",                           "🔌 Electronics", False, ""),
    ("Laptop / tablet (if needed)",          "🔌 Electronics", False, ""),
    # Footwear
    ("Comfortable walking shoes",            "👟 Footwear", False, "Expect 15,000–25,000 steps per day. Break them in first."),
    ("Slip-on shoes",                        "👟 Footwear", True,  "Remove shoes constantly at temples, ryokans, some restaurants."),
    ("Sandals or flip-flops",               "👟 Footwear", False, "For onsen facilities and casual days."),
    # Clothing
    ("Light layers (spring/autumn)",         "👔 Clothing", False, "Japanese weather changes quickly."),
    ("Rain jacket / packable poncho",        "👔 Clothing", False, "Buy a cheap one at a konbini if you forget."),
    ("Sun hat",                             "👔 Clothing", False, ""),
    ("Swimwear (for onsen/beach)",           "👔 Clothing", True,  "Some onsen have swimming areas. Tattoos may restrict access."),
    ("Modest clothing for temples",          "👔 Clothing", True,  "Cover shoulders and knees at religious sites."),
    # Toiletries
    ("Small towel / tenugui",               "🧴 Toiletries", True, "Onsen may not provide towels. Buy a tenugui at a 100¥ shop."),
    ("Sunscreen",                           "🧴 Toiletries", False, ""),
    ("Lip balm",                            "🧴 Toiletries", False, ""),
    ("Basic medications",                   "💊 Health", False, "Ibuprofen, antihistamine, blister plasters."),
    ("Prescription medications + copies",   "💊 Health", False, "Japan has strict rules on some medications. Check in advance."),
    ("Hand sanitizer",                      "🧴 Toiletries", False, ""),
    ("Deodorant",                           "🧴 Toiletries", True, "Western deodorants are harder to find in Japan. Bring your own."),
    # Bags & Gear
    ("Day backpack (20–25L)",               "🎒 Bag & Gear", False, "Leave large luggage at hotel/coin locker on travel days."),
    ("Coin purse / small wallet",           "🎒 Bag & Gear", True,  "Japan uses a LOT of coins. A coin purse is essential."),
    ("Reusable shopping bag",               "🎒 Bag & Gear", True,  "Plastic bags cost extra in Japan."),
    ("Travel umbrella",                     "🎒 Bag & Gear", False, "Or buy a cheap one at 7-Eleven if it rains."),
    ("Luggage locks",                       "🎒 Bag & Gear", False, ""),
    ("Laundry bag",                         "🎒 Bag & Gear", False, ""),
    # Misc
    ("Phrasebook or offline Japanese app",  "Misc", True,  "Download Google Translate Japanese pack offline before boarding."),
    ("Blank thank-you cards / postcards",   "Misc", False, ""),
    ("Snacks for flight",                   "Misc", False, ""),
    ("Earplugs + eye mask",                 "Misc", False, ""),
    ("Notebook / travel journal",           "Misc", False, ""),
]

# 3 Complete Itineraries
ITIN_7DAY = [
    (1,"Day 1 — Tokyo Arrival",      "2025-04-01","Tokyo",   "Arrival & first impressions",   "Arrive NRT/HND, Narita Express to hotel, check in", "Shinjuku station area wander, Omoide Yokocho", "Ramen dinner near hotel, early night",10000),
    (2,"Day 2 — Tokyo: East Side",   "2025-04-02","Tokyo",   "Old Tokyo & pop culture",        "Senso-ji Temple (7am!), Nakamise Shopping Street", "Akihabara electronics & anime exploration", "TeamLab Planets (pre-booked)",20000),
    (3,"Day 3 — Tokyo: West Side",   "2025-04-03","Tokyo",   "Fashion, shrines & nightlife",   "Harajuku Takeshita St, Meiji Shrine", "Shibuya crossing, lunch in Omotesando", "Shinjuku, Golden Gai for drinks",18000),
    (4,"Day 4 — Hakone",             "2025-04-04","Hakone",  "Mt. Fuji views & onsen",         "Romancecar train to Hakone, check in to ryokan", "Lake Ashi cruise, Owakudani volcanic valley", "Traditional kaiseki dinner, outdoor onsen",40000),
    (5,"Day 5 — Kyoto Arrival",      "2025-04-05","Kyoto",   "Ancient capital first look",     "Shinkansen to Kyoto, check in", "Fushimi Inari Shrine (hike the torii gates)", "Nishiki Market, Gion evening walk",20000),
    (6,"Day 6 — Kyoto Deep Dive",    "2025-04-06","Kyoto",   "Temples & bamboo",               "Arashiyama Bamboo Grove (7am), Tenryu-ji Garden", "Kinkaku-ji Golden Pavilion, Ryoan-ji rock garden", "Pontocho Alley dinner, Kiyomizu-dera at dusk",22000),
    (7,"Day 7 — Osaka & Departure",  "2025-04-07","Osaka",   "Food, fun & farewell",           "Train to Osaka, Dotonbori morning", "Kuromon Market lunch, Shinsaibashi shopping", "Takoyaki, okonomiyaki, fly home",15000),
]

ITIN_10DAY = [
    (1, "Day 1 — Tokyo Arrival",        "2025-04-01","Tokyo",    "Arrival",                         "Arrive, Narita Express, hotel check-in", "Shinjuku wander, Omoide Yokocho", "Ramen dinner",10000),
    (2, "Day 2 — Tokyo: Asakusa & East","2025-04-02","Tokyo",    "Old Tokyo",                       "Senso-ji Temple (early!), Nakamise", "Akihabara", "TeamLab Planets (pre-booked)",20000),
    (3, "Day 3 — Tokyo: Harajuku & West","2025-04-03","Tokyo",   "Modern Tokyo",                    "Harajuku, Meiji Shrine, Yoyogi Park", "Shibuya crossing, Omotesando", "Shinjuku, Golden Gai",18000),
    (4, "Day 4 — Day Trip: Kamakura",   "2025-04-04","Kamakura", "Coastal temples & great Buddha", "Train to Kamakura, Great Buddha (Kotoku-in)", "Hasedera Temple, coastal walk", "Return to Tokyo, dinner in Nakameguro",12000),
    (5, "Day 5 — Hakone",               "2025-04-05","Hakone",   "Mt. Fuji & onsen",               "Romancecar to Hakone", "Lake Ashi cruise, Hakone Open Air Museum", "Ryokan, outdoor onsen",40000),
    (6, "Day 6 — Kyoto Arrival",        "2025-04-06","Kyoto",    "Ancient capital",                 "Shinkansen to Kyoto, Fushimi Inari", "Gion, Nishiki Market", "Pontocho dinner",20000),
    (7, "Day 7 — Kyoto Temples",        "2025-04-07","Kyoto",    "Bamboo & gold",                   "Arashiyama Bamboo Grove (7am), Tenryu-ji", "Kinkaku-ji, Ryoan-ji", "Philosopher's Path at sunset",22000),
    (8, "Day 8 — Nara Day Trip",        "2025-04-08","Nara",     "Deer & giant Buddha",             "Train to Nara, Todai-ji Temple", "Nara Park deer feeding, Kasuga Taisha", "Return to Kyoto, kaiseki dinner",18000),
    (9, "Day 9 — Osaka",                "2025-04-09","Osaka",    "Food city",                       "Train to Osaka, Dotonbori", "Kuromon Market, Osaka Castle", "Shinsekai for kushikatsu",18000),
    (10,"Day 10 — Osaka & Departure",   "2025-04-10","Osaka",    "Final day",                       "Shinsaibashi morning shopping", "Umeda sky building views, airport", "Fly home",10000),
]

ITIN_14DAY = [
    (1, "Day 1 — Tokyo Arrival",           "2025-04-01","Tokyo",    "Arrival",                    "Arrive NRT, Narita Express, check in", "Shinjuku, Omoide Yokocho", "Ramen, early sleep",10000),
    (2, "Day 2 — Tokyo: East",             "2025-04-02","Tokyo",    "Old Tokyo",                  "Senso-ji (7am), Nakamise", "Akihabara", "TeamLab Planets",20000),
    (3, "Day 3 — Tokyo: West",             "2025-04-03","Tokyo",    "Pop culture & parks",        "Harajuku, Meiji Shrine", "Shibuya crossing, Omotesando", "Shinjuku, Golden Gai",18000),
    (4, "Day 4 — Tokyo: Art & Views",      "2025-04-04","Tokyo",    "Museums & skyline",          "Tsukiji breakfast (5:30am!), Ginza", "Roppongi Hills & Mori Museum", "Tokyo Tower at night",20000),
    (5, "Day 5 — Day Trip: Nikko",         "2025-04-05","Nikko",    "Ornate shrines & nature",    "Early train to Nikko, Tosho-gu Shrine", "Nikko National Park, Kegon Falls", "Return to Tokyo",15000),
    (6, "Day 6 — Hakone",                  "2025-04-06","Hakone",   "Mt. Fuji views",             "Romancecar to Hakone", "Lake Ashi, Owakudani", "Ryokan, outdoor onsen",40000),
    (7, "Day 7 — Kyoto Arrival",           "2025-04-07","Kyoto",    "Ancient capital",            "Shinkansen to Kyoto, Fushimi Inari", "Gion walk, Nishiki Market", "Pontocho dinner",20000),
    (8, "Day 8 — Kyoto Bamboo & Gold",     "2025-04-08","Kyoto",    "Icons of Kyoto",             "Arashiyama (7am), Tenryu-ji", "Kinkaku-ji, Ryoan-ji, Daitoku-ji", "Philosopher's Path at sunset",22000),
    (9, "Day 9 — Kyoto Hidden Gems",       "2025-04-09","Kyoto",    "Off the beaten path",        "Fushimi Momoyama, Tofuku-ji", "Sanjusangen-do, Kiyomizu-dera", "Matcha desserts, early night",20000),
    (10,"Day 10 — Nara Day Trip",          "2025-04-10","Nara",     "Deer & Buddha",              "Todai-ji Temple, Nara Park", "Kasuga Taisha, Naramachi old town", "Return to Kyoto, dinner",18000),
    (11,"Day 11 — Osaka Arrival",          "2025-04-11","Osaka",    "Food city starts",           "Train to Osaka, Dotonbori lunch", "Osaka Castle, Kuromon Market", "Shinsekai kushikatsu",18000),
    (12,"Day 12 — Osaka Deep Dive",        "2025-04-12","Osaka",    "Markets & shopping",         "Morning Kuromon Market, Amerika-mura", "Shinsaibashi shopping", "Dotonbori night street food",18000),
    (13,"Day 13 — Hiroshima & Miyajima",   "2025-04-13","Hiroshima","History & island shrine",    "Shinkansen to Hiroshima, Peace Museum", "Ferry to Miyajima, floating torii", "Momiji manju, return to Osaka",20000),
    (14,"Day 14 — Osaka Departure",        "2025-04-14","Osaka",    "Final morning",              "Last breakfast, souvenir run", "KIX airport, duty-free shopping", "Fly home. See you next time Japan!",10000),
]

# ── Template builder ───────────────────────────────────────────────────

def build_template(parent_id, tier):
    label = "Basic" if tier == "basic" else "Full"
    price = "$9"  if tier == "basic" else "$19"
    emoji = "📁"

    print(f"\n{'='*55}")
    print(f"  Building Template — {label} ({price})")
    print(f"{'='*55}")

    # Create root page
    page = api("post", "pages", {
        "parent":     {"type": "page_id", "page_id": parent_id},
        "icon":       {"type": "emoji", "emoji": emoji},
        "properties": {"title": {"title": [{"text": {"content": f"Template - {label} ({price})"}}]}},
    })
    root_id = page["id"]
    print(f"  ✅ Root page: {root_id}")

    # Cover / intro blocks
    intro = [
        callout([
            tx(f"🏷️  {label} Template — {price}\n", bold=True),
            tx("This is the "),
            tx("distributable template", bold=True),
            tx(". Duplicate this page to get your own copy.\n"),
            tx("Do not edit this page directly — ", italic=True),
            tx("duplicate first.", bold=True, italic=True),
        ], emoji="📋", color="yellow_background"),
        div(),
    ]
    add_blocks(root_id, intro)

    # ── Create all 8 DBs ──────────────────────────────────────────────
    print("  🗄️  Creating databases...")
    it_id  = create_db(root_id, "📅", "Itinerary Planner",    schema_itinerary())
    sp_id  = create_db(root_id, "📍", "Spots & Attractions",  schema_spots())
    ac_id  = create_db(root_id, "🏨", "Accommodation Tracker",schema_accommodation())
    bu_id  = create_db(root_id, "💴", "Budget Tracker",       schema_budget())
    tr_id  = create_db(root_id, "🚄", "Transport Planner",    schema_transport())
    fo_id  = create_db(root_id, "🍜", "Food Bucket List",     schema_food())
    sh_id  = create_db(root_id, "🛍️", "Shopping List",        schema_shopping())
    pa_id  = create_db(root_id, "🧳", "Packing List",         schema_packing())
    print("  ✅ All 8 databases created")

    # Relations
    add_relations(it_id, sp_id, ac_id, tr_id)
    print("  ✅ Relations added")

    # ── Populate data ─────────────────────────────────────────────────
    spots_data = FULL_SPOTS if tier == "full" else BASIC_SPOTS
    food_data  = FULL_FOOD  if tier == "full" else BASIC_FOOD
    pack_data  = FULL_PACKING if tier == "full" else BASIC_PACKING

    # Spots
    print(f"  📍 Adding {len(spots_data)} spots...")
    for name, cat, city, pri, fee, hours, tips in spots_data:
        add_row(sp_id, {
            "Name":             pv_title(name),
            "Category":         pv_sel(cat),
            "City":             pv_sel(city),
            "Status":           pv_sel("💭 Want to Visit"),
            "Priority":         pv_sel(pri),
            "Entry Fee (¥)":    pv_num(fee),
            "Opening Hours":    pv_txt(hours),
            "Tips":             pv_txt(tips),
        })

    # Food
    print(f"  🍜 Adding {len(food_data)} food items...")
    for dish, cuisine, city, restaurant, price, resv, notes in food_data:
        add_row(fo_id, {
            "Dish / Restaurant": pv_title(dish),
            "Cuisine":           pv_sel(cuisine),
            "City":              pv_sel(city) if city else pv_sel("Tokyo"),
            "Restaurant Name":   pv_txt(restaurant),
            "Tried?":            pv_chk(False),
            "Price Range":       pv_sel(price),
            "Reservation Needed?":pv_chk(resv),
            "Notes":             pv_txt(notes),
        })

    # Packing
    print(f"  🧳 Adding {len(pack_data)} packing items...")
    for item, cat, jp, *rest in pack_data:
        notes = rest[0] if rest else ""
        row = {"Item": pv_title(item), "Category": pv_sel(cat),
               "Packed?": pv_chk(False), "Japan-specific?": pv_chk(jp)}
        if notes: row["Notes"] = pv_txt(notes)
        add_row(pa_id, row)

    # Itineraries
    if tier == "full":
        print("  📅 Adding 3 complete itineraries (7 / 10 / 14 day)...")
        for itins in [ITIN_7DAY, ITIN_10DAY, ITIN_14DAY]:
            for num, day, dt, city, theme, morn, aft, eve, budget in itins:
                add_row(it_id, {
                    "Day":              pv_title(day),
                    "Date":             pv_date(dt),
                    "Day #":            pv_num(num),
                    "City":             pv_sel(city),
                    "Theme":            pv_txt(theme),
                    "Morning":          pv_txt(morn),
                    "Afternoon":        pv_txt(aft),
                    "Evening":          pv_txt(eve),
                    "Daily Budget (¥)": pv_num(budget),
                })
    else:
        # Basic: 3 sample itinerary rows
        for num, day, dt, city, theme, morn, aft, eve, budget in ITIN_7DAY[:3]:
            add_row(it_id, {
                "Day": pv_title(day), "Date": pv_date(dt), "Day #": pv_num(num),
                "City": pv_sel(city), "Theme": pv_txt(theme),
                "Morning": pv_txt(morn), "Afternoon": pv_txt(aft), "Evening": pv_txt(eve),
                "Daily Budget (¥)": pv_num(budget),
            })

    # Budget (3 sample rows for both)
    print("  💴 Adding budget rows...")
    for item, cat, amt in [
        ("✈️ Flights",           "✈️ Flights",        120000),
        ("🚄 JR Pass (14-day)",  "🚄 Transport",       50000),
        ("📶 Pocket WiFi rental","📶 Connectivity",    10500),
    ]:
        add_row(bu_id, {"Item": pv_title(item), "Category": pv_sel(cat),
                        "Amount (¥)": pv_num(amt), "Paid?": pv_chk(False)})

    # Transport (2 sample rows)
    print("  🚄 Adding transport rows...")
    add_row(tr_id, {
        "Route": pv_title("NRT Airport → Shinjuku"),
        "From": pv_txt("Narita Airport T1"), "To": pv_txt("Shinjuku Station"),
        "Type": pv_sel("Airport Express"), "Cost (¥)": pv_num(3070),
        "JR Pass Covered?": pv_chk(True), "Booked?": pv_chk(False),
    })
    add_row(tr_id, {
        "Route": pv_title("Tokyo → Kyoto (Shinkansen)"),
        "From": pv_txt("Tokyo Station"), "To": pv_txt("Kyoto Station"),
        "Type": pv_sel("Shinkansen"), "Cost (¥)": pv_num(0),
        "JR Pass Covered?": pv_chk(True), "Booking Required?": pv_chk(True), "Booked?": pv_chk(False),
    })

    # Shopping (3 rows)
    print("  🛍️  Adding shopping rows...")
    for item, cat, shop, cost in [
        ("Japanese Kit Kat assortment", "Food / Snacks",        "Don Quijote",          2000),
        ("Shiseido skincare set",       "Cosmetics / Skincare", "Matsumoto Kiyoshi",     8000),
        ("Muji travel organizer",       "Fashion",              "Muji",                  3000),
    ]:
        add_row(sh_id, {"Item": pv_title(item), "Category": pv_sel(cat),
                        "Shop / Brand": pv_txt(shop), "Estimated Cost (¥)": pv_num(cost),
                        "Bought?": pv_chk(False)})

    clean = root_id.replace("-","")
    print(f"\n  🎉 Template — {label} ready!")
    print(f"     → notion.so/{clean}")
    return root_id


# ── Main ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not TOKEN:
        print("❌ Set NOTION_TOKEN environment variable.")
        sys.exit(1)

    print("🔍 Using dev page as parent for both templates...")

    basic_id = build_template(DEV_PAGE, "basic")
    full_id  = build_template(DEV_PAGE, "full")

    print("\n" + "="*55)
    print("🎉  Both templates built!")
    print("="*55)
    print(f"  📁 Template - Basic ($9)  → notion.so/{basic_id.replace('-','')}")
    print(f"  📁 Template - Full  ($19) → notion.so/{full_id.replace('-','')}")
    print("\nNext step: Duplicate each page to share as a Notion template link.")
