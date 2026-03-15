#!/usr/bin/env python3
"""Japan Travel Planner — Full Template ($19) Builder"""

import requests, time, os, sys

TOKEN   = os.environ.get("NOTION_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json",
           "Notion-Version": "2022-06-28"}

FULL_PAGE_ID = "32491c68-c67f-81ca-9aff-e8f8a3b10eab"
DB = {
    "itinerary":     "32491c68-c67f-81a7-b577-c3f6f3cbaad4",
    "spots":         "32491c68-c67f-811d-b79b-d5c9e2c53f8c",
    "accommodation": "32491c68-c67f-8158-8aa7-e2f484644722",
    "budget":        "32491c68-c67f-81d0-be96-c3ca1f4aba5a",
    "transport":     "32491c68-c67f-81cb-b876-c754914aacca",
    "food":          "32491c68-c67f-817c-94ac-da74c376430c",
    "shopping":      "32491c68-c67f-811e-9e61-ddfde1496cfe",
    "packing":       "32491c68-c67f-81d1-8cf9-ed026b9a5035",
}

def api(method, endpoint, data=None):
    r = getattr(requests, method)(f"https://api.notion.com/v1/{endpoint}",
                                   headers=HEADERS, json=data)
    if r.status_code not in (200, 201):
        print(f"❌ {r.status_code}: {r.text[:200]}")
    time.sleep(0.35)
    return r

def add_blocks(pid, blocks):
    for i in range(0, len(blocks), 95):
        api("patch", f"blocks/{pid}/children", {"children": blocks[i:i+95]})

def add_row(db_id, props):
    api("post", "pages", {"parent": {"database_id": db_id}, "properties": props})

# ── Block helpers ──────────────────────────────────────────────────────
def tx(s, bold=False, color="default", italic=False):
    obj = {"type": "text", "text": {"content": s}}
    ann = {}
    if bold:   ann["bold"]   = True
    if italic: ann["italic"] = True
    if color != "default": ann["color"] = color
    if ann: obj["annotations"] = ann
    return obj

def db_mention(db_id):
    return {"type": "mention", "mention": {"type": "database", "database": {"id": db_id}}}

def h2(s): return {"object":"block","type":"heading_2","heading_2":{"rich_text":[tx(s)]}}
def div():  return {"object":"block","type":"divider","divider":{}}
def sp():   return {"object":"block","type":"paragraph","paragraph":{"rich_text":[]}}
def para(items, color="default"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"paragraph","paragraph":{"rich_text":items,"color":color}}
def callout(items, emoji="💡", color="blue_background"):
    if isinstance(items, str): items = [tx(items)]
    return {"object":"block","type":"callout",
            "callout":{"rich_text":items,"icon":{"type":"emoji","emoji":emoji},"color":color}}
def columns(*cols):
    return {"object":"block","type":"column_list","column_list":{"children":[
        {"object":"block","type":"column","column":{"children":list(col)}} for col in cols]}}
def stat_card(emoji, label, value, color="gray_background"):
    return callout([tx(value+"\n",bold=True),tx(label)],emoji=emoji,color=color)
def db_card(emoji, title, body, db_id, color):
    return callout([tx(title+"\n",bold=True),tx(body+"\n"),db_mention(db_id)],
                   emoji=emoji,color=color)

# ── Property value helpers ─────────────────────────────────────────────
def pv_title(s): return {"title":[{"text":{"content":s}}]}
def pv_txt(s):   return {"rich_text":[{"text":{"content":s}}]}
def pv_num(n):   return {"number":n}
def pv_sel(s):   return {"select":{"name":s}}
def pv_date(d):  return {"date":{"start":d}}
def pv_chk(b):   return {"checkbox":b}

# ══════════════════════════════════════════════════════════════════════
# DATA
# ══════════════════════════════════════════════════════════════════════

# ── Hotels ────────────────────────────────────────────────────────────
HOTELS = [
    # (name, type, city, check_in, check_out, ppn, status, notes)
    ("Park Hyatt Tokyo",            "Hotel", "Tokyo", "2025-04-01","2025-04-04", 80000, "To Book",
     "Lost in Translation hotel. New York Bar on 52F. Best city views in Shinjuku. Book 3 months ahead."),
    ("Andaz Tokyo Toranomon Hills",  "Hotel", "Tokyo", "2025-04-01","2025-04-04", 70000, "To Book",
     "Rooftop infinity pool. Stylish, modern. Close to Ginza and Roppongi. Ask for Mt. Fuji view room."),
    ("Hotel Gracery Shinjuku",       "Hotel", "Tokyo", "2025-04-01","2025-04-04", 25000, "To Book",
     "The Godzilla-head hotel. Monster-themed rooms available. Perfect location above Shinjuku Toho Cinemas."),
    ("Sequence Miyashita Park",      "Hotel", "Tokyo", "2025-04-01","2025-04-04", 35000, "To Book",
     "Rooftop terrace with Shibuya views. Part of Miyashita Park complex. Very Instagrammable."),
    ("Dormy Inn Asakusa",            "Hotel", "Tokyo", "2025-04-01","2025-04-04", 14000, "To Book",
     "Best value in Tokyo. Natural onsen on top floor. Free ramen at night. Book early — sells out fast."),
    ("The Ritz-Carlton Kyoto",       "Hotel", "Kyoto", "2025-04-04","2025-04-08", 100000,"To Book",
     "On the Kamogawa River. Stunning views of the Eastern Mountains. Pool and spa. Bucket list stay."),
    ("HOTEL THE MITSUI KYOTO",       "Hotel", "Kyoto", "2025-04-04","2025-04-08",  80000,"To Book",
     "Built around a 300-year-old Mitsui family estate. Outdoor pool, incredible garden. Near Nijo Castle."),
    ("Ace Hotel Kyoto",              "Hotel", "Kyoto", "2025-04-04","2025-04-08",  45000,"To Book",
     "Designed with local artists. Great rooftop bar. Hip, design-forward. In the Shijo-Karasuma area."),
    ("Noku Kyoto",                   "Hotel", "Kyoto", "2025-04-04","2025-04-08",  40000,"To Book",
     "Traditional machiya townhouse design with modern amenities. Right on the Kamogawa."),
    ("Gora Kadan",                   "Ryokan","Hakone","2025-04-03","2025-04-04",  85000,"To Book",
     "Former Imperial family villa. One of Japan's finest ryokans. Private open-air onsen per room. Book 6 months ahead."),
    ("Hakone Kowakien Yunessun",     "Ryokan","Hakone","2025-04-03","2025-04-04",  35000,"To Book",
     "Onsen theme park and traditional ryokan combined. Wine onsen, coffee onsen. Great for a fun night."),
    ("The St. Regis Osaka",          "Hotel", "Osaka", "2025-04-08","2025-04-11",  65000,"To Book",
     "Luxury on Midosuji boulevard. Butler service. Incredible breakfast spread. Top-floor bar."),
    ("Cross Hotel Osaka",            "Hotel", "Osaka", "2025-04-08","2025-04-11",  16000,"To Book",
     "Best mid-range in Osaka. Walking distance to Dotonbori and Shinsaibashi. Clean, stylish."),
    ("Sheraton Grand Hiroshima",     "Hotel", "Hiroshima","2025-04-11","2025-04-12",28000,"To Book",
     "Connected directly to Hiroshima Station. Convenient for day-tripping to Miyajima."),
    ("Dormy Inn Namba Natural Hot Spring","Hotel","Osaka","2025-04-08","2025-04-11",13000,"To Book",
     "Natural hot spring in Namba. Free late-night ramen. Walking distance to everything in Dotonbori."),
]

# ── Spots ─────────────────────────────────────────────────────────────
SPOTS = [
    # Tokyo
    ("Senso-ji Temple",          "Temple",       "Tokyo",    "⭐ Must-do", 0,    "Always open (main hall 6:00–17:00)", False, "Go before 8am. Japan's most visited temple. Nakamise Street for souvenirs. 📸 Best shot: under the Kaminarimon gate at sunrise."),
    ("Meiji Shrine",             "Shrine",       "Tokyo",    "⭐ Must-do", 0,    "Sunrise–sunset",                    False, "1km forested walk to the shrine. Peaceful escape. Couples tie ema (wish boards) together."),
    ("Shibuya Scramble Crossing","Viewpoint",    "Tokyo",    "⭐ Must-do", 0,    "Always open",                       False, "📸 View from Mag's Park rooftop (floor 6, free) or Starbucks 2F above the crossing."),
    ("Shinjuku Gyoen Garden",    "Park",         "Tokyo",    "⭐ Must-do", 500,  "9:00–16:30, closed Mon",            False, "Best cherry blossom spot in Tokyo. No alcohol. 3 garden styles: Japanese, French, English."),
    ("teamLab Planets",          "Museum",       "Tokyo",    "⭐ Must-do", 3800, "10:00–21:00",                       True,  "📸 Immersive digital art you walk through. Wear shorts — you wade through water. Book weeks ahead."),
    ("teamLab Borderless",       "Museum",       "Tokyo",    "⭐ Must-do", 4000, "10:00–19:00",                       True,  "📸 New location in Azabudai Hills (2024). Larger and more immersive than Planets. Book separately."),
    ("Akihabara",                "Neighborhood", "Tokyo",    "🌟 High",    0,    "Always open (shops vary)",          False, "Electronics, anime, manga, retro games, maid cafes. Go on a weekday for a calmer experience."),
    ("Harajuku Takeshita Street","Neighborhood", "Tokyo",    "🌟 High",    0,    "10:00–20:00",                       False, "📸 Wild street fashion, crepe shops, rainbow cotton candy. Very busy on weekends."),
    ("Tokyo Tower",              "Viewpoint",    "Tokyo",    "🌟 High",    1200, "9:00–23:00",                        False, "📸 Iconic landmark. Best viewed from Zojo-ji Temple below, especially at night."),
    ("Tokyo Skytree",            "Viewpoint",    "Tokyo",    "🌟 High",    2100, "10:00–21:00",                       True,  "World's 2nd tallest tower. Book tickets online to skip queues. Tembo Deck (350m) has incredible views."),
    ("Tsukiji Outer Market",     "Market",       "Tokyo",    "⭐ Must-do", 0,    "5:00–14:00",                        False, "📸 Arrive by 8am for fresh sushi breakfast. Try tamagoyaki (egg roll) from Marutake."),
    ("Nakameguro Canal Walk",    "Neighborhood", "Tokyo",    "🌟 High",    0,    "Always open",                       False, "📸 Instagram famous — especially during cherry blossom season. Lined with cafes and boutiques."),
    ("Shimokitazawa",            "Neighborhood", "Tokyo",    "💫 Nice to have", 0,"Always open",                     False, "Bohemian vibe. Vintage shops, live music venues, indie coffee shops. Tokyo's cool neighbourhood."),
    ("Ueno Park",                "Park",         "Tokyo",    "🌟 High",    0,    "Always open",                       False, "Multiple world-class museums, zoo, and famous cherry blossoms. Great for a full day."),
    ("Imperial Palace East Gardens","Park",      "Tokyo",    "🌟 High",    0,    "9:00–16:30, closed Mon & Fri",      False, "Former Edo Castle. Free entry. Beautiful traditional gardens in the city centre."),
    ("Odaiba",                   "Neighborhood", "Tokyo",    "💫 Nice to have",0, "Always open",                     False, "📸 Futuristic waterfront island. Giant Gundam statue (free), teamLab Borderless, Rainbow Bridge views."),
    ("Roppongi Hills Mori Museum","Museum",      "Tokyo",    "🌟 High",    2000, "10:00–22:00",                       False, "📸 Contemporary art + 53rd floor views of Tokyo. One of the best free-ish views in the city."),
    ("Ginza Six",                "Neighborhood", "Tokyo",    "💫 Nice to have",0, "10:30–20:30",                     False, "📸 Rooftop garden with Tokyo Tower views (free). High-end shopping, Tsutaya bookstore inside."),
    ("Yanaka Old Town",          "Neighborhood", "Tokyo",    "💫 Nice to have",0, "Always open",                     False, "Unchanged since pre-war Tokyo. Shotengai shopping street, temples, cats everywhere."),
    ("Mount Takao",              "Day Trip",     "Tokyo",    "💫 Nice to have",0, "Always open",                     False, "45 min from Shinjuku by train. Easy hike to the summit. Mt. Fuji views on clear days."),
    # Kyoto
    ("Fushimi Inari Shrine",     "Shrine",       "Kyoto",    "⭐ Must-do", 0,    "Open 24 hours",                     False, "📸 Tunnel of 10,000 orange torii gates. Go at 5am for mist and no crowds. Full hike: 2–3 hours."),
    ("Arashiyama Bamboo Grove",  "Park",         "Kyoto",    "⭐ Must-do", 0,    "Always open",                       False, "📸 Go before 7:30am. Combine with Tenryu-ji Garden and Okochi Sanso Villa."),
    ("Kinkaku-ji Golden Pavilion","Temple",      "Kyoto",    "⭐ Must-do", 500,  "9:00–17:00",                        False, "📸 Japan's most photographed temple. Buy the o-fuda paper amulet — it's a beautiful souvenir."),
    ("Kiyomizu-dera Temple",     "Temple",       "Kyoto",    "⭐ Must-do", 500,  "6:00–18:00",                        False, "📸 Wooden stage over the hillside, no nails used. Cherry blossoms and autumn leaves are spectacular."),
    ("Gion District",            "Neighborhood", "Kyoto",    "⭐ Must-do", 0,    "Always open",                       False, "📸 Walk Hanamikoji Street at dusk. Best chance to spot geiko (geisha). Don't photograph without asking."),
    ("Nishiki Market",           "Market",       "Kyoto",    "⭐ Must-do", 0,    "9:00–18:00",                        False, "400-year-old covered market. Try yuba (tofu skin), kyomochi rice cakes, and pickled vegetables."),
    ("Philosopher's Path",       "Park",         "Kyoto",    "🌟 High",    0,    "Always open",                       False, "📸 2km canal walk lined with hundreds of cherry trees. Best in late March–early April."),
    ("Tenryu-ji Garden",         "Park",         "Kyoto",    "🌟 High",    500,  "8:30–17:30",                        False, "UNESCO garden in Arashiyama. Combine with bamboo grove — both are within walking distance."),
    ("Nijo Castle",              "Castle",       "Kyoto",    "🌟 High",    1300, "8:45–17:00, closed Tue",            False, "'Nightingale floors' that squeak when walked on — to detect assassins. Spectacular painted rooms."),
    ("Ryoan-ji Rock Garden",     "Temple",       "Kyoto",    "🌟 High",    600,  "8:00–17:00",                        False, "📸 Japan's most famous Zen garden. 15 stones — you can never see all of them from any single point."),
    ("Pontocho Alley",           "Neighborhood", "Kyoto",    "🌟 High",    0,    "Always open (restaurants vary)",    False, "📸 Narrow lantern-lit alley parallel to the Kamogawa. Dinner here is a quintessential Kyoto experience."),
    ("Sanjusangen-do",           "Temple",       "Kyoto",    "💫 Nice to have",600,"8:00–17:00",                     False, "1,001 golden Kannon statues in a row. Extraordinary and unlike anything else in Japan."),
    ("Daitoku-ji Complex",       "Temple",       "Kyoto",    "💫 Nice to have",400,"9:00–16:30",                     False, "Off the tourist trail. 24 sub-temples with extraordinary rock gardens. Very peaceful."),
    ("Fushimi Sake District",    "Neighborhood", "Kyoto",    "💫 Nice to have",0, "Always open",                     False, "📸 Kyoto's sake-brewing district. Tastings at Gekkeikan Okura Sake Museum. Canal is gorgeous at sunset."),
    ("Arashiyama Monkey Park",   "Park",         "Kyoto",    "💫 Nice to have",550,"9:00–16:00",                     False, "Hike 20 min up the hill to feed wild Japanese macaques. Great views of Kyoto from the top."),
    # Osaka
    ("Dotonbori",                "Neighborhood", "Osaka",    "⭐ Must-do", 0,    "Always open",                       False, "📸 Osaka's neon heartbeat. Giant Glico running man, mechanical crab, 3D octopus. Best at night."),
    ("Osaka Castle",             "Castle",       "Osaka",    "🌟 High",    600,  "9:00–17:00",                        False, "Beautiful exterior — especially with cherry blossoms. Museum inside tells the castle's history."),
    ("Kuromon Market",           "Market",       "Osaka",    "🌟 High",    0,    "8:00–18:00",                        False, "'Osaka's Kitchen' — 170 stalls. Eat as you walk: fresh oysters, wagyu skewers, and otoro sushi."),
    ("Shinsekai",                "Neighborhood", "Osaka",    "🌟 High",    0,    "Always open",                       False, "📸 Retro 1950s neighbourhood. Tsutenkaku Tower (¥800). Kushikatsu restaurants everywhere."),
    ("Shinsaibashi & Amerikamura","Neighborhood","Osaka",    "🌟 High",    0,    "11:00–21:00",                       False, "Major shopping artery. Mix of international brands, vintage shops, and street art."),
    ("Harukas 300 Observatory",  "Viewpoint",    "Osaka",    "💫 Nice to have",2000,"9:00–22:00",                    False, "📸 Japan's tallest skyscraper observatory (300m). 360° views including Osaka Bay and distant mountains."),
    ("Universal Studios Japan",  "Theme Park",   "Osaka",    "💫 Nice to have",8600,"Varies",                        True,  "Super Nintendo World is the main draw. Book timed entry for Mario Kart separately — sells out fast."),
    ("Tempozan Ferris Wheel",    "Viewpoint",    "Osaka",    "💫 Nice to have",900,"11:00–22:00",                    False, "📸 One of the world's largest ferris wheels, next to the aquarium. Great night views of Osaka Bay."),
    # Hiroshima & Miyajima
    ("Hiroshima Peace Memorial Museum","Museum", "Hiroshima","⭐ Must-do", 200,  "8:30–18:00",                        False, "One of the most important museums in the world. Deeply moving. Allow 2 full hours."),
    ("Atomic Bomb Dome",         "Viewpoint",    "Hiroshima","⭐ Must-do", 0,    "Always open",                       False, "📸 The most powerful symbol in Hiroshima. Walk around all sides. Visit at dusk when it's lit up."),
    ("Itsukushima Shrine",       "Shrine",       "Hiroshima","⭐ Must-do", 300,  "6:30–18:00",                        False, "📸 The floating torii gate. Check tide times — at high tide it truly appears to float. Iconic Japan shot."),
    ("Miyajima Island",          "Day Trip",     "Hiroshima","⭐ Must-do", 0,    "Always open",                       False, "30-min ferry from Hiroshima. Free-roaming deer. Momiji manju shops everywhere. Stay overnight for the magic."),
    ("Hiroshima Peace Memorial Park","Park",     "Hiroshima","⭐ Must-do", 0,    "Always open",                       False, "Walk the full park: Flame of Peace, Children's Peace Monument, Memorial Cenotaph, and the Dome."),
    # Nara
    ("Todai-ji Temple",          "Temple",       "Nara",     "⭐ Must-do", 800,  "7:30–17:30",                        False, "World's largest wooden building. Giant bronze Buddha (Daibutsu) inside. Approach through Nandaimon Gate."),
    ("Nara Park",                "Park",         "Nara",     "⭐ Must-do", 0,    "Always open",                       False, "📸 1,200 free-roaming deer. Buy shika-senbei (¥200) to feed them. They bow for crackers!"),
    ("Kasuga Taisha Shrine",     "Shrine",       "Nara",     "🌟 High",    500,  "6:00–18:00",                        False, "3,000 stone and bronze lanterns. Magical when lit during Mantoro Lantern Festival (Feb & Aug)."),
    # Hakone
    ("Lake Ashi",                "Viewpoint",    "Hakone",   "⭐ Must-do", 0,    "Always open",                       False, "📸 Best Mt. Fuji views. Take the 'pirate ship' cruise — covered by JR Pass. Clear mornings are best."),
    ("Hakone Open Air Museum",   "Museum",       "Hakone",   "🌟 High",    1600, "9:00–17:00",                        False, "📸 Outstanding outdoor sculpture park. Picasso pavilion inside. Foot bath in the museum grounds."),
    ("Owakudani",                "Viewpoint",    "Hakone",   "🌟 High",    1000, "9:00–17:00",                        False, "Active volcanic valley. Try the famous black eggs (kuro-tamago) — said to add 7 years to your life."),
    # Kamakura
    ("Great Buddha Kotoku-in",   "Temple",       "Kamakura", "⭐ Must-do", 300,  "8:00–17:30",                        False, "📸 13m bronze Buddha sitting outdoors. Walk inside for extra ¥20. Approach via Komachi-dori street."),
    ("Hasedera Temple",          "Temple",       "Kamakura", "🌟 High",    400,  "8:00–17:30",                        False, "📸 Ocean views from the grounds. Beautiful garden. Rows of jizo statues below the main hall."),
    # Other notable
    ("Himeji Castle",            "Castle",       "Other",    "💫 Nice to have",1000,"9:00–17:00",                    False, "📸 Japan's most beautiful castle — 'White Heron Castle'. Day trip from Osaka (1h Shinkansen). Stunning."),
    ("Naoshima Art Island",      "Museum",       "Other",    "💫 Nice to have",0,  "Varies",                          False, "📸 Yayoi Kusama's giant pumpkins on the beach. Chichu Art Museum (Monet). Day trip from Hiroshima or Osaka."),
    ("Kenroku-en Garden",        "Park",         "Kanazawa", "💫 Nice to have",320,"7:00–18:00",                     False, "One of Japan's 3 great gardens. Kanazawa is worth an overnight — samurai and geisha districts."),
]

# ── Restaurants ────────────────────────────────────────────────────────
FOOD = [
    # ── TOKYO ──────────────────────────────────────────────────────────
    # Ramen
    ("Ichiran Ramen",               "Ramen",     "Tokyo", "Ichiran (multiple locations)", "¥",    False,
     "The solo dining booth ramen experience. Customize richness, spice, and noodle firmness. Iconic Japan must-do."),
    ("Ippudo Ramen",                "Ramen",     "Tokyo", "Ippudo Shibuya",               "¥¥",   False,
     "Premium chain with incredible tonkotsu. The Shiromaru Classic is their signature. Usually a queue."),
    ("Afuri Ramen",                 "Ramen",     "Tokyo", "Afuri Harajuku",               "¥¥",   False,
     "📸 Famous for yuzu shio (citrus salt) broth — light and fragrant. Beautiful presentation."),
    ("Fuunji Tsukemen",             "Ramen",     "Tokyo", "Fuunji Shinjuku",              "¥",    False,
     "Best tsukemen (dipping ramen) in Tokyo. Opens 11am, queue forms early. Rich umami broth concentrate."),
    # Sushi
    ("Tsukiji Market Breakfast Sushi","Sushi",   "Tokyo", "Tsukiji Outer Market",         "¥¥",   False,
     "Fresh nigiri for breakfast (arrive by 8am). Try Sushi Dai or Daiwa Sushi — expect a queue. Incredible freshness."),
    ("Sushiro (Conveyor Belt)",     "Sushi",     "Tokyo", "Sushiro (multiple locations)", "¥¥",   False,
     "Japan's most popular kaiten sushi chain. Order premium items via tablet. Great for families."),
    ("Maguro-Donya Miuramisaki-Ko", "Sushi",     "Tokyo", "Shibuya",                      "¥¥¥",  True,
     "Famous for massive tuna platters at good prices. Theatrical and lively. Book ahead."),
    # Tempura & Tonkatsu
    ("Tempura Tsunahachi",          "Tempura",   "Tokyo", "Tsunahachi Shinjuku Honten",   "¥¥",   False,
     "Classic Shinjuku institution since 1923. Counter seating — watch them fry each piece. Set menus excellent value."),
    ("Maisen Tonkatsu",             "Street Food","Tokyo","Maisen Omotesando",             "¥¥",   False,
     "Tokyo's most famous tonkatsu. Located in a converted bathhouse. The hire katsu sandwich is legendary."),
    # Famous/Iconic
    ("Gonpachi Nishi-Azabu",        "Izakaya",   "Tokyo", "Gonpachi Nishi-Azabu",         "¥¥¥",  False,
     "📸 The 'Kill Bill restaurant' that inspired Quentin Tarantino. Multi-story bamboo interior. Must-see atmosphere."),
    ("The City Bakery",             "Café",      "Tokyo", "The City Bakery Aoyama",       "¥¥",   False,
     "📸 NYC-import. Outstanding pretzel croissants and hot chocolate. Photogenic interior. Aoyama's best café."),
    ("Savoy Pizza Motomachi",       "Café",      "Tokyo", "Savoy Motomachi",              "¥¥",   False,
     "Best Neapolitan pizza in Tokyo. Tiny, cash only, no reservations. Queue from 11:30am. Mozzarella is perfect."),
    # Yakitori & Izakaya
    ("Torikizoku Yakitori",         "Yakitori",  "Tokyo", "Torikizoku (chain)",           "¥",    False,
     "All-you-can-order yakitori chain at ¥380/skewer. Great for groups. Lively and fun Japanese izakaya experience."),
    ("Yurakucho Station Yakitori Alley","Yakitori","Tokyo","Under JR tracks, Yurakucho",  "¥¥",   False,
     "📸 Smoky yakitori stalls under the railway tracks. Classic Tokyo izakaya atmosphere. Best on weekday evenings."),
    # Shabu & Wagyu
    ("Shabusen",                    "Shabu-shabu","Tokyo","Shabusen Ginza",               "¥¥¥",  False,
     "Cook wagyu slices in hot broth at your table. Ginza location. Set menus from ¥3,000. Very interactive."),
    ("Gyukatsu Motomura",           "Street Food","Tokyo","Multiple locations",           "¥¥",   False,
     "📸 Beef katsu — rarer and more interesting than tonkatsu. Cook it yourself on a hot stone at your table."),
    # Convenience Store
    ("7-Eleven Egg Salad Sandwich", "Convenience Store","Tokyo","Any 7-Eleven",           "¥",    False,
     "A Japan rite of passage. The egg salad is inexplicably transcendent. Also try the onigiri and hot snacks."),
    ("Lawson Premium Desserts",     "Dessert",   "Tokyo", "Any Lawson",                   "¥",    False,
     "Baumkuchen, cream puffs, strawberry tarts. Convenience store sweets in Japan are genuinely outstanding."),
    # Street Food
    ("Harajuku Crepe (Marion)",     "Street Food","Tokyo","Marion Crepes Harajuku",       "¥",    False,
     "📸 Giant crepes stuffed with fruit, cream, and ice cream. Eat while wandering Takeshita Street."),
    ("Taiyaki Naniwaya",            "Street Food","Tokyo","Naniwaya Sohonten Azabu-Juban","¥",    False,
     "Japan's most famous taiyaki (fish-shaped cake with red bean). This shop has been operating since 1909."),

    # ── KYOTO ──────────────────────────────────────────────────────────
    ("Kikunoi Honten Kaiseki",      "Kaiseki",   "Kyoto", "Kikunoi Honten",               "¥¥¥¥", True,
     "One of Kyoto's most celebrated kaiseki restaurants. 3 Michelin stars. Book 2 months ahead via website."),
    ("Nakamura Tokichi",            "Dessert",   "Kyoto", "Nakamura Tokichi Gion Honten", "¥¥",   False,
     "📸 150-year-old tea house. Matcha parfait is one of Japan's most photogenic desserts. Queue early."),
    ("Nishiki Market Stalls",       "Street Food","Kyoto","Nishiki Market",               "¥",    False,
     "Grilled skewers, kyomochi, pickled vegetables, fresh tofu, tamagoyaki. Eat your way through the whole market."),
    ("Tosuiro Yudofu",              "Kaiseki",   "Kyoto", "Tosuiro Nijo",                 "¥¥¥",  True,
     "Kyoto's classic silken tofu hotpot served in a beautiful setting. Perfect for a cold day."),
    ("Ippudo Kyoto",                "Ramen",     "Kyoto", "Ippudo Kyoto Ekimae",          "¥¥",   False,
     "Excellent branch inside Kyoto Station. Good option if catching the Shinkansen."),
    ("Masutani Ramen",              "Ramen",     "Kyoto", "Masutani",                     "¥",    False,
     "Kyoto-style chicken oil ramen. Dark, rich broth. Classic old-school Kyoto ramen — locals only knew about this."),

    # ── OSAKA ──────────────────────────────────────────────────────────
    ("Ichiran Shinsaibashi",        "Ramen",     "Osaka", "Ichiran Shinsaibashi",         "¥",    False,
     "Same iconic solo booth format. Perfectly located in the heart of Osaka's shopping district."),
    ("Wanaka Takoyaki",             "Takoyaki",  "Osaka", "Wanaka Dotonbori",             "¥",    False,
     "📸 Osaka's signature street food. Crispy outside, molten inside, topped with bonito flakes."),
    ("Mizuno Okonomiyaki",          "Okonomiyaki","Osaka","Mizuno Dotonbori",             "¥¥",   False,
     "Iconic Dotonbori institution for Osaka-style okonomiyaki. The noodle-inside version is unique to Osaka."),
    ("Daruma Kushikatsu",           "Street Food","Osaka","Daruma Shinsekai",             "¥¥",   False,
     "Deep-fried skewers. RULE: Never double-dip the communal sauce. Try everything: lotus root, quail egg, wagyu."),
    ("Kani Doraku",                 "Kaiseki",   "Osaka", "Kani Doraku Dotonbori",        "¥¥¥",  True,
     "📸 Giant mechanical crab outside — the most photographed sign in Osaka. Crab kaiseki inside."),
    ("Imai Honten Udon",            "Udon",      "Osaka", "Imai Honten",                  "¥¥",   False,
     "Osaka's famous kitsune udon (with sweet fried tofu). In business since 1946. Beautiful old interior."),

    # ── HIROSHIMA ──────────────────────────────────────────────────────
    ("Okonomimura Hiroshima-style", "Okonomiyaki","Hiroshima","Okonomimura Building",     "¥¥",   False,
     "📸 6-floor building of okonomiyaki stalls. Hiroshima-style layers noodles AND rice inside. Completely different to Osaka."),
    ("Momiji Manju",                "Dessert",   "Hiroshima","Miyajima Island",           "¥",    False,
     "Hiroshima's most famous souvenir. Maple leaf-shaped cakes in 10+ flavors. Try them fresh and hot."),

    # ── MISC ───────────────────────────────────────────────────────────
    ("Nara Deer Crackers",          "Street Food","Nara",  "Nara Park stalls",            "¥",    False,
     "📸 Buy shika-senbei (¥200) to feed the deer. They've learned to bow for crackers. Pure magic."),
    ("Kissaten Morning Set",        "Café",      "Tokyo", "Hoshino Coffee or local shops","¥¥",   False,
     "Traditional Japanese coffee shop. Thick toast + soft-boiled egg set for ¥700–1,000. Deeply comforting."),
]

# ── Packing list ────────────────────────────────────────────────────────
PACKING = [
    ("Passport (valid 6+ months)",           "📄 Documents",     False, ""),
    ("Travel insurance documents",           "📄 Documents",     False, "Photograph all medical receipts for claims."),
    ("JR Pass voucher",                      "📄 Documents",     True,  "Exchange at JR office on arrival. Buy BEFORE leaving home."),
    ("Hotel confirmation printouts",         "📄 Documents",     False, ""),
    ("Emergency contact card (laminated)",   "📄 Documents",     False, "Hotel addresses in Japanese on reverse side."),
    ("IC Card — Suica or Pasmo",             "💳 Money & Cards", True,  "Works on trains, buses, subways, and konbini nationwide."),
    ("Yen cash ¥70,000+",                    "💳 Money & Cards", True,  "Many small restaurants and shrines are cash-only."),
    ("Credit card (notify bank before trip)","💳 Money & Cards", False, "Mastercard/Visa most widely accepted."),
    ("Backup debit card",                    "💳 Money & Cards", False, "Keep in hotel safe as emergency backup."),
    ("Pocket WiFi or SIM card",              "🔌 Electronics",   True,  "Pre-book online. Pick up at airport arrival lobby."),
    ("Power adapter (Type A — Japan)",       "🔌 Electronics",   True,  "Japan uses Type A (same as USA). AU plugs need adapter."),
    ("Portable charger (10,000mAh+)",        "🔌 Electronics",   False, "You'll drain your phone fast — 20,000+ steps per day."),
    ("Camera + memory cards",               "🔌 Electronics",   False, ""),
    ("Earphones",                            "🔌 Electronics",   False, ""),
    ("Comfortable walking shoes",            "👟 Footwear",      False, "Break them in before you leave. Non-negotiable."),
    ("Slip-on shoes (for temples & ryokan)", "👟 Footwear",      True,  "You remove shoes constantly. No laces is a lifesaver."),
    ("Sandals or flip-flops",               "👟 Footwear",      False, "For onsen facilities and casual days at the ryokan."),
    ("Light layers",                         "👔 Clothing",      False, "Japanese weather is unpredictable. Layers are key."),
    ("Rain jacket / packable poncho",        "👔 Clothing",      False, "Or buy a ¥700 konbini poncho if caught in rain."),
    ("Sun hat",                             "👔 Clothing",      False, ""),
    ("Swimwear",                            "👔 Clothing",      True,  "For onsen with swim areas. Check tattoo policies first."),
    ("Modest clothing for temples",          "👔 Clothing",      True,  "Cover shoulders and knees at major religious sites."),
    ("Small towel / tenugui",               "🧴 Toiletries",    True,  "Onsen may not provide towels. Tenugui dries fast."),
    ("Sunscreen",                            "🧴 Toiletries",    False, ""),
    ("Deodorant",                           "🧴 Toiletries",    True,  "Western brands harder to find. Bring your own."),
    ("Hand sanitizer",                       "🧴 Toiletries",    False, ""),
    ("Medications + prescription copies",   "💊 Health",        False, "Japan has strict customs rules on some medications. Check JNTO website."),
    ("Blister plasters",                     "💊 Health",        False, "You WILL get blisters. Be prepared."),
    ("Antihistamine",                        "💊 Health",        False, "For pollen season (Feb–April)."),
    ("Day backpack (20–25L)",               "🎒 Bag & Gear",    False, "Leave large luggage at hotel on day-trip days."),
    ("Coin purse",                          "🎒 Bag & Gear",    True,  "Japan uses a LOT of coins. Essential."),
    ("Reusable shopping bag",               "🎒 Bag & Gear",    True,  "Plastic bags cost extra at all shops."),
    ("Travel umbrella",                      "🎒 Bag & Gear",    False, "Or buy at konbini if needed."),
    ("Small rubbish bag",                   "🎒 Bag & Gear",    True,  "Trash cans are rare in Japan. Carry your rubbish."),
    ("Luggage locks",                        "🎒 Bag & Gear",    False, ""),
    ("Google Translate Japanese pack (offline)","Misc",          True,  "Download BEFORE boarding. Works without internet for menus, signs."),
    ("Safety Tips app (JNTO)",              "Misc",             True,  "Earthquake and typhoon alerts in English. Free."),
    ("Phrasebook or flashcards",            "Misc",             False, ""),
    ("Travel journal",                       "Misc",             False, ""),
    ("Snacks for the flight",               "Misc",             False, ""),
]

# ── 3 Itineraries ─────────────────────────────────────────────────────
ITIN_7 = [
    (1,"Day 1 — Tokyo: Arrival","2025-04-01","Tokyo","Arrival & first impressions",
     "Land NRT/HND → Narita Express (covered by JR Pass) → Shinjuku hotel check-in",
     "Shinjuku afternoon wander. Omoide Yokocho (Memory Lane) for the atmosphere",
     "Ramen at Ichiran Shinjuku — the solo booth experience. Early night.",8000),
    (2,"Day 2 — Tokyo: Old Town & Tech","2025-04-02","Tokyo","Senso-ji + Akihabara + TeamLab",
     "Senso-ji Temple at 7am before crowds. Nakamise Shopping Street for souvenirs",
     "Tsukiji Outer Market lunch. Akihabara for electronics and anime",
     "TeamLab Planets (pre-booked). Ramen or conveyor sushi near hotel.",22000),
    (3,"Day 3 — Tokyo: Fashion & Nightlife","2025-04-03","Tokyo","Harajuku + Shibuya + Shinjuku",
     "Harajuku Takeshita Street. Meiji Shrine in the forest behind it",
     "Shibuya Scramble crossing. Shibuya Sky observation deck (book ahead). Shopping",
     "Shinjuku Golden Gai for drinks. Gonpachi for dinner if budget allows.",20000),
    (4,"Day 4 — Hakone","2025-04-04","Hakone","Mt. Fuji views & traditional ryokan",
     "Romancecar (Odakyu) to Hakone-Yumoto. Hakone Open Air Museum",
     "Lake Ashi pirate ship cruise. Owakudani volcanic valley (if open)",
     "Ryokan kaiseki dinner. Outdoor onsen under the stars.",45000),
    (5,"Day 5 — Kyoto Arrival","2025-04-05","Kyoto","Torii gates & lantern-lit alleys",
     "Shinkansen to Kyoto (reserve seat — covered by JR Pass). Hotel check-in",
     "Fushimi Inari Shrine — hike as high as you want. Sunset views from the mountain",
     "Gion district walk at dusk. Pontocho Alley dinner.",22000),
    (6,"Day 6 — Kyoto: Icons","2025-04-06","Kyoto","Bamboo, gold & rock gardens",
     "Arashiyama Bamboo Grove at 7am. Tenryu-ji Garden. Monkey Park",
     "Kinkaku-ji Golden Pavilion. Ryoan-ji Rock Garden. Nijo Castle",
     "Nishiki Market stroll. Matcha dessert at Nakamura Tokichi.",24000),
    (7,"Day 7 — Osaka & Departure","2025-04-07","Osaka","Food city finale",
     "Train to Osaka (30 min, JR covered). Dotonbori morning street food",
     "Kuromon Market lunch. Shinsaibashi shopping. Osaka Castle exterior",
     "Kushikatsu at Daruma Shinsekai. Kansai Airport for late flight home.",15000),
]

ITIN_10 = [
    (1,"Day 1 — Tokyo Arrival","2025-04-01","Tokyo","Arrival",
     "Arrive NRT, Narita Express to hotel","Shinjuku explore, Omoide Yokocho","Ichiran ramen",8000),
    (2,"Day 2 — Tokyo: Asakusa & East","2025-04-02","Tokyo","Old Tokyo",
     "Senso-ji Temple (7am!), Nakamise Street","Tsukiji Market, Akihabara","TeamLab Planets (booked)",22000),
    (3,"Day 3 — Tokyo: West Side","2025-04-03","Tokyo","Fashion & culture",
     "Harajuku, Meiji Shrine, Yoyogi Park","Shibuya Scramble, Omotesando","Shinjuku, Golden Gai",18000),
    (4,"Day 4 — Tokyo: Art & Views","2025-04-04","Tokyo","Museums & skyline",
     "teamLab Borderless (booked) or Roppongi Mori Museum","Nakameguro canal walk","Tokyo Tower at night",20000),
    (5,"Day 5 — Hakone","2025-04-05","Hakone","Fuji & onsen",
     "Romancecar to Hakone, Hakone Open Air Museum","Lake Ashi cruise, Owakudani","Ryokan dinner, outdoor onsen",45000),
    (6,"Day 6 — Kyoto Arrival","2025-04-06","Kyoto","Ancient capital",
     "Shinkansen to Kyoto, Fushimi Inari","Gion, Nishiki Market","Pontocho dinner",22000),
    (7,"Day 7 — Kyoto Classics","2025-04-07","Kyoto","Bamboo & temples",
     "Arashiyama Bamboo (7am), Tenryu-ji","Kinkaku-ji, Ryoan-ji, Daitoku-ji","Philosopher's Path at sunset",24000),
    (8,"Day 8 — Nara Day Trip","2025-04-08","Nara","Deer & Buddha",
     "Train to Nara, Todai-ji Temple","Nara Park deer feeding, Kasuga Taisha","Return Kyoto, kaiseki dinner",18000),
    (9,"Day 9 — Osaka","2025-04-09","Osaka","Food city",
     "Train to Osaka, Dotonbori","Kuromon Market, Osaka Castle","Shinsekai kushikatsu, Kani Doraku",20000),
    (10,"Day 10 — Osaka & Departure","2025-04-10","Osaka","Last morning",
     "Shinsaibashi shopping, Harukas 300 Observatory","KIX airport (train from Namba, 70 min)","Fly home — sayonara Japan!",12000),
]

ITIN_14 = [
    (1,"Day 1 — Tokyo Arrival","2025-04-01","Tokyo","Arrival",
     "Arrive NRT, Narita Express, check in Shinjuku area","Shinjuku wander","Omoide Yokocho ramen",8000),
    (2,"Day 2 — Tokyo: Asakusa & Akihabara","2025-04-02","Tokyo","Old Tokyo meets tech",
     "Senso-ji 7am, Nakamise Street, Tsukiji breakfast","Akihabara electronics & manga","TeamLab Planets",22000),
    (3,"Day 3 — Tokyo: Harajuku & Shibuya","2025-04-03","Tokyo","Fashion & pop culture",
     "Harajuku Takeshita, Meiji Shrine","Shibuya Scramble & Sky Deck, Omotesando","Shinjuku Kabukicho, Golden Gai",20000),
    (4,"Day 4 — Tokyo: Art & Waterfront","2025-04-04","Tokyo","Museums & skyline",
     "teamLab Borderless (Azabudai Hills — book ahead)","Nakameguro canal, Ginza Six rooftop","Tokyo Tower at night",22000),
    (5,"Day 5 — Kamakura Day Trip","2025-04-05","Kamakura","Coastal temples",
     "Train to Kamakura (1hr), Great Buddha","Hasedera Temple, coastal walk to Enoshima","Return Tokyo, Nakameguro for dinner",14000),
    (6,"Day 6 — Hakone","2025-04-06","Hakone","Fuji views & onsen",
     "Romancecar to Hakone, Hakone Open Air Museum","Lake Ashi cruise, Owakudani black eggs","Gora Kadan ryokan (top-tier) — outdoor onsen",50000),
    (7,"Day 7 — Kyoto Arrival","2025-04-07","Kyoto","Ancient capital, first look",
     "Shinkansen to Kyoto (reserve seat!). Hotel check-in","Fushimi Inari hike at golden hour","Gion lantern walk, Pontocho dinner",22000),
    (8,"Day 8 — Kyoto: Bamboo & Gold","2025-04-08","Kyoto","The icons",
     "Arashiyama Bamboo Grove 7am, Tenryu-ji, Sagano","Kinkaku-ji, Ryoan-ji Rock Garden","Nijo Castle, Nishiki Market food",24000),
    (9,"Day 9 — Kyoto: Hidden Gems","2025-04-09","Kyoto","Off the beaten path",
     "Daitoku-ji temple complex (quiet, extraordinary)","Sanjusangen-do, Kiyomizu-dera at dusk","Fushimi Sake District, sunset on the canal",22000),
    (10,"Day 10 — Nara Day Trip","2025-04-10","Nara","Deer & giant Buddha",
     "Train to Nara, Todai-ji, Nara Park deer","Kasuga Taisha lanterns, Naramachi old town","Return Kyoto, kaiseki dinner",18000),
    (11,"Day 11 — Osaka Arrival","2025-04-11","Osaka","Food city begins",
     "Train to Osaka (30 min), Dotonbori lunch","Osaka Castle, Kuromon Market","Shinsekai kushikatsu at Daruma",20000),
    (12,"Day 12 — Osaka Deep Dive","2025-04-12","Osaka","Markets & shopping",
     "Kuromon Market 8am (freshest produce), Amerika-mura","Shinsaibashi, Harukas 300 Observatory","Kani Doraku (book ahead), Dotonbori night",20000),
    (13,"Day 13 — Hiroshima & Miyajima","2025-04-13","Hiroshima","History & island shrine",
     "Shinkansen to Hiroshima, Peace Memorial Museum & Park","Ferry to Miyajima, Itsukushima floating torii, Mount Misen","Momiji manju, okonomiyaki dinner, overnight or return",22000),
    (14,"Day 14 — Osaka Departure","2025-04-14","Osaka","Final morning",
     "Last breakfast, final souvenir run at Shinsaibashi","KIX airport duty-free shopping","Fly home. Japan will call you back.",10000),
]

# ══════════════════════════════════════════════════════════════════════
# BUILD
# ══════════════════════════════════════════════════════════════════════

def build():
    # ── 1. Clear old blocks ────────────────────────────────────────────
    print("🗑️  Clearing old blocks...")
    r = requests.get(f"https://api.notion.com/v1/blocks/{FULL_PAGE_ID}/children?page_size=100",
                     headers=HEADERS)
    for b in r.json()["results"]:
        if b["type"] != "child_database":
            api("delete", f"blocks/{b['id']}")

    # ── 2. Update page ─────────────────────────────────────────────────
    api("patch", f"pages/{FULL_PAGE_ID}", {
        "icon": {"type": "emoji", "emoji": "⭐"},
        "cover": {"type": "external", "external": {
            "url": "https://images.unsplash.com/photo-1528360983277-13d401cdc186?w=1500"}},
        "properties": {"title": {"title": [{"text": {"content": "⭐ Japan Travel Planner — Full ($19)"}}]}},
    })
    print("  ✅ Page updated")

    # ── 3. Dashboard blocks ────────────────────────────────────────────
    print("🎨  Building card dashboard...")
    blocks = [
        callout([
            tx("⭐  Full Template — Premium Edition\n", bold=True),
            tx("64 curated spots  ·  35 restaurants  ·  15 hotels  ·  3 complete itineraries  ·  41-item packing list\n"),
            tx("Duplicate this page → customize dates → start exploring Japan.", italic=True),
        ], emoji="🗾", color="purple_background"),
        sp(),
        columns(
            [stat_card("🗓️", "Trip Duration",  "Up to 14 days",  "yellow_background")],
            [stat_card("🏨", "Hotels Included","15 hotels / ryokan","blue_background")],
            [stat_card("📍", "Spots Curated",  "64 across Japan", "orange_background")],
            [stat_card("📅", "Itineraries",    "7 / 10 / 14 day", "green_background")],
        ),
        sp(), div(),

        h2("🗺️   Your Planning Hub"),
        para([tx("Click any card to open the database. All 8 are pre-filled and ready to customize.",
                 italic=True, color="gray")]),
        sp(),
        columns(
            [db_card("📅","Itinerary Planner",
                     "3 complete routes (7/10/14-day) pre-filled. Morning, afternoon & evening slots.",
                     DB["itinerary"],"blue_background")],
            [db_card("📍","Spots & Attractions",
                     "64 spots across Tokyo, Kyoto, Osaka, Hiroshima, Nara & Hakone with tips.",
                     DB["spots"],"orange_background")],
            [db_card("🏨","Accommodation Tracker",
                     "15 hotels & ryokans pre-loaded — from budget Dormy Inn to Park Hyatt & Ritz-Carlton.",
                     DB["accommodation"],"purple_background")],
        ), sp(),
        columns(
            [db_card("💴","Budget Tracker",
                     "Log expenses in ¥. Auto-converts to USD & AUD. Filter by city or category.",
                     DB["budget"],"green_background")],
            [db_card("🚄","Transport Planner",
                     "Pre-filled routes. JR Pass coverage tracking. Booking reminders.",
                     DB["transport"],"red_background")],
            [db_card("🍜","Food Bucket List",
                     "35 restaurants — from Ichiran ramen to Kani Doraku. Reservation flags included.",
                     DB["food"],"yellow_background")],
        ), sp(),
        columns(
            [db_card("🛍️","Shopping List",
                     "Must-buy items with estimated costs and shop names.",
                     DB["shopping"],"pink_background")],
            [db_card("🧳","Packing List",
                     "41-item Japan-specific checklist. Filter Packed? = Unchecked to see what's left.",
                     DB["packing"],"gray_background")],
            [sp()],
        ),
        sp(), div(),

        h2("🚀   How to Use This Template"),
        sp(),
        columns(
            [callout([
                tx("1. Duplicate\n", bold=True),
                tx("Click ···  → Duplicate.\n\n"),
                tx("Everything — all databases and data — copies to your workspace instantly."),
            ], emoji="📋", color="blue_background")],
            [callout([
                tx("2. Pick Your Itinerary\n", bold=True),
                tx("Open Itinerary Planner → filter by Day # 1–7, 1–10, or 1–14.\n\n"),
                tx("Edit dates to match your actual travel dates."),
            ], emoji="📅", color="green_background")],
            [callout([
                tx("3. Customize & Go\n", bold=True),
                tx("Update hotels, swap spots, add your own restaurants.\n\n"),
                tx("Use Budget Tracker during the trip — log as you spend."),
            ], emoji="✈️", color="orange_background")],
        ),
        sp(), div(),

        h2("🏨   Hotel Highlights (Pre-loaded)"),
        sp(),
        columns(
            [callout([
                tx("Tokyo\n", bold=True),
                tx("· Park Hyatt (Lost in Translation)\n"),
                tx("· Andaz Toranomon Hills (rooftop pool)\n"),
                tx("· Hotel Gracery (Godzilla rooftop)\n"),
                tx("· Sequence Miyashita Park (Shibuya views)\n"),
                tx("· Dormy Inn Asakusa (onsen + free ramen)"),
            ], emoji="🗼", color="red_background")],
            [callout([
                tx("Kyoto & Hakone\n", bold=True),
                tx("· The Ritz-Carlton Kyoto\n"),
                tx("· HOTEL THE MITSUI KYOTO\n"),
                tx("· Ace Hotel Kyoto\n"),
                tx("· Noku Kyoto (on the Kamogawa)\n"),
                tx("· Gora Kadan (former Imperial villa ryokan)"),
            ], emoji="⛩️", color="purple_background")],
            [callout([
                tx("Osaka & Hiroshima\n", bold=True),
                tx("· The St. Regis Osaka\n"),
                tx("· Conrad Osaka\n"),
                tx("· Cross Hotel Osaka (great value)\n"),
                tx("· Dormy Inn Namba (onsen + free ramen)\n"),
                tx("· Sheraton Grand Hiroshima"),
            ], emoji="🦀", color="orange_background")],
        ),
        sp(), div(),

        h2("🍜   Restaurant Highlights (Pre-loaded)"),
        sp(),
        columns(
            [callout([
                tx("Can't-miss Tokyo\n", bold=True),
                tx("· Ichiran Ramen (solo booths)\n"),
                tx("· Gonpachi (the Kill Bill restaurant)\n"),
                tx("· Tsukiji breakfast sushi\n"),
                tx("· Tempura Tsunahachi Shinjuku\n"),
                tx("· Yurakucho Yakitori Alley"),
            ], emoji="🍜", color="red_background")],
            [callout([
                tx("Kyoto & Osaka\n", bold=True),
                tx("· Kikunoi (3 Michelin stars kaiseki)\n"),
                tx("· Nakamura Tokichi (matcha parfait)\n"),
                tx("· Wanaka takoyaki Dotonbori\n"),
                tx("· Kani Doraku (giant crab restaurant)\n"),
                tx("· Daruma kushikatsu Shinsekai"),
            ], emoji="🦐", color="yellow_background")],
            [callout([
                tx("📸 Instagrammable Picks\n", bold=True),
                tx("· Afuri yuzu ramen (photogenic bowl)\n"),
                tx("· Nakamura Tokichi matcha parfait\n"),
                tx("· Gonpachi bamboo interior\n"),
                tx("· Okonomimura Hiroshima\n"),
                tx("· Gyukatsu Motomura (hot stone wagyu)"),
            ], emoji="📸", color="pink_background")],
        ),
        sp(), div(),

        h2("💡   Japan Tips"),
        sp(),
        columns(
            [callout([tx("Cash is King\n",bold=True),
                      tx("¥70,000+ in cash minimum. 7-Eleven ATMs work for international cards.")],
                     emoji="💴",color="yellow_background")],
            [callout([tx("JR Pass Before You Fly\n",bold=True),
                      tx("Cannot be bought in Japan. Order online, exchange voucher at JR office on arrival.")],
                     emoji="🚄",color="blue_background")],
            [callout([tx("Book These Early\n",bold=True),
                      tx("teamLab (both), Kikunoi kaiseki, Gora Kadan ryokan, popular ramen (dinner time).")],
                     emoji="📅",color="red_background")],
        ),
        sp(),
        columns(
            [callout([tx("No Tipping\n",bold=True),
                      tx("Never. Great service is standard. Tipping can be seen as rude.")],
                     emoji="🙅",color="gray_background")],
            [callout([tx("Suica IC Card\n",bold=True),
                      tx("Get one at the airport. Use on trains, buses, and convenience stores everywhere.")],
                     emoji="🚇",color="gray_background")],
            [callout([tx("Slip-On Shoes\n",bold=True),
                      tx("You remove shoes at temples, ryokans, and restaurants constantly.")],
                     emoji="👟",color="gray_background")],
        ),
        sp(), div(),

        h2("📂   Databases"),
        para([tx("Your 8 pre-filled databases live below. Scroll down or use the cards above.",
                 italic=True, color="gray")]),
        sp(),
    ]

    add_blocks(FULL_PAGE_ID, blocks)
    print("  ✅ Dashboard design applied")

    # ── 4. Clear & repopulate databases ────────────────────────────────
    # Clear existing data from all DBs first
    print("🗑️  Clearing existing database rows...")
    for db_name, db_id in DB.items():
        r = requests.get(f"https://api.notion.com/v1/databases/{db_id}/query",
                         headers=HEADERS, json={})
        pages = r.json().get("results", [])
        for p in pages:
            api("delete", f"blocks/{p['id']}")
        if pages:
            print(f"  Cleared {len(pages)} rows from {db_name}")

    # Hotels → Accommodation
    print(f"🏨  Adding {len(HOTELS)} hotels...")
    for name, typ, city, ci, co, ppn, status, notes in HOTELS:
        add_row(DB["accommodation"], {
            "Name":               {"title":[{"text":{"content":name}}]},
            "Type":               pv_sel(typ),
            "City":               pv_sel(city),
            "Check-in":           pv_date(ci),
            "Check-out":          pv_date(co),
            "Price per Night (¥)":pv_num(ppn),
            "Booking Status":     pv_sel(status),
            "Notes":              pv_txt(notes),
        })

    # Spots
    print(f"📍  Adding {len(SPOTS)} spots...")
    for name, cat, city, pri, fee, hours, booking, tips in SPOTS:
        add_row(DB["spots"], {
            "Name":             pv_title(name),
            "Category":         pv_sel(cat),
            "City":             pv_sel(city),
            "Status":           pv_sel("💭 Want to Visit"),
            "Priority":         pv_sel(pri),
            "Entry Fee (¥)":    pv_num(fee),
            "Opening Hours":    pv_txt(hours),
            "Booking Required?":pv_chk(booking),
            "Tips":             pv_txt(tips),
        })

    # Food
    print(f"🍜  Adding {len(FOOD)} restaurants...")
    for dish, cuisine, city, restaurant, price, resv, notes in FOOD:
        add_row(DB["food"], {
            "Dish / Restaurant": pv_title(dish),
            "Cuisine":           pv_sel(cuisine),
            "City":              pv_sel(city),
            "Restaurant Name":   pv_txt(restaurant),
            "Tried?":            pv_chk(False),
            "Price Range":       pv_sel(price),
            "Reservation Needed?":pv_chk(resv),
            "Notes":             pv_txt(notes),
        })

    # Packing
    print(f"🧳  Adding {len(PACKING)} packing items...")
    for item, cat, jp, notes in PACKING:
        row = {"Item":pv_title(item),"Category":pv_sel(cat),
               "Packed?":pv_chk(False),"Japan-specific?":pv_chk(jp)}
        if notes: row["Notes"] = pv_txt(notes)
        add_row(DB["packing"], row)

    # Itineraries (3 complete routes)
    print("📅  Adding 3 itineraries (7 / 10 / 14 day)...")
    for itins in [ITIN_7, ITIN_10, ITIN_14]:
        for num, day, dt, city, theme, morn, aft, eve, budget in itins:
            add_row(DB["itinerary"], {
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

    # Budget samples
    print("💴  Adding budget rows...")
    for item, cat, amt in [
        ("Return flights",    "✈️ Flights",    120000),
        ("JR Pass 14-day",    "🚄 Transport",   50000),
        ("Pocket WiFi 14days","📶 Connectivity",10500),
    ]:
        add_row(DB["budget"], {"Item":pv_title(item),"Category":pv_sel(cat),
                               "Amount (¥)":pv_num(amt),"Paid?":pv_chk(False)})

    # Transport samples
    print("🚄  Adding transport rows...")
    for route, frm, to, typ, cost, jr, booking in [
        ("NRT Airport → Shinjuku",       "Narita T1",     "Shinjuku",     "Airport Express", 3070, True,  False),
        ("Tokyo → Kyoto (Shinkansen)",   "Tokyo Station", "Kyoto Station","Shinkansen",      0,    True,  True),
        ("Kyoto → Osaka",                "Kyoto Station", "Osaka Umeda",  "Local Train",     0,    True,  False),
        ("Osaka → Hiroshima",            "Shin-Osaka",    "Hiroshima",    "Shinkansen",      0,    True,  False),
        ("Hiroshima → Miyajima (Ferry)", "Hiroshima Port","Miyajima",     "Ferry",           200,  False, False),
    ]:
        add_row(DB["transport"], {
            "Route":            pv_title(route),
            "From":             pv_txt(frm),
            "To":               pv_txt(to),
            "Type":             pv_sel(typ),
            "Cost (¥)":         pv_num(cost),
            "JR Pass Covered?": pv_chk(jr),
            "Booking Required?":pv_chk(booking),
            "Booked?":          pv_chk(False),
        })

    # Shopping
    print("🛍️  Adding shopping rows...")
    for item, cat, shop, cost, note in [
        ("Shiseido Ultimune serum",     "Cosmetics / Skincare", "Matsumoto Kiyoshi",8000,"Tax-free with passport. 30–40% cheaper than overseas."),
        ("Japanese Kit Kat assortment", "Food / Snacks",        "Don Quijote",      2000,"Matcha, sake, wasabi flavors. Perfect omiyage gift."),
        ("Muji travel organizer",       "Fashion",              "Muji",             3000,""),
        ("Itoya Ginza stationery",      "Books / Stationery",   "Itoya Ginza",      3000,"12-floor stationery paradise. Washi tape, pens, notebooks."),
        ("Nintendo Switch game (JP ver)","Electronics",         "Yodobashi Akihabara",6000,"Some JP-only titles not available overseas."),
        ("DHC skincare set",            "Cosmetics / Skincare", "DHC Flagship",     4000,"Japanese pharmacy skincare. Outstanding quality."),
    ]:
        add_row(DB["shopping"], {
            "Item":               pv_title(item),
            "Category":           pv_sel(cat),
            "Shop / Brand":       pv_txt(shop),
            "Estimated Cost (¥)": pv_num(cost),
            "Bought?":            pv_chk(False),
            "Notes":              pv_txt(note),
        })

    print(f"\n🎉 Full Template ($19) ready!")
    print(f"   → notion.so/{FULL_PAGE_ID.replace('-','')}")


if __name__ == "__main__":
    if not TOKEN:
        print("❌ Set NOTION_TOKEN"); sys.exit(1)
    build()
