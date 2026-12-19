#!/usr/bin/env python3
"""
Deterministic engineering conversion utilities for steel-structure-design-cn.
Supports:
  1. Wind speed averaging-time & return-period conversion to GB 50009 w0 (kN/m^2)
  2. Steel grade equivalence mapping (ASTM / EN / JIS / AS_NZS -> Chinese GB)
  3. Rolled steel section mapping (AISC W-shapes / EN IPE & HEA -> GB/T 11263 H-beams)
  4. Dual-code IFC PropertySet JSON generation
"""

import argparse
import json
import math
import sys
from typing import Dict, Any, List, Optional

# Durst curve / WMO typical open-terrain gust factors relative to 10-min mean wind speed
# v_avg / v_10min
GUST_FACTOR_TO_10MIN = {
    "3s": 1.43,      # ASCE 7 / AS/NZS 3-sec gust -> 10-min mean (approx 1.42-1.45 in open terrain)
    "1min": 1.18,    # 1-min sustained -> 10-min mean
    "10min": 1.00,   # GB 50009 / EN 1991 / JIS standard
    "1h": 0.94,      # 1-hour mean -> 10-min mean
}

# Steel grade equivalence database (nominal fy/fu for t <= 16mm)
STEEL_GRADE_DB: Dict[str, Dict[str, Dict[str, Any]]] = {
    "ASTM": {
        "A36": {
            "fy_mpa": 250, "fu_mpa": 400,
            "gb_grade_base": "Q235", "gb_std": "GB/T 700",
            "gb_fy_mpa": 235, "gb_f_le16_mpa": 215, "gb_f_16_40_mpa": 205,
            "notes": "ASTM A36 fy=250 MPa 略高于 Q235 (235 MPa)，承载力敏感构件建议升档采用 Q355B 复核。"
        },
        "A572-50": {
            "fy_mpa": 345, "fu_mpa": 450,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "高强度低合金结构钢，与国标 Q355 高度等效。"
        },
        "A992": {
            "fy_mpa": 345, "fu_mpa": 450,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "美标热轧 W 型钢主力材质(含屈强比<=0.85抗震控制)，国内对应 Q355B/C/D 或 Q355GJ(抗震高要求)。"
        },
        "A500-B": {
            "fy_mpa": 290, "fu_mpa": 400,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591 / GB/T 6728",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "冷弯方矩管/圆管，Q235 强度不足，国内通常直接采用 Q355B 冷弯空心型钢。"
        },
        "A500-C": {
            "fy_mpa": 317, "fu_mpa": 427,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591 / GB/T 6728",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "冷弯结构管 Grade C，国内等效 Q355B/C。"
        },
    },
    "EN": {
        "S235JR": {
            "fy_mpa": 235, "fu_mpa": 360,
            "gb_grade_base": "Q235", "gb_std": "GB/T 700",
            "gb_fy_mpa": 235, "gb_f_le16_mpa": 215, "gb_f_16_40_mpa": 205,
            "notes": "欧标 S235JR (20C 27J) 等效国标 Q235B。"
        },
        "S275JR": {
            "fy_mpa": 275, "fu_mpa": 410,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "国内无 Q275 建筑结构主力现货，工程中普遍以 Q355B 等强代换(偏安全)。"
        },
        "S355JR": {
            "fy_mpa": 355, "fu_mpa": 470,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "欧标 S355JR (20C 27J) 等效国标 Q355B。"
        },
        "S355J0": {
            "fy_mpa": 355, "fu_mpa": 470,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "欧标 S355J0 (0C 27J) 等效国标 Q355C。"
        },
        "S355J2": {
            "fy_mpa": 355, "fu_mpa": 470,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "欧标 S355J2 (-20C 27J) 等效国标 Q355D。"
        },
        "S460M": {
            "fy_mpa": 460, "fu_mpa": 540,
            "gb_grade_base": "Q460", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 460, "gb_f_le16_mpa": 410, "gb_f_16_40_mpa": 390,
            "notes": "热机械轧制高强钢，国内对应 Q460C/D/E，需重点审查焊接工艺评定(WPS)。"
        },
    },
    "JIS": {
        "SS400": {
            "fy_mpa": 245, "fu_mpa": 400,
            "gb_grade_base": "Q235", "gb_std": "GB/T 700",
            "gb_fy_mpa": 235, "gb_f_le16_mpa": 215, "gb_f_16_40_mpa": 205,
            "notes": "日标 SS400 屈服 245 MPa，常规对应 Q235B；若受拉/焊缝要求高建议升级 Q355B。"
        },
        "SM490A": {
            "fy_mpa": 325, "fu_mpa": 490,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "日标焊接结构钢 SM490，国内等效 Q355B/C。"
        },
    },
    "AS_NZS": {
        "300PLUS": {
            "fy_mpa": 300, "fu_mpa": 440,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "澳标 AS/NZS 3679.1 300PLUS 热轧型钢，国内常以 Q355B 代换。"
        },
        "350": {
            "fy_mpa": 350, "fu_mpa": 450,
            "gb_grade_base": "Q355", "gb_std": "GB/T 1591",
            "gb_fy_mpa": 355, "gb_f_le16_mpa": 305, "gb_f_16_40_mpa": 295,
            "notes": "澳标 350 级钢板/型钢，直接对应国标 Q355B/C/D。"
        },
    }
}

# Common foreign profiles (H mm, B mm, tw mm, tf mm, mass kg/m, A cm2, Ix cm4, Wx cm3)
FOREIGN_PROFILES: Dict[str, Dict[str, Dict[str, float]]] = {
    "AISC": {
        "W8X31":  {"H": 203, "B": 203, "tw": 7.2,  "tf": 11.0, "mass": 46.1, "A": 58.9,  "Ix": 4580,   "Wx": 451},
        "W10X49": {"H": 254, "B": 254, "tw": 8.6,  "tf": 14.2, "mass": 72.9, "A": 92.9,  "Ix": 11320,  "Wx": 895},
        "W12X26": {"H": 310, "B": 165, "tw": 5.8,  "tf": 9.7,  "mass": 38.7, "A": 49.4,  "Ix": 8490,   "Wx": 547},
        "W12X65": {"H": 307, "B": 305, "tw": 9.9,  "tf": 15.4, "mass": 96.7, "A": 123.2, "Ix": 22180,  "Wx": 1440},
        "W14X30": {"H": 352, "B": 171, "tw": 6.9,  "tf": 9.8,  "mass": 44.6, "A": 57.1,  "Ix": 12110,  "Wx": 688},
        "W16X40": {"H": 407, "B": 178, "tw": 7.7,  "tf": 12.8, "mass": 59.5, "A": 76.1,  "Ix": 21560,  "Wx": 1060},
        "W18X50": {"H": 457, "B": 190, "tw": 9.0,  "tf": 14.5, "mass": 74.4, "A": 94.8,  "Ix": 33300,  "Wx": 1457},
        "W21X62": {"H": 533, "B": 209, "tw": 10.2, "tf": 15.6, "mass": 92.3, "A": 118.1, "Ix": 55360,  "Wx": 2081},
        "W24X76": {"H": 607, "B": 228, "tw": 11.2, "tf": 17.3, "mass": 113.1,"A": 144.5, "Ix": 87400,  "Wx": 2884},
    },
    "EN": {
        "IPE200": {"H": 200, "B": 100, "tw": 5.6,  "tf": 8.5,  "mass": 22.4, "A": 28.5,  "Ix": 1943,   "Wx": 194},
        "IPE300": {"H": 300, "B": 150, "tw": 7.1,  "tf": 10.7, "mass": 42.2, "A": 53.8,  "Ix": 8356,   "Wx": 557},
        "IPE400": {"H": 400, "B": 180, "tw": 8.6,  "tf": 13.5, "mass": 66.3, "A": 84.5,  "Ix": 23130,  "Wx": 1156},
        "IPE500": {"H": 500, "B": 200, "tw": 10.2, "tf": 16.0, "mass": 90.7, "A": 115.5, "Ix": 48200,  "Wx": 1928},
        "HEA200": {"H": 190, "B": 200, "tw": 6.5,  "tf": 10.0, "mass": 42.3, "A": 53.8,  "Ix": 3692,   "Wx": 389},
        "HEA300": {"H": 290, "B": 300, "tw": 8.5,  "tf": 14.0, "mass": 88.3, "A": 112.5, "Ix": 18260,  "Wx": 1260},
        "HEB200": {"H": 200, "B": 200, "tw": 9.0,  "tf": 15.0, "mass": 61.3, "A": 78.1,  "Ix": 5696,   "Wx": 570},
        "HEB300": {"H": 300, "B": 300, "tw": 11.0, "tf": 19.0, "mass": 117.0,"A": 149.1, "Ix": 25170,  "Wx": 1678},
    }
}

# Standard GB/T 11263 Hot-Rolled H-beams (representative catalog)
GB_H_BEAMS: List[Dict[str, Any]] = [
    {"name": "HN200x100x5.5x8",   "series": "HN", "H": 200, "B": 100, "tw": 5.5, "tf": 8.0,  "mass": 21.3, "A": 27.16,  "Ix": 1840,   "Wx": 184},
    {"name": "HN250x125x6x9",     "series": "HN", "H": 250, "B": 125, "tw": 6.0, "tf": 9.0,  "mass": 29.6, "A": 37.66,  "Ix": 4050,   "Wx": 324},
    {"name": "HN300x150x6.5x9",   "series": "HN", "H": 300, "B": 150, "tw": 6.5, "tf": 9.0,  "mass": 36.7, "A": 46.78,  "Ix": 7210,   "Wx": 481},
    {"name": "HN350x175x7x11",    "series": "HN", "H": 350, "B": 175, "tw": 7.0, "tf": 11.0, "mass": 49.6, "A": 63.14,  "Ix": 13600,  "Wx": 775},
    {"name": "HN400x200x8x13",    "series": "HN", "H": 400, "B": 200, "tw": 8.0, "tf": 13.0, "mass": 66.0, "A": 84.12,  "Ix": 23700,  "Wx": 1190},
    {"name": "HN450x200x9x14",    "series": "HN", "H": 450, "B": 200, "tw": 9.0, "tf": 14.0, "mass": 76.0, "A": 96.76,  "Ix": 33500,  "Wx": 1490},
    {"name": "HN500x200x10x16",   "series": "HN", "H": 500, "B": 200, "tw": 10.0,"tf": 16.0, "mass": 89.6, "A": 114.2,  "Ix": 47800,  "Wx": 1910},
    {"name": "HN550x200x10x16",   "series": "HN", "H": 550, "B": 200, "tw": 10.0,"tf": 16.0, "mass": 93.6, "A": 119.2,  "Ix": 59100,  "Wx": 2150},
    {"name": "HN600x200x11x17",   "series": "HN", "H": 600, "B": 200, "tw": 11.0,"tf": 17.0, "mass": 106.0,"A": 134.4,  "Ix": 77600,  "Wx": 2590},
    {"name": "HN600x250x12x20",   "series": "HN", "H": 600, "B": 250, "tw": 12.0,"tf": 20.0, "mass": 135.0,"A": 172.0,  "Ix": 108000, "Wx": 3600},
    {"name": "HM294x200x8x12",    "series": "HM", "H": 294, "B": 200, "tw": 8.0, "tf": 12.0, "mass": 56.8, "A": 72.38,  "Ix": 11300,  "Wx": 771},
    {"name": "HM340x250x9x14",    "series": "HM", "H": 340, "B": 250, "tw": 9.0, "tf": 14.0, "mass": 79.7, "A": 101.5,  "Ix": 21700,  "Wx": 1280},
    {"name": "HM390x300x10x16",   "series": "HM", "H": 390, "B": 300, "tw": 10.0,"tf": 16.0, "mass": 107.0,"A": 136.7,  "Ix": 38900,  "Wx": 1990},
    {"name": "HM488x300x11x18",   "series": "HM", "H": 488, "B": 300, "tw": 11.0,"tf": 18.0, "mass": 129.0,"A": 164.2,  "Ix": 71000,  "Wx": 2910},
    {"name": "HW200x200x8x12",    "series": "HW", "H": 200, "B": 200, "tw": 8.0, "tf": 12.0, "mass": 49.9, "A": 63.53,  "Ix": 4720,   "Wx": 472},
    {"name": "HW250x250x9x14",    "series": "HW", "H": 250, "B": 250, "tw": 9.0, "tf": 14.0, "mass": 72.4, "A": 92.18,  "Ix": 10800,  "Wx": 867},
    {"name": "HW300x300x10x15",   "series": "HW", "H": 300, "B": 300, "tw": 10.0,"tf": 15.0, "mass": 94.0, "A": 119.8,  "Ix": 20400,  "Wx": 1360},
    {"name": "HW300x300x12x19",   "series": "HW", "H": 300, "B": 300, "tw": 12.0,"tf": 19.0, "mass": 116.0,"A": 147.8,  "Ix": 25200,  "Wx": 1680},
    {"name": "HW350x350x12x19",   "series": "HW", "H": 350, "B": 350, "tw": 12.0,"tf": 19.0, "mass": 137.0,"A": 173.9,  "Ix": 40300,  "Wx": 2300},
]


def convert_wind(speed: float, averaging: str, return_period: float, target_return: float, altitude_m: float = 0.0) -> Dict[str, Any]:
    if averaging not in GUST_FACTOR_TO_10MIN:
        raise ValueError(f"Unsupported averaging time '{averaging}'. Choose from {list(GUST_FACTOR_TO_10MIN.keys())}")
    # 1. Convert averaging time to 10-min mean
    v_10min_src_return = speed / GUST_FACTOR_TO_10MIN[averaging]

    # 2. Return period adjustment using EN 1991-1-4 / Gumbel approximation:
    # c_prob(R) = ((1 - K * ln(-ln(1 - 1/R))) / (1 - K * ln(-ln(0.98))))^n, with K=0.2, n=0.5
    def c_prob(R: float) -> float:
        p = 1.0 / max(R, 2.0)
        num = 1.0 - 0.2 * math.log(-math.log(1.0 - p))
        den = 1.0 - 0.2 * math.log(-math.log(0.98))
        return (num / den) ** 0.5

    ratio_return = c_prob(target_return) / c_prob(return_period)
    v_10min_target = v_10min_src_return * ratio_return

    # 3. Air density adjustment by altitude (GB 50009 E.2.2 approx: rho = 1.25 * exp(-0.0001 * z))
    rho = 1.25 * math.exp(-0.0001 * max(altitude_m, 0.0))
    w0_kn_m2 = 0.5 * rho * (v_10min_target ** 2) / 1000.0
    # Standard sea-level GB 50009 simplified formula: v^2 / 1600
    w0_standard_kn_m2 = (v_10min_target ** 2) / 1600.0

    return {
        "input": {
            "speed_m_s": speed,
            "averaging_time": averaging,
            "source_return_period_yr": return_period,
            "target_return_period_yr": target_return,
            "altitude_m": altitude_m,
        },
        "converted_gb50009": {
            "gust_factor_used": GUST_FACTOR_TO_10MIN[averaging],
            "return_period_factor": round(ratio_return, 4),
            "v10_target_m_s": round(v_10min_target, 2),
            "w0_altitude_adjusted_kn_m2": round(w0_kn_m2, 3),
            "w0_sea_level_v2_1600_kn_m2": round(w0_standard_kn_m2, 3),
            "gb50009_minimum_floor_kn_m2": 0.30,
            "recommended_w0_kn_m2": round(max(w0_kn_m2, 0.30), 3),
        },
        "engineering_note": "ASCE 7 极限风速(如700年MRI)折算至50年10分钟平均风速时，需结合当地风场实测与台风/飓风区特殊修正复核；GB 50009规定基本风压不得小于0.30 kN/m2。"
    }


def map_steel_grade(standard: str, grade: str, min_temp_c: float = 0.0) -> Dict[str, Any]:
    std = standard.upper().replace("-", "_")
    grd = grade.upper()
    if std not in STEEL_GRADE_DB or grd not in STEEL_GRADE_DB[std]:
        raise ValueError(f"Grade '{grade}' under '{standard}' not found in local database.")
    entry = STEEL_GRADE_DB[std][grd]

    # Determine quality level B/C/D/E by minimum working temperature (GB 50017-2017 Table 4.3.2 guidance)
    if min_temp_c > 0:
        quality = "B"
        impact_req = "20C 冲击功 >= 27J"
    elif min_temp_c > -20:
        quality = "C"
        impact_req = "0C 冲击功 >= 27J"
    elif min_temp_c > -40:
        quality = "D"
        impact_req = "-20C 冲击功 >= 27J"
    else:
        quality = "E"
        impact_req = "-40C 冲击功 >= 27J"

    gb_full = f"{entry['gb_grade_base']}{quality}"
    return {
        "source": {"standard": std, "grade": grd, "fy_mpa": entry["fy_mpa"], "fu_mpa": entry["fu_mpa"]},
        "gb_equivalent": {
            "gb_grade": gb_full,
            "gb_standard": entry["gb_std"],
            "gb_fy_mpa": entry["gb_fy_mpa"],
            "gb_design_f_t_le_16mm_mpa": entry["gb_f_le16_mpa"],
            "gb_design_f_t_16_40mm_mpa": entry["gb_f_16_40_mpa"],
            "min_service_temp_c": min_temp_c,
            "impact_toughness": impact_req,
        },
        "notes": entry["notes"],
    }


def map_section(standard: str, profile: str, prefer_series: Optional[str] = None) -> Dict[str, Any]:
    std = standard.upper()
    prof = profile.upper()
    if std not in FOREIGN_PROFILES or prof not in FOREIGN_PROFILES[std]:
        raise ValueError(f"Profile '{profile}' under '{standard}' not found in local catalog.")
    src = FOREIGN_PROFILES[std][prof]

    # Filter GB H-beams that satisfy Wx >= src.Wx and Ix >= src.Ix
    candidates = []
    for gb in GB_H_BEAMS:
        if prefer_series and gb["series"] != prefer_series.upper():
            continue
        if gb["Wx"] >= src["Wx"] * 0.98 and gb["Ix"] >= src["Ix"] * 0.98:
            # Score by lowest mass penalty, then closest section depth H
            mass_diff = gb["mass"] - src["mass"]
            depth_diff = abs(gb["H"] - src["H"])
            candidates.append((gb["mass"], depth_diff, mass_diff, gb))

    candidates.sort(key=lambda x: (x[0], x[1]))
    top = candidates[:3]
    if not top:
        return {
            "source": {"standard": std, "profile": prof, **src},
            "matches": [],
            "recommendation": "内置热轧 H 型钢库未找到满足刚度/抗弯模量的型号，建议采用焊接 H 型钢 (BH) 按等截面尺寸定制。"
        }

    matches = []
    for _, _, mass_diff, gb in top:
        matches.append({
            "gb_profile": gb["name"],
            "series": gb["series"],
            "H_mm": gb["H"], "B_mm": gb["B"], "mass_kg_m": gb["mass"],
            "Ix_cm4": gb["Ix"], "Wx_cm3": gb["Wx"],
            "Ix_ratio": round(gb["Ix"] / src["Ix"], 3),
            "Wx_ratio": round(gb["Wx"] / src["Wx"], 3),
            "mass_delta_kg_m": round(mass_diff, 1),
        })

    return {
        "source": {"standard": std, "profile": prof, **src},
        "gb_standard": "GB/T 11263-2017",
        "best_match": matches[0],
        "alternatives": matches[1:],
        "audit_reminder": "等效截面替换后，需复核节点连接空间(梁高变化)、翼缘宽厚比与腹板高厚比是否满足 GB 50017 截面等级及抗震要求。"
    }


def generate_ifc_spec(member_id: str, local_std: str, local_profile: str, local_grade: str, min_temp_c: float = 0.0) -> Dict[str, Any]:
    sec = map_section(local_std, local_profile)
    stl_std = "ASTM" if local_std.upper() == "AISC" else local_std.upper()
    mat = map_steel_grade(stl_std, local_grade, min_temp_c)
    best_gb = sec.get("best_match", {}).get("gb_profile", "CUSTOM_WELDED_H")
    return {
        "MemberId": member_id,
        "IfcEntity": "IfcBeam / IfcColumn",
        "Pset_LocalCodeAnnotation": {
            "DesignCode": local_std.upper(),
            "LocalProfile": local_profile.upper(),
            "LocalMaterialGrade": local_grade.upper(),
        },
        "Pset_GBMapping": {
            "TargetCode": "GB 50017-2017 / GB/T 11263-2017",
            "GBEquivalentProfile": best_gb,
            "GBEquivalentMaterial": mat["gb_equivalent"]["gb_grade"],
            "GBDesignStrength_le16mm_MPa": mat["gb_equivalent"]["gb_design_f_t_le_16mm_mpa"],
            "WxRatio": sec.get("best_match", {}).get("Wx_ratio"),
            "IxRatio": sec.get("best_match", {}).get("Ix_ratio"),
            "VerificationStatus": "PRELIMINARY_AI_MAPPED_REQUIRES_RSE_REVIEW",
        }
    }


def main():
    parser = argparse.ArgumentParser(description="Steel Structure Design CN Converter CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_wind = sub.add_parser("wind", help="Convert wind speed to GB 50009 basic wind pressure w0")
    p_wind.add_argument("--speed", type=float, required=True, help="Wind speed in m/s")
    p_wind.add_argument("--averaging", type=str, default="3s", choices=list(GUST_FACTOR_TO_10MIN.keys()))
    p_wind.add_argument("--return-period", type=float, default=50.0, help="Source return period in years")
    p_wind.add_argument("--target-return", type=float, default=50.0, help="Target GB return period (50 or 100)")
    p_wind.add_argument("--altitude", type=float, default=0.0, help="Site altitude in meters")

    p_steel = sub.add_parser("steel", help="Map foreign steel grade to Chinese GB grade")
    p_steel.add_argument("--standard", type=str, required=True, choices=["ASTM", "EN", "JIS", "AS_NZS"])
    p_steel.add_argument("--grade", type=str, required=True, help="Foreign grade, e.g. A992, S355J2, SS400")
    p_steel.add_argument("--min-temp", type=float, default=0.0, help="Minimum service temperature in Celsius")

    p_sec = sub.add_parser("section", help="Map foreign rolled section to GB/T 11263 H-beam")
    p_sec.add_argument("--standard", type=str, required=True, choices=["AISC", "EN"])
    p_sec.add_argument("--profile", type=str, required=True, help="Foreign profile, e.g. W16X40, IPE300, HEA300")
    p_sec.add_argument("--series", type=str, default=None, choices=["HN", "HM", "HW"], help="Optional GB series preference")

    p_ifc = sub.add_parser("ifc-spec", help="Generate dual-code IFC PropertySet JSON for a member")
    p_ifc.add_argument("--member-id", type=str, required=True)
    p_ifc.add_argument("--local-std", type=str, required=True, choices=["AISC", "EN"])
    p_ifc.add_argument("--local-profile", type=str, required=True)
    p_ifc.add_argument("--local-grade", type=str, required=True)
    p_ifc.add_argument("--min-temp", type=float, default=0.0)

    args = parser.parse_args()
    try:
        if args.cmd == "wind":
            res = convert_wind(args.speed, args.averaging, args.return_period, args.target_return, args.altitude)
        elif args.cmd == "steel":
            res = map_steel_grade(args.standard, args.grade, args.min_temp)
        elif args.cmd == "section":
            res = map_section(args.standard, args.profile, args.series)
        elif args.cmd == "ifc-spec":
            res = generate_ifc_spec(args.member_id, args.local_std, args.local_profile, args.local_grade, args.min_temp)
        else:
            raise ValueError("Unknown command")
        print(json.dumps(res, ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
