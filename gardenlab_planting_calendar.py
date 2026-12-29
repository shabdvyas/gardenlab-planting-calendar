"""GardenLab Planting Calendar - sowing windows from frost dates."""
from dataclasses import dataclass
from datetime import date, timedelta

@dataclass
class Crop:
    name: str
    kind: str
    indoor_weeks_before_frost: int | None
    direct_weeks_after_frost: int | None
    days_to_harvest: int
    soil_temp_min_c: float

CROPS = [
    Crop("Tomato", "vegetable", 6, None, 75, 16),
    Crop("Pepper", "vegetable", 8, None, 80, 18),
    Crop("Cucumber", "vegetable", None, 1, 55, 18),
    Crop("Carrot", "vegetable", None, -2, 70, 7),
    Crop("Lettuce", "vegetable", 4, -3, 45, 5),
    Crop("Peas", "vegetable", None, -4, 60, 5),
    Crop("Beans", "vegetable", None, 1, 55, 16),
    Crop("Basil", "herb", 6, 2, 40, 18),
    Crop("Coriander", "herb", None, -2, 45, 10),
    Crop("Marigold", "flower", 6, 1, 50, 15),
    Crop("Sunflower", "flower", None, 1, 80, 12),
    Crop("Pumpkin", "vegetable", 3, 2, 100, 18),
]

def sowing_dates(crop: Crop, last_frost: date) -> dict:
    """Return indoor, direct-sow and harvest dates for a crop."""
    out = {}
    if crop.indoor_weeks_before_frost is not None:
        out["start_indoors"] = last_frost - timedelta(weeks=crop.indoor_weeks_before_frost)
    if crop.direct_weeks_after_frost is not None:
        out["direct_sow"] = last_frost + timedelta(weeks=crop.direct_weeks_after_frost)
    sow = out.get("direct_sow") or last_frost
    out["transplant_out"] = last_frost + timedelta(weeks=1) if "start_indoors" in out else None
    base = out["transplant_out"] or sow
    out["first_harvest"] = base + timedelta(days=crop.days_to_harvest)
    return out

def calendar_for_month(month: int, last_frost: date) -> list[str]:
    """List actions falling in a given month (1-12)."""
    actions = []
    for crop in CROPS:
        for label, when in sowing_dates(crop, last_frost).items():
            if when and when.month == month:
                actions.append(f"{when.isoformat()}  {label.replace('_',' '):16s} {crop.name}")
    return sorted(actions)

def by_kind(kind: str) -> list[Crop]:
    return [c for c in CROPS if c.kind == kind]

def succession_sowings(crop_name: str, first: date, interval_days: int, count: int) -> list[date]:
    """Plan repeat sowings for continuous harvest, e.g. lettuce."""
    if interval_days <= 0 or count <= 0:
        raise ValueError("interval and count must be positive")
    return [first + timedelta(days=interval_days * i) for i in range(count)]

def crops_harvesting_in(month: int, last_frost: date) -> list[str]:
    """Crops whose first harvest falls in the given month."""
    out = []
    for crop in CROPS:
        harvest = sowing_dates(crop, last_frost)["first_harvest"]
        if harvest.month == month:
            out.append(crop.name)
    return out

def frost_risk_note(crop_name: str) -> str:
    """Simple frost-sensitivity guidance per crop."""
    tender = {"Tomato", "Pepper", "Cucumber", "Beans", "Basil", "Pumpkin"}
    hardy = {"Peas", "Lettuce", "Carrot", "Coriander"}
    if crop_name in tender:
        return "frost-tender: plant out only after last frost"
    if crop_name in hardy:
        return "hardy: tolerates light frost"
    return "half-hardy: protect young plants on cold nights"

def main() -> None:
    last_frost = date(2027, 3, 15)
    print(f"Planting calendar (last frost: {last_frost})\n" + "-" * 58)
    for crop in CROPS:
        d = sowing_dates(crop, last_frost)
        indoor = d.get("start_indoors", "-")
        direct = d.get("direct_sow", "-")
        print(f"{crop.name:12s} indoors={indoor}  direct={direct}  harvest~{d['first_harvest']}")
    print("\nActions in March:")
    for line in calendar_for_month(3, last_frost):
        print(" ", line)
    print("\nLettuce succession sowings every 14 days:")
    for d in succession_sowings("Lettuce", date(2027, 3, 1), 14, 5):
        print(" ", d)
    print(f"\nHerbs tracked: {[c.name for c in by_kind('herb')]}")

if __name__ == "__main__":
    main()
