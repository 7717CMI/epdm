"""
Generate EPDM (Ethylene Propylene Diene Monomer) market data files.
Creates value.json, volume.json, and segmentation_analysis.json with
the correct segment structure for the EPDM dashboard.
"""
import json
import random

random.seed(42)

YEARS = list(range(2021, 2034))  # 2021-2033

# Geography structure
GEOGRAPHIES = {
    "North America": ["U.S.", "Canada"],
    "Europe": ["U.K.", "Germany", "Italy", "France", "Spain", "Russia", "Rest of Europe"],
    "Asia Pacific": ["China", "India", "Japan", "South Korea", "ASEAN", "Australia", "Rest of Asia Pacific"],
    "Latin America": ["Brazil", "Argentina", "Mexico", "Rest of Latin America"],
    "Middle East & Africa": ["GCC", "South Africa", "Rest of Middle East & Africa"],
}

# ---- Segment definitions ----

# Flat segments (no hierarchy)
FLAT_SEGMENTS = {
    "By Product Type": [
        "ENB (Ethylidene Norbornene)",
        "DCPD (Dicyclopentadiene)",
        "Others (HD (1,4-Hexadiene), etc.)",
    ],
    "By Manufacturing Process": [
        "Solution Polymerization",
        "Suspension Polymerization",
        "Bulk Polymerization",
    ],
    "By Grade": [
        "Standard EPDM",
        "Modified EPDM",
    ],
    "By Distribution Channel": [
        "Direct",
        "Indirect (Via Distributors)",
    ],
}

# Hierarchical segment: By End Use Application
END_USE_APPLICATION = {
    "Automotive TPV Components": [
        "Weatherstrips (door, roof, trunk)",
        "Door seals & glass run channels",
        "Hood seals & cowl panel seals",
        "Air-intake ducts & turbo hoses",
        "Cooling system hoses",
        "Other (Under-hood gaskets & seals, etc.)",
    ],
    "Construction & Infrastructure TPV Applications": [
        "Roofing membranes & sheets",
        "Window & door sealing systems",
        "Expansion joint covers",
        "Curtain wall gaskets",
        "Pipe & duct sealing profiles",
        "Other (Waterproofing profiles, etc.)",
    ],
    "Electrical & Electronics TPV Applications": [
        "Wire & cable insulation",
        "Cable jacketing & sheathing",
        "Transformer seals & gaskets",
        "Electrical connector seals",
        "Flexible conduits",
        "Others (Cable management profiles, etc.)",
    ],
    "Industrial TPV Products": [
        "Industrial hoses & tubing",
        "Conveyor belt covers",
        "Sealing profiles for machinery",
        "Pump & valve seals",
        "Others (Flexible couplings, etc.)",
    ],
    "Consumer Goods TPV Applications": [
        "Appliance gaskets",
        "Sporting goods grips & handles",
        "Soft-touch consumer product housings",
        "Personal care product components",
        "Others (Footwear components, etc.)",
    ],
    "Others": [
        "Plastics modification & impact modification",
        "Polymer blends & compounds",
    ],
}

# ---- Market share weights for geographies ----
# Global EPDM market ~15B USD in 2026
GEO_WEIGHTS = {
    "North America": 0.28,
    "Europe": 0.25,
    "Asia Pacific": 0.32,
    "Latin America": 0.08,
    "Middle East & Africa": 0.07,
}

COUNTRY_WEIGHTS = {
    "North America": {"U.S.": 0.82, "Canada": 0.18},
    "Europe": {"U.K.": 0.14, "Germany": 0.25, "Italy": 0.12, "France": 0.16, "Spain": 0.09, "Russia": 0.10, "Rest of Europe": 0.14},
    "Asia Pacific": {"China": 0.40, "India": 0.18, "Japan": 0.16, "South Korea": 0.10, "ASEAN": 0.08, "Australia": 0.04, "Rest of Asia Pacific": 0.04},
    "Latin America": {"Brazil": 0.45, "Argentina": 0.18, "Mexico": 0.25, "Rest of Latin America": 0.12},
    "Middle East & Africa": {"GCC": 0.45, "South Africa": 0.25, "Rest of Middle East & Africa": 0.30},
}

# Segment share weights
SEGMENT_WEIGHTS = {
    "By Product Type": {
        "ENB (Ethylidene Norbornene)": 0.55,
        "DCPD (Dicyclopentadiene)": 0.30,
        "Others (HD (1,4-Hexadiene), etc.)": 0.15,
    },
    "By Manufacturing Process": {
        "Solution Polymerization": 0.55,
        "Suspension Polymerization": 0.30,
        "Bulk Polymerization": 0.15,
    },
    "By Grade": {
        "Standard EPDM": 0.65,
        "Modified EPDM": 0.35,
    },
    "By Distribution Channel": {
        "Direct": 0.60,
        "Indirect (Via Distributors)": 0.40,
    },
}

# End Use Application parent weights
END_USE_WEIGHTS = {
    "Automotive TPV Components": 0.32,
    "Construction & Infrastructure TPV Applications": 0.25,
    "Electrical & Electronics TPV Applications": 0.15,
    "Industrial TPV Products": 0.14,
    "Consumer Goods TPV Applications": 0.08,
    "Others": 0.06,
}

# Sub-segment weights within each parent
END_USE_SUB_WEIGHTS = {
    "Automotive TPV Components": {
        "Weatherstrips (door, roof, trunk)": 0.28,
        "Door seals & glass run channels": 0.22,
        "Hood seals & cowl panel seals": 0.16,
        "Air-intake ducts & turbo hoses": 0.14,
        "Cooling system hoses": 0.12,
        "Other (Under-hood gaskets & seals, etc.)": 0.08,
    },
    "Construction & Infrastructure TPV Applications": {
        "Roofing membranes & sheets": 0.30,
        "Window & door sealing systems": 0.25,
        "Expansion joint covers": 0.12,
        "Curtain wall gaskets": 0.10,
        "Pipe & duct sealing profiles": 0.13,
        "Other (Waterproofing profiles, etc.)": 0.10,
    },
    "Electrical & Electronics TPV Applications": {
        "Wire & cable insulation": 0.30,
        "Cable jacketing & sheathing": 0.22,
        "Transformer seals & gaskets": 0.16,
        "Electrical connector seals": 0.14,
        "Flexible conduits": 0.10,
        "Others (Cable management profiles, etc.)": 0.08,
    },
    "Industrial TPV Products": {
        "Industrial hoses & tubing": 0.30,
        "Conveyor belt covers": 0.20,
        "Sealing profiles for machinery": 0.22,
        "Pump & valve seals": 0.18,
        "Others (Flexible couplings, etc.)": 0.10,
    },
    "Consumer Goods TPV Applications": {
        "Appliance gaskets": 0.28,
        "Sporting goods grips & handles": 0.22,
        "Soft-touch consumer product housings": 0.20,
        "Personal care product components": 0.18,
        "Others (Footwear components, etc.)": 0.12,
    },
    "Others": {
        "Plastics modification & impact modification": 0.55,
        "Polymer blends & compounds": 0.45,
    },
}

# CAGR ranges by segment (to generate realistic growth)
BASE_CAGR = 0.062  # ~6.2% overall CAGR
CAGR_VARIATION = {
    "By Product Type": {"ENB (Ethylidene Norbornene)": 0.065, "DCPD (Dicyclopentadiene)": 0.058, "Others (HD (1,4-Hexadiene), etc.)": 0.054},
    "By Manufacturing Process": {"Solution Polymerization": 0.064, "Suspension Polymerization": 0.059, "Bulk Polymerization": 0.070},
    "By Grade": {"Standard EPDM": 0.055, "Modified EPDM": 0.075},
    "By Distribution Channel": {"Direct": 0.060, "Indirect (Via Distributors)": 0.065},
}

END_USE_CAGR = {
    "Automotive TPV Components": 0.065,
    "Construction & Infrastructure TPV Applications": 0.060,
    "Electrical & Electronics TPV Applications": 0.068,
    "Industrial TPV Products": 0.058,
    "Consumer Goods TPV Applications": 0.072,
    "Others": 0.050,
}


def generate_time_series(base_2026_value, cagr, noise=0.02):
    """Generate a time series with given base year value and CAGR."""
    series = {}
    for year in YEARS:
        years_from_base = year - 2026
        val = base_2026_value * ((1 + cagr) ** years_from_base)
        # Add small random noise
        val *= (1 + random.uniform(-noise, noise))
        series[str(year)] = round(val, 1)
    return series


def generate_flat_segment_data(geo_base_value, seg_type):
    """Generate data for flat segments."""
    weights = SEGMENT_WEIGHTS[seg_type]
    cagrs = CAGR_VARIATION[seg_type]
    result = {}
    for seg_name, weight in weights.items():
        base_val = geo_base_value * weight
        cagr = cagrs[seg_name] + random.uniform(-0.005, 0.005)
        result[seg_name] = generate_time_series(base_val, cagr)
    return result


def generate_end_use_data(geo_base_value):
    """Generate hierarchical end use application data."""
    result = {}
    for parent_name, parent_weight in END_USE_WEIGHTS.items():
        parent_base = geo_base_value * parent_weight
        parent_cagr = END_USE_CAGR[parent_name] + random.uniform(-0.003, 0.003)

        # Generate parent total time series
        parent_series = generate_time_series(parent_base, parent_cagr)

        # Generate sub-segments that sum to ~parent total
        sub_weights = END_USE_SUB_WEIGHTS[parent_name]
        sub_data = {}
        for sub_name, sub_weight in sub_weights.items():
            sub_base = parent_base * sub_weight
            sub_cagr = parent_cagr + random.uniform(-0.008, 0.008)
            sub_data[sub_name] = generate_time_series(sub_base, sub_cagr)

        # Build parent node: year data + children
        parent_node = {}
        for year_key, year_val in parent_series.items():
            parent_node[year_key] = year_val
        for sub_name, sub_series in sub_data.items():
            parent_node[sub_name] = sub_series

        result[parent_name] = parent_node

    return result


def generate_by_region_data(region_name):
    """Generate By Country/Region data for a region."""
    countries = GEOGRAPHIES[region_name]
    country_weights = COUNTRY_WEIGHTS[region_name]

    # Get region base value
    region_base = 15000 * GEO_WEIGHTS[region_name]  # ~15B global market in 2026

    result = {}
    for country in countries:
        c_weight = country_weights[country]
        c_base = region_base * c_weight
        c_cagr = BASE_CAGR + random.uniform(-0.008, 0.008)
        result[country] = generate_time_series(c_base, c_cagr)

    return result


def generate_geography_data(geo_name, geo_base_value):
    """Generate all segment data for a geography."""
    geo_data = {}

    # Flat segments
    for seg_type in FLAT_SEGMENTS:
        geo_data[seg_type] = generate_flat_segment_data(geo_base_value, seg_type)

    # Hierarchical segment
    geo_data["By End Use Application"] = generate_end_use_data(geo_base_value)

    # By Country (only for regions, not individual countries)
    if geo_name in GEOGRAPHIES:
        geo_data["By Country"] = generate_by_region_data(geo_name)

    return geo_data


def main():
    global_base = 15000  # ~15 billion USD in 2026

    value_data = {}

    # Generate for each region and country
    for region, countries in GEOGRAPHIES.items():
        region_base = global_base * GEO_WEIGHTS[region]
        value_data[region] = generate_geography_data(region, region_base)

        for country in countries:
            c_weight = COUNTRY_WEIGHTS[region][country]
            c_base = region_base * c_weight
            value_data[country] = generate_geography_data(country, c_base)

    # Write value.json
    with open("public/data/value.json", "w") as f:
        json.dump(value_data, f, indent=2)
    print("Written value.json")

    # Generate volume.json (kilotons - use a conversion factor)
    def convert_to_volume(node):
        if not isinstance(node, dict):
            return node
        has_year = any(str(k).isdigit() for k in node.keys())
        has_children = any(isinstance(v, dict) for v in node.values())

        if has_year and not has_children:
            factor = random.uniform(0.08, 0.15)
            return {k: round(v * factor, 1) if isinstance(v, (int, float)) else v for k, v in node.items()}
        elif has_year and has_children:
            factor = random.uniform(0.08, 0.15)
            result = {}
            for k, v in node.items():
                if isinstance(v, dict):
                    result[k] = convert_to_volume(v)
                elif isinstance(v, (int, float)):
                    result[k] = round(v * factor, 1)
                else:
                    result[k] = v
            return result
        else:
            return {k: convert_to_volume(v) for k, v in node.items()}

    volume_data = convert_to_volume(value_data)
    with open("public/data/volume.json", "w") as f:
        json.dump(volume_data, f, indent=2)
    print("Written volume.json")

    # Generate segmentation_analysis.json
    seg_analysis = {"Global": {}}

    # Flat segments
    for seg_type, segments in FLAT_SEGMENTS.items():
        seg_analysis["Global"][seg_type] = {seg: {} for seg in segments}

    # Hierarchical: By End Use Application
    end_use = {}
    for parent, children in END_USE_APPLICATION.items():
        end_use[parent] = {child: {} for child in children}
    seg_analysis["Global"]["By End Use Application"] = end_use

    # By Region
    by_region = {}
    for region, countries in GEOGRAPHIES.items():
        by_region[region] = {country: {} for country in countries}
    seg_analysis["Global"]["By Region"] = by_region

    with open("public/data/segmentation_analysis.json", "w") as f:
        json.dump(seg_analysis, f, indent=2)
    print("Written segmentation_analysis.json")

    # Verification
    print("\n=== Verification ===")
    na = value_data["North America"]
    print(f"Segment types: {list(na.keys())}")
    print(f"By Product Type segments: {list(na['By Product Type'].keys())}")
    print(f"By End Use Application parents: {[k for k in na['By End Use Application'].keys()]}")
    auto = na["By End Use Application"]["Automotive TPV Components"]
    auto_years = [k for k in auto.keys() if str(k).isdigit()]
    auto_children = [k for k in auto.keys() if not str(k).isdigit()]
    print(f"  Automotive TPV: {len(auto_years)} year entries, {len(auto_children)} sub-segments")
    print(f"  Sub-segments: {auto_children}")
    print(f"  2026 total: {auto.get('2026', 'N/A')}")


if __name__ == "__main__":
    main()
