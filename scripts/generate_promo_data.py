#!/usr/bin/env python3
"""Generate Supergoop seasonal promo datasets with retail-native schema.
All datasets meet or exceed existing row counts.
"""

import csv
import json
import random
from datetime import date, timedelta

random.seed(42)
DATA_DIR = "data"

CHANNELS = ["sephora", "ulta", "target", "amazon", "dtc"]
CHANNEL_GROUP = {
    "sephora": "prestige",
    "ulta": "prestige",
    "dtc": "prestige",
    "target": "mass",
    "amazon": "mass",
}

EVENT_WEEKS = {
    "sephora": [4, 12, 18],
    "ulta": [5, 13, 19],
    "target": [6, 14, 20],
    "amazon": [7, 15, 21],
    "dtc": [3, 11, 17],
}

START_DATE = date(2025, 3, 2)
WEEKS = 160

# ---------------------------------------------------------------------------
# customers.csv (retail-native columns)
# ---------------------------------------------------------------------------
customer_rows = []
for i in range(50000):
    channel = random.choice(CHANNELS)
    group = CHANNEL_GROUP[channel]
    acq_date = START_DATE + timedelta(days=random.randint(0, WEEKS * 7))
    tenure_days = random.randint(30, 900)
    tenure_months = round(tenure_days / 30, 1)
    engagement = round(random.uniform(0.2, 0.95), 3)
    active_days = random.randint(4, 24)
    units_30d = round(random.uniform(2, 18), 1)
    sku_variety = random.randint(2, 16)
    churned = random.random() < 0.18
    churn_date = ""
    if churned:
        churn_date = (acq_date + timedelta(days=random.randint(30, 400))).isoformat()
    current_price = 5.99 if group == "mass" else 9.99
    is_active = not churned

    customer_rows.append({
        "customer_id": f"CUST_{i:06d}",
        "first_purchase_date": acq_date.isoformat(),
        "channel_group": group,
        "sales_channel": channel,
        "device_type": random.choice(["mobile", "desktop", "tablet"]),
        "age_group": random.choice(["18-24", "25-34", "35-44", "45-54", "55+"])
        ,
        "tenure_days": tenure_days,
        "tenure_months": tenure_months,
        "engagement_score": engagement,
        "active_days_30d": active_days,
        "units_30d": units_30d,
        "sku_variety_30d": sku_variety,
        "churned": str(churned),
        "churn_date": churn_date,
        "current_price": current_price,
        "is_active": str(is_active)
    })

with open(f"{DATA_DIR}/customers.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(customer_rows[0].keys()))
    writer.writeheader()
    writer.writerows(customer_rows)

# ---------------------------------------------------------------------------
# channel_weekly.csv (retail-native weekly KPIs)
# ---------------------------------------------------------------------------
weekly_rows = []
for w in range(WEEKS):
    week_date = START_DATE + timedelta(days=7 * w)
    cycle_week = (w % 20) + 1
    for group in ["mass", "prestige"]:
        season_index = 1.0 + 0.15 * (1 if cycle_week in [4, 5, 6] else 0)
        price = 5.99 if group == "mass" else 9.99
        active = random.randint(12000, 28000) if group == "mass" else random.randint(9000, 21000)
        new_customers = int(active * random.uniform(0.02, 0.05) * season_index)
        churned_customers = int(active * random.uniform(0.02, 0.04))
        net_adds = new_customers - churned_customers
        churn_rate = round(churned_customers / active, 3)
        revenue = round(active * price * season_index, 2)
        arpu = round(revenue / active, 2)
        weekly_rows.append({
            "week_start": week_date.isoformat(),
            "channel_group": group,
            "active_customers": active,
            "new_customers": new_customers,
            "churned_customers": churned_customers,
            "net_adds": net_adds,
            "churn_rate": churn_rate,
            "price": price,
            "revenue": revenue,
            "arpu": arpu
        })

with open(f"{DATA_DIR}/channel_weekly.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(weekly_rows[0].keys()))
    writer.writeheader()
    writer.writerows(weekly_rows)

# ---------------------------------------------------------------------------
# season_calendar.csv (season phases + demand index)
# ---------------------------------------------------------------------------
season_rows = []
for w in range(WEEKS):
    week_date = START_DATE + timedelta(days=7 * w)
    cycle_week = (w % 20) + 1
    if cycle_week <= 5:
        phase = "start"
        demand_index = round(0.9 + cycle_week * 0.04, 2)
    elif cycle_week <= 15:
        phase = "in_season"
        demand_index = round(1.1 + (cycle_week - 5) * 0.02, 2)
    else:
        phase = "late"
        demand_index = round(1.0 - (cycle_week - 15) * 0.03, 2)
    season_rows.append({
        "week_start": week_date.isoformat(),
        "season_phase": phase,
        "demand_index": demand_index
    })

with open(f"{DATA_DIR}/season_calendar.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(season_rows[0].keys()))
    writer.writeheader()
    writer.writerows(season_rows)

# ---------------------------------------------------------------------------
# price_calendar.csv (retail-native promo cadence)
# ---------------------------------------------------------------------------
pricing_rows = []
for w in range(WEEKS):
    week_date = START_DATE + timedelta(days=7 * w)
    cycle_week = (w % 20) + 1
    for group in ["mass", "prestige"]:
        list_price = 5.99 if group == "mass" else 9.99
        promo_flag = cycle_week in [6, 7, 14, 15]
        promo_discount_pct = 0.1 if promo_flag and group == "mass" else (0.05 if promo_flag else 0.0)
        effective_price = round(list_price * (1 - promo_discount_pct), 2)
        price_changed = promo_flag
        price_change_pct = round((effective_price - list_price) / list_price * 100, 2)
        pricing_rows.append({
            "week_start": week_date.isoformat(),
            "channel_group": group,
            "list_price": list_price,
            "promo_flag": str(promo_flag),
            "promo_discount_pct": promo_discount_pct,
            "effective_price": effective_price,
            "price_changed": str(price_changed),
            "price_change_pct": price_change_pct
        })

with open(f"{DATA_DIR}/price_calendar.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(pricing_rows[0].keys()))
    writer.writeheader()
    writer.writerows(pricing_rows)

# ---------------------------------------------------------------------------
# market_signals.csv (competitor + macro signals)
# ---------------------------------------------------------------------------
external_rows = []
for w in range(WEEKS):
    week_date = START_DATE + timedelta(days=7 * w)
    comp_a = round(random.uniform(24, 42), 2)
    comp_b = round(random.uniform(22, 40), 2)
    comp_c = round(random.uniform(20, 38), 2)
    avg_comp = round((comp_a + comp_b + comp_c) / 3, 2)
    promo_flag = 1 if (w % 20) in [6, 7, 14, 15] else 0
    external_rows.append({
        "week_start": week_date.isoformat(),
        "competitor_price_a": comp_a,
        "competitor_price_b": comp_b,
        "competitor_price_c": comp_c,
        "competitor_avg_price": avg_comp,
        "competitor_promo_flag": promo_flag,
        "macro_cpi": round(random.uniform(295, 305), 2),
        "consumer_sentiment": round(random.uniform(95, 115), 2),
        "unemployment_rate": round(random.uniform(3.4, 4.3), 2)
    })

with open(f"{DATA_DIR}/market_signals.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(external_rows[0].keys()))
    writer.writeheader()
    writer.writerows(external_rows)

# ---------------------------------------------------------------------------
# social_signals.csv (social listening proxy)
# ---------------------------------------------------------------------------
marketing_rows = []
for w in range(WEEKS):
    week_date = START_DATE + timedelta(days=7 * w)
    spike = 1.3 if (w % 20) in [3, 4, 5] else 1.0
    paid_social = round(random.uniform(25000, 52000) * spike, 2)
    paid_search = round(random.uniform(18000, 36000), 2)
    display = round(random.uniform(12000, 26000), 2)
    tv = round(random.uniform(8000, 20000), 2)
    other = round(random.uniform(4000, 9000), 2)
    total = round(paid_social + paid_search + display + tv + other, 2)
    marketing_rows.append({
        "week_start": week_date.isoformat(),
        "total_social_spend": total,
        "paid_social": paid_social,
        "paid_search": paid_search,
        "display": display,
        "tv": tv,
        "other": other
    })

with open(f"{DATA_DIR}/social_signals.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(marketing_rows[0].keys()))
    writer.writeheader()
    writer.writerows(marketing_rows)

# ---------------------------------------------------------------------------
# retail_events.csv (explicit promo + competitor events)
# ---------------------------------------------------------------------------
event_rows = []
for i, channel in enumerate(CHANNELS, start=1):
    for week in EVENT_WEEKS[channel]:
        event_rows.append({
            "event_id": f"EVT_{i:03d}_{week:02d}",
            "week_start": (START_DATE + timedelta(days=7 * (week - 1))).isoformat(),
            "event_type": "Retail Event",
            "channel_group": CHANNEL_GROUP[channel],
            "affected_channel": channel,
            "price_before": 0,
            "price_after": 0,
            "promo_id": "PROMO_EVENT",
            "promo_discount_pct": 0.1,
            "notes": f"{channel} seasonal promotion week",
            "validation_window": "clean"
        })

for week in [6, 7, 14, 15]:
    event_rows.append({
        "event_id": f"EVT_COMP_{week:02d}",
        "week_start": (START_DATE + timedelta(days=7 * (week - 1))).isoformat(),
        "event_type": "Competitor Price Drop",
        "channel_group": "all",
        "affected_channel": "all",
        "price_before": 0,
        "price_after": 0,
        "promo_id": "COMP_DROP",
        "promo_discount_pct": 0.0,
        "notes": "Competitive set drops price on key SKUs",
        "validation_window": "clean"
    })

for week in [5, 9, 16, 20, 24, 28, 32, 36, 40]:
    event_rows.append({
        "event_id": f"EVT_SOC_{week:02d}",
        "week_start": (START_DATE + timedelta(days=7 * (week - 1))).isoformat(),
        "event_type": "Social Spike",
        "channel_group": "all",
        "affected_channel": "all",
        "price_before": 0,
        "price_after": 0,
        "promo_id": "SOCIAL_SPIKE",
        "promo_discount_pct": 0.0,
        "notes": "Social lift in demand due to influencer activity",
        "validation_window": "confounded"
    })

for week in [18, 22, 26, 30]:
    event_rows.append({
        "event_id": f"EVT_MKD_{week:02d}",
        "week_start": (START_DATE + timedelta(days=7 * (week - 1))).isoformat(),
        "event_type": "Markdown Start",
        "channel_group": "all",
        "affected_channel": "all",
        "price_before": 0,
        "price_after": 0,
        "promo_id": "MARKDOWN",
        "promo_discount_pct": 0.2,
        "notes": "Late-season markdown to clear inventory",
        "validation_window": "confounded"
    })

with open(f"{DATA_DIR}/retail_events.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(event_rows[0].keys()))
    writer.writeheader()
    writer.writerows(event_rows)

# ---------------------------------------------------------------------------
# segments.csv + segment_kpis.csv (retail naming)
# ---------------------------------------------------------------------------
acquisition_segments = [
    "habitual_streamers", "content_anchored_viewers", "at_risk_lapsers", "promo_only_users", "dormant_subscribers"
]
engagement_segments = [
    "ad_value_seekers", "ad_tolerant_upgraders", "ad_free_loyalists", "price_triggered_downgraders", "tvod_inclined_buyers"
]
monetization_segments = [
    "platform_bundled_acquirers", "tvod_to_svod_converters", "content_triggered_buyers", "deal_responsive_acquirers", "value_perception_buyers"
]

segment_rows = []
for i in range(6700):
    cust_id = f"CUST{str(i+1).zfill(6)}"
    group = random.choice(["mass", "prestige"])
    acq = random.choice(acquisition_segments)
    eng = random.choice(engagement_segments)
    mon = random.choice(monetization_segments)
    segment_rows.append({
        "customer_id": cust_id,
        "channel_group": group,
        "acquisition_segment": acq,
        "engagement_segment": eng,
        "monetization_segment": mon,
        "segment_key": f"{acq}|{eng}|{mon}"
    })

with open(f"{DATA_DIR}/segments.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(segment_rows[0].keys()))
    writer.writeheader()
    writer.writerows(segment_rows)

segment_kpis = []
for acq in acquisition_segments:
    for eng in engagement_segments:
        for mon in monetization_segments:
            for group in ["mass", "prestige"]:
                segment_kpis.append({
                    "segment_key": f"{acq}|{eng}|{mon}",
                    "channel_group": group,
                    "customer_count": random.randint(300, 1200),
                    "avg_churn_rate": round(random.uniform(0.08, 0.25), 3),
                    "avg_order_value": round(random.uniform(18.0, 42.0), 2),
                    "avg_units": round(random.uniform(1.2, 3.6), 1),
                    "avg_cac": round(random.uniform(4.0, 12.0), 2)
                })

with open(f"{DATA_DIR}/segment_kpis.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(segment_kpis[0].keys()))
    writer.writeheader()
    writer.writerows(segment_kpis)

# ---------------------------------------------------------------------------
# metadata.json
# ---------------------------------------------------------------------------
metadata = {
    "customers.csv": "Customer-level records with channel group and sales channel labels.",
    "channel_weekly.csv": "Weekly KPIs by channel group (mass vs prestige).",
    "season_calendar.csv": "Season phases and demand index for the promo year.",
    "price_calendar.csv": "Promo cadence and effective price by channel group.",
    "market_signals.csv": "Competitor and macro signals aligned to season.",
    "social_signals.csv": "Social listening proxy signals (spend spikes).",
    "retail_events.csv": "Retail events and competitive price moves by channel.",
    "segments.csv": "Behavioral segments mapped to channel group.",
    "segment_kpis.csv": "Segment KPIs (order value, units, CAC).",
}

with open(f"{DATA_DIR}/metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

print("Retail-native datasets generated.")
