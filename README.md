# Japan Travel Planner — Notion Workspace Builder

Automatically creates a complete Japan travel planning workspace in Notion using the Notion API.

## What it builds

8 full-page databases with all properties, relations, and sample data:

| Database | Contents |
|---|---|
| 📅 Itinerary Planner | Day-by-day plan with morning/afternoon/evening slots |
| 📍 Spots & Attractions | Master list of places to visit, filterable by city/status |
| 🏨 Accommodation Tracker | Hotels/ryokans with auto-calculated total cost |
| 💴 Budget Tracker | Expenses in ¥ with automatic USD/AUD conversion |
| 🚄 Transport Planner | Every journey with JR Pass coverage tracking |
| 🍜 Food Bucket List | Must-eat dishes and restaurants to check off |
| 🛍️ Shopping List | Things to buy with estimated costs |
| 🧳 Packing List | Japan-specific checklist (15 items pre-filled) |

## Setup

### 1. Install dependencies

```bash
pip install requests
```

### 2. Create a Notion Integration

1. Go to [notion.so/my-integrations](https://www.notion.so/my-integrations)
2. Click **+ New integration**
3. Name it (e.g. "Japan Planner Builder"), select your workspace
4. Copy the **Internal Integration Secret**

### 3. Create a parent page in Notion

1. Create a new blank page in Notion (e.g. "🗾 Japan Travel Planner")
2. Click **...** → **Connections** → Add your integration
3. Click **Share** → **Copy link**
4. The page ID is the last 32 characters of the URL

### 4. Run the script

```bash
export NOTION_TOKEN=your_integration_secret_here
python build_notion.py your_parent_page_id
```

The script takes ~2 minutes to run (rate limiting between API calls).

## Relations

The Itinerary Planner is connected to:
- 📍 Spots & Attractions (which spots are visited each day)
- 🏨 Accommodation Tracker (where you're staying each night)
- 🚄 Transport Planner (which journeys happen each day)

## Formulas

- **Accommodation → Nights**: auto-calculated from check-in/check-out dates
- **Accommodation → Total Cost**: Nights × Price per Night
- **Budget → Amount (USD)**: Amount (¥) ÷ 150
- **Budget → Amount (AUD)**: Amount (¥) ÷ 97
