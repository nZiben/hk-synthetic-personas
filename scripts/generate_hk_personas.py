#!/usr/bin/env python3
"""Generate Hong Kong synthetic personas from 2021 Census district profiles.

The generator intentionally separates demographic skeleton generation from
persona-card text generation. Cards are composed one persona at a time and each
record is validated before the next record is accepted.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[1]
RAW_DC = ROOT / "data" / "raw" / "DC_21C.csv"
OUT_DIR = ROOT
PROCESSED_DIR = ROOT / "data" / "processed"
DOCS_DIR = ROOT
SEED = 20260625
POOL_SIZE = 1000
CURATED_SIZE = 100


SOURCE_LINKS = {
    "district_profiles_page": "https://www.census2021.gov.hk/en/district_profiles.html",
    "district_profile_csv_zip": "https://www.census2021.gov.hk/doc/DC_21C.zip",
    "large_tertiary_planning_unit_csv_zip": "https://www.census2021.gov.hk/doc/LTPUG_21C.zip",
    "small_tertiary_planning_unit_csv_zip": "https://www.census2021.gov.hk/doc/STPUG_21C.zip",
    "large_subunit_group_csv_zip": "https://www.census2021.gov.hk/doc/LSUG_21C.zip",
    "small_subunit_group_csv_zip": "https://www.census2021.gov.hk/doc/SSUG_21C.zip",
    "main_tables_page": "https://www.census2021.gov.hk/en/main_tables.html",
    "census_index": "https://www.census2021.gov.hk/en/index.html",
}


DISTRICT_TO_REGION = {
    "Central and Western": "Hong Kong Island",
    "Wan Chai": "Hong Kong Island",
    "Eastern": "Hong Kong Island",
    "Southern": "Hong Kong Island",
    "Yau Tsim Mong": "Kowloon",
    "Sham Shui Po": "Kowloon",
    "Kowloon City": "Kowloon",
    "Wong Tai Sin": "Kowloon",
    "Kwun Tong": "Kowloon",
    "Kwai Tsing": "New Territories",
    "Tsuen Wan": "New Territories",
    "Tuen Mun": "New Territories",
    "Yuen Long": "New Territories",
    "North": "New Territories",
    "Tai Po": "New Territories",
    "Sha Tin": "New Territories",
    "Sai Kung": "New Territories",
    "Islands": "New Territories",
}


DISTRICT_AREA_HINT = {
    "Central and Western": "core urban and harbour-side mixed district",
    "Wan Chai": "core urban and commercial-residential district",
    "Eastern": "dense urban residential district",
    "Southern": "mixed urban-coastal district",
    "Yau Tsim Mong": "dense urban and visitor-facing district",
    "Sham Shui Po": "dense urban working-class district",
    "Kowloon City": "dense urban mixed residential district",
    "Wong Tai Sin": "dense urban public-housing district",
    "Kwun Tong": "dense urban public-housing and industrial-office district",
    "Kwai Tsing": "new-town and logistics-adjacent district",
    "Tsuen Wan": "new-town and older private-housing district",
    "Tuen Mun": "new-town district",
    "Yuen Long": "new-town and rural-fringe district",
    "North": "new-town and border-fringe district",
    "Tai Po": "new-town and suburban district",
    "Sha Tin": "large new-town district",
    "Sai Kung": "new-town, suburban, and coastal district",
    "Islands": "island, airport, and lower-density district",
}


AGE_BUCKETS = [
    ("<15", "age_1", (12, 14)),
    ("15-24", "age_2", (15, 24)),
    ("25-44", "age_3", (25, 44)),
    ("45-64", "age_4", (45, 64)),
    ("65+", "age_5", (65, 88)),
]

HOUSING_TYPES = [
    ("Public rental housing", "pop_pub"),
    ("Subsidised home ownership housing", "pop_s"),
    ("Private permanent housing", "pop_pri"),
    ("Non-domestic housing", "pop_non"),
    ("Temporary housing", "pop_tem"),
]

HOUSEHOLD_COMPOSITIONS = [
    ("Couple household", "dhc_1"),
    ("Couple with unmarried children", "dhc_2"),
    ("Lone parent with unmarried children", "dhc_3"),
    ("Couple with parent(s)", "dhc_4"),
    ("Three-generation family", "dhc_5"),
    ("Other related household", "dhc_6"),
    ("One-person household", "dhc_7"),
    ("Non-relative household", "dhc_8"),
]

HOUSEHOLD_INCOME_BANDS = [
    ("Under HK$6,000", "dhi_1", 1),
    ("HK$6,000-9,999", "dhi_2", 2),
    ("HK$10,000-19,999", "dhi_3", 3),
    ("HK$20,000-29,999", "dhi_4", 4),
    ("HK$30,000-39,999", "dhi_5", 5),
    ("HK$40,000-59,999", "dhi_6", 6),
    ("HK$60,000 and over", "dhi_7", 7),
]

EARNINGS_BANDS = [
    ("Under HK$6,000", "mearn_xfdhfw_1", 1),
    ("HK$6,000-9,999", "mearn_xfdhfw_2", 2),
    ("HK$10,000-19,999", "mearn_xfdhfw_3", 3),
    ("HK$20,000-29,999", "mearn_xfdhfw_4", 4),
    ("HK$30,000-39,999", "mearn_xfdhfw_5", 5),
    ("HK$40,000-59,999", "mearn_xfdhfw_6", 6),
    ("HK$60,000 and over", "mearn_xfdhfw_7", 7),
]

EDUCATION_LEVELS = [
    ("No schooling/Pre-primary", "edu_prepri", 1),
    ("Primary", "edu_pri", 2),
    ("Lower secondary", "edu_lsed", 3),
    ("Upper secondary", "edu_usec", 4),
    ("Post-secondary diploma/certificate", "edu_dip", 5),
    ("Post-secondary sub-degree", "edu_sub", 6),
    ("Post-secondary degree", "edu_deg", 7),
]

OCCUPATION_GROUPS = [
    ("Managers", "wp_a", 8),
    ("Professionals", "wp_b", 8),
    ("Associate professionals", "wp_c", 7),
    ("Clerical support workers", "wp_d", 5),
    ("Service and sales workers", "wp_e", 4),
    ("Craft and related workers", "wp_f", 3),
    ("Plant and machine operators and assemblers", "wp_g", 3),
    ("Elementary occupations", "wp_h", 2),
    ("Skilled agricultural/fishery or not classifiable", "wp_i", 2),
]

EMPLOYMENT_STATUS_GROUPS = [
    ("Employee", "wp_ee"),
    ("Employer", "wp_er"),
    ("Self-employed", "wp_se"),
    ("Unpaid family worker", "wp_fw"),
]

NON_WORKING_GROUPS = [
    ("Home-maker", "nwp_hm"),
    ("Student", "nwp_st"),
    ("Retired", "nwp_re"),
    ("Unpaid carer", "nwp_care"),
    ("Not in labour force/other", "nwp_oth"),
]

LANGUAGE_GROUPS = [
    ("Cantonese-dominant", "ul_can"),
    ("Putonghua-dominant", "ul_put"),
    ("Other Chinese dialect-dominant", "ul_othchi"),
    ("English-dominant", "ul_eng"),
    ("Other-language-dominant", "ul_oth"),
]

BIRTHPLACE_GROUPS = [
    ("Born in Hong Kong", "born_hk"),
    ("Born in mainland China/Macao/Taiwan", "born_chi"),
    ("Born elsewhere", "born_else"),
]

ETHNICITY_GROUPS = [
    ("Chinese community background", "ethn_chi"),
    ("Filipino community background", "ethn_phi"),
    ("Indonesian community background", "ethn_ind"),
    ("White/international community background", "ethn_wh"),
    ("Other non-Chinese community background", "ethn_oth"),
]

TRUST_LEVELS = ["low", "medium-low", "medium", "medium-high", "high"]
SENSITIVITY_LEVELS = ["low", "medium-low", "medium", "medium-high", "high"]
OPENNESS_LEVELS = ["cautious", "selective", "balanced", "curious", "early-adopter"]
ANSWERING_STYLES = [
    "brief and practical",
    "careful and conditional",
    "story-led but concise",
    "skeptical and evidence-seeking",
    "warm and family-oriented",
    "comparison-driven",
    "direct and price-focused",
]

CHANNELS = [
    "TV",
    "MTR ads",
    "Instagram",
    "Xiaohongshu",
    "YouTube",
    "WhatsApp",
    "local newspapers",
    "community centers",
    "outdoor ads",
    "influencers",
]

PERSONA_FIELDS = [
    "persona_id",
    "dataset_split",
    "group_label",
    "age",
    "age_group",
    "gender",
    "district",
    "area_type",
    "housing_type",
    "household_composition",
    "education_level",
    "occupation",
    "employment_status",
    "income_level",
    "language_profile",
    "migration_or_residency_background",
    "ethnicity_or_community_background",
    "media_habits",
    "shopping_or_consumption_style",
    "values_and_priorities",
    "trust_level",
    "price_sensitivity",
    "novelty_openness",
    "social_status_sensitivity",
    "family_orientation",
    "environmental_or_social_concern",
    "brand_skepticism",
    "likely_campaign_lens",
    "possible_objections",
    "survey_answering_style",
    "response_style",
    "attention_to_price",
    "attention_to_trust",
    "attention_to_family",
    "attention_to_social_status",
    "attention_to_convenience",
    "attention_to_local_identity",
    "attention_to_language_accessibility",
    "likely_channels_seen",
    "short_persona_card",
    "long_persona_card",
    "generation_notes",
]


@dataclass
class DistrictRow:
    name: str
    values: dict[str, Any]

    def num(self, key: str) -> float:
        return parse_number(self.values.get(key, 0))


def parse_number(value: Any) -> float:
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    value = str(value).strip().replace(",", "")
    if value in {"", "-", "N.A.", "NA"}:
        return 0.0
    try:
        return float(value)
    except ValueError:
        return 0.0


def read_census_districts(path: Path = RAW_DC) -> list[DistrictRow]:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Download and unzip {SOURCE_LINKS['district_profile_csv_zip']} first."
        )
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    header = rows[4]
    districts: list[DistrictRow] = []
    for raw in rows[5:]:
        if len(raw) != len(header):
            continue
        record = dict(zip(header, raw))
        dc_class = record.get("dc_class", "")
        name = record.get("dc_eng", "")
        if dc_class in list("ABCDEFGHJKLMNPQRST") and name in DISTRICT_TO_REGION:
            districts.append(DistrictRow(name=name, values=record))
    if len(districts) != 18:
        raise ValueError(f"Expected 18 districts, got {len(districts)}")
    return districts


def weighted_choice(
    rng: random.Random,
    items: Iterable[tuple[Any, float]],
    default: Any | None = None,
) -> Any:
    pairs = [(item, max(0.0, float(weight))) for item, weight in items]
    total = sum(weight for _, weight in pairs)
    if total <= 0:
        if default is not None:
            return default
        return pairs[0][0]
    pick = rng.random() * total
    upto = 0.0
    for item, weight in pairs:
        upto += weight
        if upto >= pick:
            return item
    return pairs[-1][0]


def choose_from_district_fields(
    rng: random.Random,
    district: DistrictRow,
    choices: list[tuple[str, str]] | list[tuple[str, str, int]],
    boost: dict[str, float] | None = None,
) -> Any:
    boost = boost or {}
    weighted = []
    for choice in choices:
        label = choice[0]
        key = choice[1]
        weight = district.num(key) * boost.get(label, 1.0)
        weighted.append((choice, weight))
    return weighted_choice(rng, weighted, choices[0])


def ordinal_from_label(label: str, source: list[tuple[str, str, int]]) -> int:
    for name, _, ordinal in source:
        if label == name:
            return ordinal
    return 0


def age_to_life_stage(age: int) -> str:
    if age < 15:
        return "youth"
    if age < 25:
        return "student or early-career youth"
    if age < 45:
        return "younger adult"
    if age < 65:
        return "midlife adult"
    return "older adult"


def choose_age(rng: random.Random, age_group: str) -> int:
    ranges = {label: bounds for label, _, bounds in AGE_BUCKETS}
    low, high = ranges[age_group]
    if age_group == "65+":
        # Slightly taper very old ages while still representing them.
        return min(high, int(low + rng.betavariate(1.2, 2.5) * (high - low + 1)))
    return rng.randint(low, high)


def choose_gender(rng: random.Random, district: DistrictRow) -> str:
    return weighted_choice(
        rng,
        [("Female", district.num("pop_f")), ("Male", district.num("pop_m"))],
    )


def choose_employment_and_occupation(
    rng: random.Random,
    district: DistrictRow,
    age: int,
    education_level: str,
    ethnicity: str,
    language: str,
    oversample_mode: str,
) -> tuple[str, str]:
    if age < 18:
        return "Student", "Student"
    if age < 24 and rng.random() < 0.55:
        return "Student", "Student"
    if age >= 65 and rng.random() < 0.72:
        return "Retired", "Retired"

    labour_participation = max(0.18, min(0.92, district.num("lfpr_t") / 100))
    if age >= 65:
        labour_participation *= 0.45
    if age < 20:
        labour_participation *= 0.45
    if oversample_mode == "elderly_one_person":
        labour_participation *= 0.35

    if rng.random() > labour_participation:
        status = choose_from_district_fields(rng, district, NON_WORKING_GROUPS)[0]
        if age >= 60 and status == "Student":
            status = "Retired"
        if age < 30 and status == "Retired":
            status = "Student"
        return status, status

    status = choose_from_district_fields(rng, district, EMPLOYMENT_STATUS_GROUPS)[0]

    occ_boost: dict[str, float] = {}
    if education_level in {"Post-secondary degree", "Post-secondary sub-degree"}:
        occ_boost.update({"Managers": 1.5, "Professionals": 2.0, "Associate professionals": 1.6})
    if education_level in {"Primary", "Lower secondary", "No schooling/Pre-primary"}:
        occ_boost.update(
            {
                "Service and sales workers": 1.4,
                "Craft and related workers": 1.4,
                "Plant and machine operators and assemblers": 1.4,
                "Elementary occupations": 1.7,
            }
        )
    if ethnicity in {
        "Filipino community background",
        "Indonesian community background",
    } and oversample_mode in {"non_chinese_language", "international_english"}:
        occ_boost.update({"Elementary occupations": 2.4, "Service and sales workers": 1.5})
    if language == "English-dominant":
        occ_boost.update({"Managers": 1.4, "Professionals": 1.5})
    occupation = choose_from_district_fields(rng, district, OCCUPATION_GROUPS, occ_boost)[0]
    return status, occupation


def occupation_detail(
    rng: random.Random,
    occupation: str,
    employment_status: str,
    age: int,
    ethnicity: str,
) -> str:
    details = {
        "Managers": ["team manager", "small business operator", "operations manager", "branch supervisor"],
        "Professionals": ["teacher", "healthcare professional", "finance professional", "IT professional", "designer"],
        "Associate professionals": ["technician", "para-professional", "marketing executive", "engineering associate"],
        "Clerical support workers": ["administrative clerk", "customer service clerk", "accounts assistant"],
        "Service and sales workers": ["retail sales worker", "restaurant service worker", "beauty or personal service worker"],
        "Craft and related workers": ["repair trades worker", "construction trades worker", "skilled maintenance worker"],
        "Plant and machine operators and assemblers": ["driver", "warehouse equipment operator", "production operator"],
        "Elementary occupations": ["cleaning worker", "security worker", "domestic worker", "delivery helper"],
        "Skilled agricultural/fishery or not classifiable": ["fishing or agricultural worker", "casual worker"],
    }
    if employment_status in NON_WORKING_LABELS or occupation in NON_WORKING_LABELS:
        non_working_details = {
            "Student": [
                "lower-secondary student",
                "upper-secondary student",
                "post-secondary student",
                "student respondent",
            ],
            "Retired": [
                "retired resident",
                "retired former office or service worker",
                "retired household member",
                "retired community-center user",
            ],
            "Home-maker": [
                "home-maker",
                "household manager",
                "family household coordinator",
            ],
            "Unpaid carer": [
                "unpaid family carer",
                "household caregiver",
                "caregiving family member",
            ],
            "Not in labour force/other": [
                "not currently in paid work",
                "between paid work and household duties",
                "economically inactive resident",
            ],
            "Unpaid family worker": [
                "unpaid family business helper",
                "family business support worker",
            ],
        }
        status = employment_status if employment_status in non_working_details else occupation
        choices = non_working_details.get(status, [status.lower()])
        if status == "Student" and age < 15:
            choices = ["lower-secondary student", "student respondent"]
        elif status == "Student" and age >= 18:
            choices = ["post-secondary student", "student respondent"]
        return rng.choice(choices)
    options = details.get(occupation, [occupation.lower()])
    if ethnicity in {"Filipino community background", "Indonesian community background"}:
        options = options + ["domestic worker", "care support worker"]
    if age >= 60:
        options = options + ["part-time service worker"]
    return rng.choice(options)


NON_WORKING_LABELS = {item[0] for item in NON_WORKING_GROUPS} | {"Student", "Retired"}


def choose_income_label(
    rng: random.Random,
    district: DistrictRow,
    employment_status: str,
    occupation: str,
    household_composition: str,
    oversample_mode: str,
) -> tuple[str, int]:
    boost: dict[str, float] = {}
    if employment_status in {"Retired", "Student", "Home-maker", "Unpaid carer"}:
        boost.update({"Under HK$6,000": 1.3, "HK$6,000-9,999": 1.2, "HK$60,000 and over": 0.6})
    if occupation in {"Managers", "Professionals"}:
        boost.update({"HK$40,000-59,999": 1.4, "HK$60,000 and over": 1.8})
    if occupation in {
        "Elementary occupations",
        "Plant and machine operators and assemblers",
        "Craft and related workers",
    }:
        boost.update({"Under HK$6,000": 1.15, "HK$6,000-9,999": 1.25, "HK$10,000-19,999": 1.35})
    if household_composition in {"Three-generation family", "Couple with unmarried children"}:
        boost.update({"HK$40,000-59,999": 1.15, "HK$60,000 and over": 1.2})
    if household_composition == "One-person household":
        boost.update({"Under HK$6,000": 1.25, "HK$6,000-9,999": 1.15, "HK$60,000 and over": 0.75})
    if oversample_mode in {"elderly_one_person", "low_income_public_rental"}:
        boost.update({"Under HK$6,000": 1.5, "HK$6,000-9,999": 1.4, "HK$10,000-19,999": 1.2})
    choice = choose_from_district_fields(rng, district, HOUSEHOLD_INCOME_BANDS, boost)
    return choice[0], choice[2]


def choose_education(
    rng: random.Random,
    district: DistrictRow,
    age: int,
    language: str,
) -> tuple[str, int]:
    if age < 15:
        return "Lower secondary", 3
    boost: dict[str, float] = {}
    if age < 25:
        boost.update({"Upper secondary": 1.4, "Post-secondary sub-degree": 1.3, "Post-secondary degree": 1.3})
    if age >= 65:
        boost.update({"Primary": 1.6, "Lower secondary": 1.25, "Post-secondary degree": 0.75})
    if language == "English-dominant":
        boost.update({"Post-secondary degree": 1.7, "Post-secondary sub-degree": 1.2})
    choice = choose_from_district_fields(rng, district, EDUCATION_LEVELS, boost)
    return choice[0], choice[2]


def choose_language(
    rng: random.Random,
    district: DistrictRow,
    oversample_mode: str,
) -> str:
    boost: dict[str, float] = {}
    if oversample_mode == "non_chinese_language":
        boost.update({"English-dominant": 1.6, "Other-language-dominant": 2.3})
    if oversample_mode == "international_english":
        boost.update({"English-dominant": 2.6, "Other-language-dominant": 1.4})
    return choose_from_district_fields(rng, district, LANGUAGE_GROUPS, boost)[0]


def choose_ethnicity(
    rng: random.Random,
    district: DistrictRow,
    language: str,
    oversample_mode: str,
) -> str:
    boost: dict[str, float] = {}
    if oversample_mode == "non_chinese_language":
        boost.update(
            {
                "Filipino community background": 2.8,
                "Indonesian community background": 2.7,
                "White/international community background": 1.6,
                "Other non-Chinese community background": 2.4,
                "Chinese community background": 0.8,
            }
        )
    if oversample_mode == "international_english":
        boost.update(
            {
                "White/international community background": 3.0,
                "Other non-Chinese community background": 1.9,
                "Filipino community background": 1.5,
                "Chinese community background": 0.85,
            }
        )
    if language in {"English-dominant", "Other-language-dominant"}:
        boost.update({"Chinese community background": 0.75})
    return choose_from_district_fields(rng, district, ETHNICITY_GROUPS, boost)[0]


def choose_birthplace(
    rng: random.Random,
    district: DistrictRow,
    ethnicity: str,
    language: str,
    oversample_mode: str,
) -> str:
    boost: dict[str, float] = {}
    if ethnicity != "Chinese community background":
        boost.update({"Born elsewhere": 2.3, "Born in Hong Kong": 0.75})
    if language == "Putonghua-dominant":
        boost.update({"Born in mainland China/Macao/Taiwan": 1.7})
    if oversample_mode == "international_english":
        boost.update({"Born elsewhere": 2.0})
    return choose_from_district_fields(rng, district, BIRTHPLACE_GROUPS, boost)[0]


def choose_housing(
    rng: random.Random,
    district: DistrictRow,
    income_ordinal: int | None,
    oversample_mode: str,
) -> str:
    boost: dict[str, float] = {}
    if income_ordinal is not None and income_ordinal <= 3:
        boost.update({"Public rental housing": 1.45, "Temporary housing": 1.25, "Private permanent housing": 0.8})
    if income_ordinal is not None and income_ordinal >= 6:
        boost.update({"Private permanent housing": 1.5, "Public rental housing": 0.65})
    if oversample_mode in {"elderly_one_person", "low_income_public_rental"}:
        boost.update({"Public rental housing": 1.9, "Subsidised home ownership housing": 1.2})
    return choose_from_district_fields(rng, district, HOUSING_TYPES, boost)[0]


def choose_household(
    rng: random.Random,
    district: DistrictRow,
    age: int,
    oversample_mode: str,
) -> str:
    if age < 18:
        youth_households = [
            ("Couple with unmarried children", district.num("dhc_2") * 2.4),
            ("Lone parent with unmarried children", district.num("dhc_3") * 1.5),
            ("Three-generation family", district.num("dhc_5") * 1.4),
            ("Other related household", district.num("dhc_6") * 1.1),
            ("Couple with parent(s)", district.num("dhc_4") * 0.8),
        ]
        return weighted_choice(rng, youth_households, "Couple with unmarried children")
    boost: dict[str, float] = {}
    if age < 25:
        boost.update({"Couple with unmarried children": 1.5, "Three-generation family": 1.25, "One-person household": 0.45})
    if 25 <= age < 45:
        boost.update({"Couple household": 1.1, "Couple with unmarried children": 1.25, "Non-relative household": 1.15})
    if age >= 65:
        boost.update({"One-person household": 1.55, "Couple household": 1.2, "Three-generation family": 1.15})
    if oversample_mode == "elderly_one_person":
        boost.update({"One-person household": 4.0})
    if oversample_mode == "care_or_lone_parent":
        boost.update({"Lone parent with unmarried children": 2.4, "Other related household": 1.4, "Three-generation family": 1.4})
    return choose_from_district_fields(rng, district, HOUSEHOLD_COMPOSITIONS, boost)[0]


def select_oversample_mode(rng: random.Random, index: int) -> str:
    # 85 percent base census-weighted cases, 15 percent controlled oversamples.
    if index < 850:
        return "base_census_weighted"
    return weighted_choice(
        rng,
        [
            ("non_chinese_language", 35),
            ("elderly_one_person", 30),
            ("low_income_public_rental", 20),
            ("international_english", 10),
            ("care_or_lone_parent", 5),
        ],
    )


def district_for_mode(
    rng: random.Random,
    districts: list[DistrictRow],
    oversample_mode: str,
) -> DistrictRow:
    if oversample_mode == "base_census_weighted":
        return weighted_choice(rng, [(d, d.num("t_pop")) for d in districts])
    if oversample_mode == "non_chinese_language":
        return weighted_choice(
            rng,
            [
                (d, d.num("ethn_phi") + d.num("ethn_ind") + d.num("ethn_wh") + d.num("ethn_oth"))
                for d in districts
            ],
        )
    if oversample_mode == "international_english":
        return weighted_choice(rng, [(d, d.num("ul_eng") + d.num("born_else")) for d in districts])
    if oversample_mode == "elderly_one_person":
        return weighted_choice(rng, [(d, d.num("age_5") + d.num("dhc_7")) for d in districts])
    if oversample_mode == "low_income_public_rental":
        return weighted_choice(rng, [(d, d.num("pop_pub") + d.num("dhi_1") + d.num("dhi_2")) for d in districts])
    if oversample_mode == "care_or_lone_parent":
        return weighted_choice(rng, [(d, d.num("nwp_care") + d.num("dhc_3")) for d in districts])
    return weighted_choice(rng, [(d, d.num("t_pop")) for d in districts])


def make_skeleton(
    rng: random.Random,
    persona_index: int,
    districts: list[DistrictRow],
) -> dict[str, Any]:
    oversample_mode = select_oversample_mode(rng, persona_index)
    district = district_for_mode(rng, districts, oversample_mode)

    age_boost: dict[str, float] = {}
    if oversample_mode == "elderly_one_person":
        age_boost = {"65+": 3.2, "45-64": 1.2, "<15": 0.2}
    elif oversample_mode == "care_or_lone_parent":
        age_boost = {"25-44": 1.4, "45-64": 1.35, "65+": 0.6}
    age_choice = choose_from_district_fields(rng, district, AGE_BUCKETS, age_boost)
    age_group = age_choice[0]
    age = choose_age(rng, age_group)
    gender = choose_gender(rng, district)

    language = choose_language(rng, district, oversample_mode)
    ethnicity = choose_ethnicity(rng, district, language, oversample_mode)
    birthplace = choose_birthplace(rng, district, ethnicity, language, oversample_mode)
    education, education_ord = choose_education(rng, district, age, language)
    household = choose_household(rng, district, age, oversample_mode)
    employment_status, occupation_group = choose_employment_and_occupation(
        rng, district, age, education, ethnicity, language, oversample_mode
    )
    income, income_ord = choose_income_label(
        rng, district, employment_status, occupation_group, household, oversample_mode
    )
    housing = choose_housing(rng, district, income_ord, oversample_mode)
    occupation = occupation_detail(rng, occupation_group, employment_status, age, ethnicity)

    region = DISTRICT_TO_REGION[district.name]
    area_type = f"{region}; {DISTRICT_AREA_HINT[district.name]}"
    return {
        "persona_id": f"HKP{persona_index + 1:04d}",
        "dataset_split": "pool_1000",
        "group_label": "",
        "age": age,
        "age_group": age_group,
        "gender": gender,
        "district": district.name,
        "area_type": area_type,
        "housing_type": housing,
        "household_composition": household,
        "education_level": education,
        "education_ordinal": education_ord,
        "occupation_group": occupation_group,
        "occupation": occupation,
        "employment_status": employment_status,
        "income_level": income,
        "income_ordinal": income_ord,
        "language_profile": enrich_language_profile(rng, language, district, education, ethnicity),
        "language_base": language,
        "migration_or_residency_background": enrich_residency_background(rng, birthplace, ethnicity),
        "birthplace_base": birthplace,
        "ethnicity_or_community_background": ethnicity,
        "oversample_mode": oversample_mode,
    }


def enrich_language_profile(
    rng: random.Random,
    language: str,
    district: DistrictRow,
    education: str,
    ethnicity: str,
) -> str:
    english_literacy = district.num("readeng_ablepctn") / 100
    chinese_literacy = district.num("readchi_ablepctn") / 100
    parts: list[str] = []
    if language == "Cantonese-dominant":
        parts.append("Cantonese is the everyday language")
        if rng.random() < english_literacy:
            parts.append("reads some English")
        if rng.random() < 0.45:
            parts.append("understands some Putonghua")
    elif language == "Putonghua-dominant":
        parts.append("Putonghua is easiest")
        parts.append("uses Cantonese for local errands")
        if rng.random() < english_literacy:
            parts.append("reads some English")
    elif language == "Other Chinese dialect-dominant":
        parts.append("uses another Chinese dialect at home")
        parts.append("uses Cantonese in public")
        if rng.random() < english_literacy:
            parts.append("reads basic English")
    elif language == "English-dominant":
        parts.append("English is easiest")
        if rng.random() < chinese_literacy:
            parts.append("uses some Cantonese for daily needs")
        if ethnicity == "Chinese community background":
            parts.append("often switches between English and Cantonese")
    else:
        parts.append("uses a non-Chinese home language")
        parts.append("uses English or simple Cantonese for services")
    if education in {"Post-secondary degree", "Post-secondary sub-degree"} and "reads some English" not in parts:
        parts.append("can read English materials")
    return "; ".join(parts)


def enrich_residency_background(
    rng: random.Random,
    birthplace: str,
    ethnicity: str,
) -> str:
    if birthplace == "Born in Hong Kong":
        if ethnicity == "Chinese community background":
            return rng.choice(
                [
                    "Hong Kong-born long-term resident",
                    "Hong Kong-born resident with family roots in the city",
                    "Hong Kong-born resident with local schooling",
                ]
            )
        return rng.choice(
            [
                "Hong Kong-born resident from a non-Chinese community",
                "Long-term Hong Kong resident from a minority community",
            ]
        )
    if birthplace == "Born in mainland China/Macao/Taiwan":
        return rng.choice(
            [
                "Moved to Hong Kong from mainland China/Macao/Taiwan years ago",
                "Cross-border family or migration background within Greater China",
                "Long-term resident who was born elsewhere in Greater China",
            ]
        )
    return rng.choice(
        [
            "Born outside Greater China and now resident in Hong Kong",
            "International migration background with Hong Kong residency",
            "Longer-term resident with overseas birthplace",
        ]
    )


def derive_psychographics(rng: random.Random, p: dict[str, Any]) -> dict[str, Any]:
    income = p["income_ordinal"]
    age = p["age"]
    housing = p["housing_type"]
    education = p["education_ordinal"]
    family_household = p["household_composition"] in {
        "Couple with unmarried children",
        "Lone parent with unmarried children",
        "Three-generation family",
        "Couple with parent(s)",
    }
    private_or_high_income = housing == "Private permanent housing" and income >= 5
    lower_income = income <= 3 or housing in {"Public rental housing", "Temporary housing"}
    professional = p["occupation_group"] in {"Managers", "Professionals", "Associate professionals"}
    non_chinese = p["ethnicity_or_community_background"] != "Chinese community background"

    price_score = clamp_int(3 + (1 if lower_income else 0) + (1 if income <= 2 else 0) - (1 if income >= 6 else 0) + rng.choice([-1, 0, 0, 1]), 1, 5)
    trust_score = clamp_int(3 + (1 if professional else 0) - (1 if p["brand_skepticism_seed"] else 0) + rng.choice([-1, 0, 0, 1]), 1, 5)
    novelty_score = clamp_int(3 + (1 if age < 35 else 0) + (1 if education >= 6 else 0) - (1 if age >= 65 else 0) + rng.choice([-1, 0, 1]), 1, 5)
    status_score = clamp_int(2 + (1 if private_or_high_income else 0) + (1 if professional else 0) + rng.choice([-1, 0, 1]), 1, 5)
    family_score = clamp_int(3 + (1 if family_household else 0) + (1 if age >= 45 else 0) + rng.choice([-1, 0, 0, 1]), 1, 5)
    social_score = clamp_int(3 + (1 if education >= 6 else 0) + (1 if age < 45 else 0) + rng.choice([-1, 0, 0, 1]), 1, 5)
    skepticism_score = clamp_int(3 + (1 if price_score >= 4 else 0) + (1 if trust_score <= 2 else 0) + rng.choice([-1, 0, 0, 1]), 1, 5)
    convenience_score = clamp_int(3 + (1 if p["employment_status"] == "Employee" else 0) + (1 if age < 45 else 0) + rng.choice([-1, 0, 1]), 1, 5)
    local_identity_score = clamp_int(3 + (1 if p["birthplace_base"] == "Born in Hong Kong" else 0) + (1 if age >= 45 else 0) - (1 if non_chinese else 0) + rng.choice([-1, 0, 0, 1]), 1, 5)
    lang_access_score = clamp_int(2 + (2 if non_chinese else 0) + (1 if p["language_base"] != "Cantonese-dominant" else 0) + rng.choice([-1, 0, 1]), 1, 5)

    return {
        "trust_level": level_from_score(trust_score, TRUST_LEVELS),
        "price_sensitivity": level_from_score(price_score, SENSITIVITY_LEVELS),
        "novelty_openness": level_from_score(novelty_score, OPENNESS_LEVELS),
        "social_status_sensitivity": level_from_score(status_score, SENSITIVITY_LEVELS),
        "family_orientation": level_from_score(family_score, SENSITIVITY_LEVELS),
        "environmental_or_social_concern": level_from_score(social_score, SENSITIVITY_LEVELS),
        "brand_skepticism": level_from_score(skepticism_score, SENSITIVITY_LEVELS),
        "attention_to_price": price_score,
        "attention_to_trust": trust_score,
        "attention_to_family": family_score,
        "attention_to_social_status": status_score,
        "attention_to_convenience": convenience_score,
        "attention_to_local_identity": local_identity_score,
        "attention_to_language_accessibility": lang_access_score,
    }


def clamp_int(value: int, low: int, high: int) -> int:
    return max(low, min(high, int(value)))


def level_from_score(score: int, labels: list[str]) -> str:
    return labels[clamp_int(score, 1, 5) - 1]


def choose_media_and_channels(rng: random.Random, p: dict[str, Any]) -> tuple[str, str]:
    age = p["age"]
    channels: list[str] = []
    if age < 25:
        channels += ["Instagram", "YouTube", "influencers"]
        if rng.random() < 0.45:
            channels.append("Xiaohongshu")
    elif age < 45:
        channels += ["MTR ads", "YouTube", "WhatsApp", "Instagram"]
        if rng.random() < 0.35:
            channels.append("Xiaohongshu")
    elif age < 65:
        channels += ["TV", "WhatsApp", "MTR ads", "outdoor ads"]
        if rng.random() < 0.45:
            channels.append("YouTube")
    else:
        channels += ["TV", "WhatsApp", "local newspapers", "community centers"]
        if rng.random() < 0.35:
            channels.append("outdoor ads")
    if p["language_base"] == "English-dominant":
        channels += ["YouTube", "Instagram"]
    if p["housing_type"] == "Public rental housing":
        channels.append("community centers")
    if p["district"] in {"Yau Tsim Mong", "Central and Western", "Wan Chai", "Kwun Tong"}:
        channels.append("outdoor ads")
    unique = []
    for ch in channels:
        if ch not in unique and ch in CHANNELS:
            unique.append(ch)
    rng.shuffle(unique)
    selected = unique[: rng.randint(3, 5)]
    habit_templates = [
        "Checks {primary} regularly and notices {secondary} during commuting or errands.",
        "Gets information through {primary}, with occasional exposure to {secondary}.",
        "Mostly relies on {primary}; {secondary} can reinforce a message if it feels credible.",
    ]
    primary = selected[0]
    secondary = ", ".join(selected[1:3]) if len(selected) > 1 else selected[0]
    return rng.choice(habit_templates).format(primary=primary, secondary=secondary), "; ".join(selected)


def choose_values_and_campaign_fields(rng: random.Random, p: dict[str, Any]) -> dict[str, str]:
    values_pool = []
    if p["attention_to_price"] >= 4:
        values_pool.append("fair pricing")
    if p["attention_to_trust"] >= 4:
        values_pool.append("proof and reliability")
    if p["attention_to_family"] >= 4:
        values_pool.append("family well-being")
    if p["attention_to_convenience"] >= 4:
        values_pool.append("convenience")
    if p["attention_to_local_identity"] >= 4:
        values_pool.append("local relevance")
    if p["attention_to_language_accessibility"] >= 4:
        values_pool.append("clear language access")
    if p["environmental_or_social_concern"] in {"medium-high", "high"}:
        values_pool.append("social and environmental responsibility")
    values_pool += ["practical benefits", "respectful communication", "low hassle"]
    values = dedupe(values_pool)[:3]

    objections = []
    if p["attention_to_price"] >= 4:
        objections.append("unclear total cost or hidden fees")
    if p["attention_to_trust"] <= 2 or p["brand_skepticism"] in {"medium-high", "high"}:
        objections.append("claims that sound too polished without evidence")
    if p["attention_to_language_accessibility"] >= 4:
        objections.append("materials that are hard to understand in preferred languages")
    if p["attention_to_convenience"] >= 4:
        objections.append("extra steps or inconvenient redemption")
    if p["attention_to_family"] >= 4:
        objections.append("benefits that do not fit family needs")
    if not objections:
        objections.append(rng.choice(["vague benefits", "weak proof points", "message that feels generic"]))

    shopping = shopping_style(rng, p)
    lens = campaign_lens(rng, p, values)
    answer_style = rng.choice(ANSWERING_STYLES)
    return {
        "shopping_or_consumption_style": shopping,
        "values_and_priorities": "; ".join(values),
        "likely_campaign_lens": lens,
        "possible_objections": "; ".join(dedupe(objections)[:3]),
        "survey_answering_style": answer_style,
        "response_style": answer_style,
    }


def dedupe(items: Iterable[str]) -> list[str]:
    seen = set()
    output = []
    for item in items:
        if item not in seen:
            seen.add(item)
            output.append(item)
    return output


def shopping_style(rng: random.Random, p: dict[str, Any]) -> str:
    if p["attention_to_price"] >= 4:
        return rng.choice(
            [
                "compares prices and waits for promotions",
                "checks value carefully before switching",
                "uses discounts but avoids offers that feel gimmicky",
            ]
        )
    if p["novelty_openness"] in {"curious", "early-adopter"}:
        return rng.choice(
            [
                "will try new services after a quick credibility check",
                "mixes online discovery with familiar local options",
                "responds to fresh ideas when the benefit is concrete",
            ]
        )
    if p["social_status_sensitivity"] in {"medium-high", "high"}:
        return rng.choice(
            [
                "notices quality cues and peer signals",
                "prefers brands that feel reputable but not flashy",
                "compares both function and image before buying",
            ]
        )
    return rng.choice(
        [
            "sticks with familiar providers unless there is a clear reason to switch",
            "practical and routine-driven",
            "balances convenience, price, and habit",
        ]
    )


def campaign_lens(rng: random.Random, p: dict[str, Any], values: list[str]) -> str:
    if "fair pricing" in values:
        return "Will first check affordability, fees, and whether the offer saves money in real life."
    if "clear language access" in values:
        return "Will look for clear, accessible wording and service support in a comfortable language."
    if "family well-being" in values:
        return "Will judge whether the campaign helps household or family routines rather than only the individual."
    if "proof and reliability" in values:
        return "Will look for evidence, warranties, service history, or a trusted messenger."
    if p["novelty_openness"] in {"curious", "early-adopter"}:
        return "Will notice novelty but still needs a concrete benefit and low effort."
    return rng.choice(
        [
            "Will evaluate the message through everyday practicality and local relevance.",
            "Will respond if the campaign is useful, respectful, and easy to act on.",
        ]
    )


def make_cards(rng: random.Random, p: dict[str, Any]) -> tuple[str, str]:
    first_channel = p["likely_channels_seen"].split("; ")[0]
    occ_article = article_for(p["occupation"])
    short = (
        f"A {p['age']}-year-old {p['gender'].lower()} resident in {p['district']} living in "
        f"{p['housing_type'].lower()} with a household pattern of {p['household_composition'].lower()}. "
        f"They are {occ_article} {p['occupation'].lower()} with {p['education_level'].lower()} education, "
        f"and tend to view campaigns through {p['values_and_priorities'].split('; ')[0]}. "
        f"They usually answer in a {p['survey_answering_style']} way and often notice {first_channel}."
    )
    if p["language_base"] != "Cantonese-dominant":
        short += f" Language accessibility matters because their profile is: {p['language_profile']}."

    household_sentence = household_sentence_for(p)
    work_sentence = work_sentence_for(p)
    media_sentence = media_sentence_for(p)
    lens_sentence = lens_sentence_for(p)
    objection_sentence = objection_sentence_for(p)
    style_sentence = style_sentence_for(p)
    identity_sentence = identity_sentence_for(p)

    paragraphs = [
        identity_sentence,
        household_sentence,
        work_sentence,
        media_sentence,
        lens_sentence,
        objection_sentence,
        style_sentence,
    ]
    long_card = " ".join(paragraphs)
    words = long_card.split()
    if len(words) < 100:
        long_card += " In a survey, they can give specific reactions about price, trust, convenience, and whether the message feels relevant to their everyday context."
    elif len(words) > 180:
        long_card = " ".join(words[:176]).rstrip(",.;") + "."
    return short, long_card


def article_for(text: str) -> str:
    return "an" if text[:1].lower() in {"a", "e", "i", "o", "u"} else "a"


def household_sentence_for(p: dict[str, Any]) -> str:
    return (
        f"They live in {p['housing_type'].lower()} and their household pattern is "
        f"{p['household_composition'].lower()}, with a household income band of {p['income_level']}."
    )


def work_sentence_for(p: dict[str, Any]) -> str:
    return (
        f"Their current status is {p['employment_status'].lower()} and the occupation cue is "
        f"{p['occupation'].lower()}, while their education level is {p['education_level'].lower()}."
    )


def media_sentence_for(p: dict[str, Any]) -> str:
    return f"They usually encounter campaign information this way: {p['media_habits']}"


def lens_sentence_for(p: dict[str, Any]) -> str:
    return (
        f"The campaign lens is practical: {p['likely_campaign_lens']} "
        f"Their main priorities are {p['values_and_priorities']}."
    )


def objection_sentence_for(p: dict[str, Any]) -> str:
    return f"Likely objections include {p['possible_objections']}."


def style_sentence_for(p: dict[str, Any]) -> str:
    return (
        f"Their survey style is {p['survey_answering_style']}, with {p['brand_skepticism']} brand skepticism, "
        f"{p['price_sensitivity']} price sensitivity, and {p['novelty_openness']} openness to novelty."
    )


def identity_note(p: dict[str, Any]) -> str:
    return (
        f"{p['migration_or_residency_background']}; "
        f"{p['ethnicity_or_community_background']}; {p['language_profile']}."
    )


def identity_sentence_for(p: dict[str, Any]) -> str:
    return (
        f"{identity_note(p)} This synthetic persona is {p['age']} and lives in {p['district']}, "
        f"within a {p['area_type'].split('; ', 1)[1]}."
    )


def create_attention_seed(rng: random.Random, p: dict[str, Any]) -> None:
    p["brand_skepticism_seed"] = rng.random() < 0.34


def make_persona(
    rng: random.Random,
    skeleton: dict[str, Any],
) -> dict[str, Any]:
    p = dict(skeleton)
    create_attention_seed(rng, p)
    p.update(derive_psychographics(rng, p))
    media_habits, channels = choose_media_and_channels(rng, p)
    p["media_habits"] = media_habits
    p["likely_channels_seen"] = channels
    p.update(choose_values_and_campaign_fields(rng, p))
    short, long = make_cards(rng, p)
    p["short_persona_card"] = short
    p["long_persona_card"] = long
    p["generation_notes"] = generation_note_for(p)
    for transient in [
        "education_ordinal",
        "income_ordinal",
        "occupation_group",
        "language_base",
        "birthplace_base",
        "oversample_mode",
        "brand_skepticism_seed",
    ]:
        p[f"_{transient}"] = p.pop(transient)
    return p


def generation_note_for(p: dict[str, Any]) -> str:
    mode = p.get("oversample_mode") or p.get("_oversample_mode")
    if mode == "base_census_weighted":
        return "Generated from census-weighted district distributions; card generated and validated sequentially."
    labels = {
        "non_chinese_language": "controlled oversample for non-Chinese or non-Cantonese language accessibility",
        "elderly_one_person": "controlled oversample for older one-person households",
        "low_income_public_rental": "controlled oversample for lower-income public-rental residents",
        "international_english": "controlled oversample for international/English-dominant residents",
        "care_or_lone_parent": "controlled oversample for lone-parent/caregiving household patterns",
    }
    return f"{labels.get(mode, mode)}; card generated and validated sequentially."


def feature_vector(p: dict[str, Any], district_profiles: dict[str, dict[str, float]]) -> list[float]:
    age_norm = p["age"] / 90
    income_norm = p["_income_ordinal"] / 7
    education_norm = p["_education_ordinal"] / 7
    profile = district_profiles[p["district"]]
    return [
        age_norm,
        income_norm,
        education_norm,
        1.0 if p["gender"] == "Female" else 0.0,
        1.0 if p["housing_type"] == "Public rental housing" else 0.0,
        1.0 if p["housing_type"] == "Private permanent housing" else 0.0,
        1.0 if "One-person" in p["household_composition"] else 0.0,
        1.0 if "children" in p["household_composition"].lower() else 0.0,
        1.0 if p["employment_status"] in NON_WORKING_LABELS else 0.0,
        1.0 if p["_occupation_group"] in {"Managers", "Professionals", "Associate professionals"} else 0.0,
        1.0 if p["_occupation_group"] in {"Service and sales workers", "Elementary occupations"} else 0.0,
        1.0 if p["_language_base"] == "Cantonese-dominant" else 0.0,
        1.0 if p["_language_base"] == "English-dominant" else 0.0,
        1.0 if p["ethnicity_or_community_background"] != "Chinese community background" else 0.0,
        1.0 if "Born in Hong Kong" in p["migration_or_residency_background"] else 0.0,
        profile["district_income_norm"],
        profile["district_public_housing_share"],
        profile["district_non_chinese_share"],
        profile["district_elderly_share"],
    ]


def standardize(vectors: list[list[float]]) -> list[list[float]]:
    cols = list(zip(*vectors))
    means = [statistics.mean(c) for c in cols]
    stdevs = [statistics.pstdev(c) or 1.0 for c in cols]
    return [[(x - means[i]) / stdevs[i] for i, x in enumerate(vec)] for vec in vectors]


def kmeans(
    vectors: list[list[float]],
    k: int,
    rng: random.Random,
    max_iter: int = 80,
) -> list[int]:
    vectors = standardize(vectors)
    centroids = [vectors[i] for i in rng.sample(range(len(vectors)), k)]
    assignments = [0] * len(vectors)
    for _ in range(max_iter):
        changed = False
        for i, vec in enumerate(vectors):
            distances = [sqdist(vec, c) for c in centroids]
            new = min(range(k), key=lambda idx: distances[idx])
            if assignments[i] != new:
                assignments[i] = new
                changed = True
        if not changed:
            break
        buckets: dict[int, list[list[float]]] = defaultdict(list)
        for assignment, vec in zip(assignments, vectors):
            buckets[assignment].append(vec)
        for idx in range(k):
            if buckets[idx]:
                centroids[idx] = mean_vector(buckets[idx])
            else:
                centroids[idx] = vectors[rng.randrange(len(vectors))]
    return assignments


def sqdist(a: list[float], b: list[float]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


def mean_vector(vectors: list[list[float]]) -> list[float]:
    return [sum(col) / len(col) for col in zip(*vectors)]


def district_profiles(districts: list[DistrictRow]) -> dict[str, dict[str, float]]:
    max_income = max(d.num("ma_hh") for d in districts) or 1
    return {
        d.name: {
            "district_income_norm": d.num("ma_hh") / max_income,
            "district_public_housing_share": d.num("pop_pub") / max(1, d.num("t_pop")),
            "district_non_chinese_share": (
                d.num("ethn_phi") + d.num("ethn_ind") + d.num("ethn_wh") + d.num("ethn_oth")
            )
            / max(1, d.num("t_pop")),
            "district_elderly_share": d.num("age_5") / max(1, d.num("t_pop")),
        }
        for d in districts
    }


def infer_group_labels(personas: list[dict[str, Any]], assignments: list[int]) -> dict[int, str]:
    grouped: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for p, a in zip(personas, assignments):
        grouped[a].append(p)
    summaries: list[tuple[int, str, int]] = []
    for cluster_id, members in grouped.items():
        ages = [p["age"] for p in members]
        median_age = statistics.median(ages)
        top_housing = Counter(p["housing_type"] for p in members).most_common(1)[0][0]
        top_occ = Counter(p["_occupation_group"] for p in members).most_common(1)[0][0]
        top_income = Counter(p["income_level"] for p in members).most_common(1)[0][0]
        top_area = Counter(DISTRICT_TO_REGION[p["district"]] for p in members).most_common(1)[0][0]
        non_chinese_share = sum(
            p["ethnicity_or_community_background"] != "Chinese community background" for p in members
        ) / len(members)
        english_share = sum(p["_language_base"] == "English-dominant" for p in members) / len(members)
        one_person_share = sum(p["household_composition"] == "One-person household" for p in members) / len(members)
        family_share = sum("children" in p["household_composition"].lower() for p in members) / len(members)
        if non_chinese_share >= 0.35 or english_share >= 0.30:
            prefix = "Non-Chinese and multilingual"
        elif median_age >= 65 or one_person_share >= 0.45:
            prefix = "Older and one-person"
        elif median_age < 25:
            prefix = "Youth and early-stage"
        elif top_occ in {"Managers", "Professionals", "Associate professionals"}:
            prefix = "Higher-education professional"
        elif top_housing == "Public rental housing":
            prefix = "Public-rental practical"
        elif family_share >= 0.45:
            prefix = "Family-household"
        elif top_income in {"HK$40,000-59,999", "HK$60,000 and over"}:
            prefix = "Higher-income private-market"
        else:
            prefix = "Middle-income everyday"

        qualifier = ""
        if top_area == "New Territories":
            qualifier = "new-town"
        elif top_area == "Kowloon":
            qualifier = "Kowloon urban"
        else:
            qualifier = "Hong Kong Island urban"
        label = f"{prefix} {qualifier} segment"
        summaries.append((cluster_id, label, len(members)))

    # Ensure labels are unique while preserving the evidence-derived phrase.
    seen: Counter[str] = Counter()
    output = {}
    for cluster_id, label, _ in sorted(summaries):
        seen[label] += 1
        output[cluster_id] = label if seen[label] == 1 else f"{label} {seen[label]}"
    return output


def validate_persona(p: dict[str, Any], seen_cards: set[str]) -> list[str]:
    errors = []
    required = [field for field in PERSONA_FIELDS if field not in {"group_label"}]
    for field in required:
        if field not in p or p[field] in {"", None}:
            errors.append(f"{p.get('persona_id', '<missing>')}: missing {field}")
    text = f"{p.get('short_persona_card', '')} {p.get('long_persona_card', '')}"
    card_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if card_hash in seen_cards:
        errors.append(f"{p['persona_id']}: duplicate persona card")
    if re.search(r"\b(Mr|Mrs|Ms|Miss|Dr)\.?\s+[A-Z][a-z]+", text):
        errors.append(f"{p['persona_id']}: possible real-name pattern")
    if re.search(r"\b\d{1,4}\s+[A-Z][A-Za-z]+\s+(Road|Street|Avenue|Lane|Drive)\b", text):
        errors.append(f"{p['persona_id']}: possible exact address pattern")
    if len(p.get("long_persona_card", "").split()) < 95:
        errors.append(f"{p['persona_id']}: long card too short")
    if len(p.get("long_persona_card", "").split()) > 185:
        errors.append(f"{p['persona_id']}: long card too long")
    if not errors:
        seen_cards.add(card_hash)
    return errors


def generate_pool(districts: list[DistrictRow]) -> list[dict[str, Any]]:
    rng = random.Random(SEED)
    skeletons = [make_skeleton(rng, i, districts) for i in range(POOL_SIZE)]
    personas: list[dict[str, Any]] = []
    seen_cards: set[str] = set()
    for skeleton in skeletons:
        # The retry loop keeps generation sequential and avoids accepting a weak card.
        for attempt in range(8):
            p = make_persona(rng, skeleton)
            errors = validate_persona(p, seen_cards)
            if not errors:
                personas.append(p)
                break
            if attempt == 7:
                raise ValueError("; ".join(errors))
    profiles = district_profiles(districts)
    vectors = [feature_vector(p, profiles) for p in personas]
    assignments = kmeans(vectors, k=12, rng=random.Random(SEED + 1))
    labels = infer_group_labels(personas, assignments)
    for p, assignment in zip(personas, assignments):
        p["group_label"] = labels[assignment]
        p["_cluster_id"] = assignment
    return personas


def select_curated_panel(personas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups = defaultdict(list)
    for p in personas:
        groups[p["group_label"]].append(p)

    quotas = proportional_quotas({g: len(m) for g, m in groups.items()}, CURATED_SIZE, min_each=3)
    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    global_seen: Counter[str] = Counter()
    for group, quota in sorted(quotas.items()):
        candidates = groups[group]
        group_selected: list[dict[str, Any]] = []
        while len(group_selected) < quota:
            best = max(
                (p for p in candidates if p["persona_id"] not in selected_ids),
                key=lambda p: diversity_score(p, group_selected, selected, global_seen),
            )
            group_selected.append(best)
            selected.append(best)
            selected_ids.add(best["persona_id"])
            for key in diversity_keys(best):
                global_seen[key] += 1
    # If rounding underfilled, add farthest coverage candidates.
    while len(selected) < CURATED_SIZE:
        remaining = [p for p in personas if p["persona_id"] not in selected_ids]
        best = max(remaining, key=lambda p: diversity_score(p, [], selected, global_seen))
        selected.append(best)
        selected_ids.add(best["persona_id"])
        for key in diversity_keys(best):
            global_seen[key] += 1
    selected = selected[:CURATED_SIZE]
    curated = []
    for p in selected:
        row = dict(p)
        row["dataset_split"] = "curated_100"
        curated.append(row)
    curated.sort(key=lambda p: p["persona_id"])
    return curated


def proportional_quotas(counts: dict[str, int], total: int, min_each: int = 0) -> dict[str, int]:
    raw = {k: v / sum(counts.values()) * total for k, v in counts.items()}
    quotas = {k: max(min_each, int(math.floor(v))) for k, v in raw.items()}
    while sum(quotas.values()) > total:
        key = max(quotas, key=lambda k: (quotas[k] - raw[k], quotas[k]))
        quotas[key] -= 1
    while sum(quotas.values()) < total:
        key = max(raw, key=lambda k: raw[k] - quotas[k])
        quotas[key] += 1
    return quotas


def diversity_keys(p: dict[str, Any]) -> list[str]:
    return [
        f"group:{p['group_label']}",
        f"district:{p['district']}",
        f"age:{p['age_group']}",
        f"income:{p['income_level']}",
        f"housing:{p['housing_type']}",
        f"education:{p['education_level']}",
        f"language:{p['_language_base']}",
        f"occupation:{p['_occupation_group']}",
        f"migration:{p['_birthplace_base']}",
        f"trust:{p['trust_level']}",
        f"price:{p['price_sensitivity']}",
        f"novelty:{p['novelty_openness']}",
    ]


def diversity_score(
    p: dict[str, Any],
    group_selected: list[dict[str, Any]],
    all_selected: list[dict[str, Any]],
    global_seen: Counter[str],
) -> float:
    score = 0.0
    for key in diversity_keys(p):
        score += 1.0 / (1.0 + global_seen[key])
    if group_selected:
        same_district = sum(q["district"] == p["district"] for q in group_selected)
        same_age = sum(q["age_group"] == p["age_group"] for q in group_selected)
        score -= same_district * 0.7 + same_age * 0.5
    if all_selected:
        score += min_feature_distance(p, all_selected) * 0.4
    return score


def min_feature_distance(p: dict[str, Any], selected: list[dict[str, Any]]) -> float:
    def vec(x: dict[str, Any]) -> list[float]:
        return [
            x["age"] / 90,
            x["_income_ordinal"] / 7,
            x["_education_ordinal"] / 7,
            x["attention_to_price"] / 5,
            x["attention_to_trust"] / 5,
            x["attention_to_family"] / 5,
            x["attention_to_language_accessibility"] / 5,
        ]

    pv = vec(p)
    return min(math.sqrt(sqdist(pv, vec(q))) for q in selected)


def output_row(p: dict[str, Any]) -> dict[str, Any]:
    return {field: p[field] for field in PERSONA_FIELDS}


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=PERSONA_FIELDS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(output_row(row))


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(output_row(row), ensure_ascii=False) + "\n")


def distribution_table(rows: list[dict[str, Any]], field: str) -> list[tuple[str, int, float]]:
    counts = Counter(row[field] for row in rows)
    total = len(rows)
    return [(k, v, round(v / total * 100, 1)) for k, v in counts.most_common()]


def md_table(rows: list[tuple[Any, ...]], headers: list[str]) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(out)


def census_distribution_summary(districts: list[DistrictRow]) -> dict[str, list[tuple[str, int, float]]]:
    total = sum(d.num("t_pop") for d in districts)
    district_rows = [(d.name, int(d.num("t_pop")), round(d.num("t_pop") / total * 100, 1)) for d in districts]
    age_rows = []
    for label, key, _ in AGE_BUCKETS:
        value = sum(d.num(key) for d in districts)
        age_rows.append((label, int(value), round(value / total * 100, 1)))
    eth_rows = []
    for label, key in ETHNICITY_GROUPS:
        value = sum(d.num(key) for d in districts)
        eth_rows.append((label, int(value), round(value / total * 100, 1)))
    return {"district": district_rows, "age": age_rows, "ethnicity": eth_rows}


def validation_report(
    pool: list[dict[str, Any]],
    curated: list[dict[str, Any]],
    districts: list[DistrictRow],
) -> str:
    checks = []
    checks.append(("Pool row count", len(pool) == 1000, str(len(pool))))
    checks.append(("Curated row count", len(curated) == 100, str(len(curated))))
    checks.append(("Duplicate short cards", len({p["short_persona_card"] for p in pool}) == len(pool), "0 duplicates" if len({p["short_persona_card"] for p in pool}) == len(pool) else "duplicates found"))
    checks.append(("Duplicate long cards", len({p["long_persona_card"] for p in pool}) == len(pool), "0 duplicates" if len({p["long_persona_card"] for p in pool}) == len(pool) else "duplicates found"))
    checks.append(("No real-name/title pattern", not any(re.search(r"\b(Mr|Mrs|Ms|Miss|Dr)\.?\s+[A-Z][a-z]+", p["long_persona_card"]) for p in pool), "regex check"))
    checks.append(("No exact street-address pattern", not any(re.search(r"\b\d{1,4}\s+[A-Z][A-Za-z]+\s+(Road|Street|Avenue|Lane|Drive)\b", p["long_persona_card"]) for p in pool), "regex check"))
    checks.append(("All major groups in curated panel", set(p["group_label"] for p in pool) <= set(p["group_label"] for p in curated), f"{len(set(p['group_label'] for p in curated))} groups"))
    checks.append(("Every persona has survey fields", all(p.get("likely_campaign_lens") and p.get("possible_objections") for p in pool), "non-empty"))
    max_district = max(Counter(p["district"] for p in pool).values())
    checks.append(("No single district above 12 percent of pool", max_district <= 120, f"max={max_district}"))
    max_occ = max(Counter(p["occupation"] for p in pool).values())
    checks.append(("No occupation detail above 16 percent of pool", max_occ <= 160, f"max={max_occ}"))
    group_value_signatures = defaultdict(set)
    for p in pool:
        group_value_signatures[p["group_label"]].add(
            (
                p["trust_level"],
                p["price_sensitivity"],
                p["novelty_openness"],
                p["family_orientation"],
                p["brand_skepticism"],
            )
        )
    checks.append(("Each group has internal value diversity", all(len(v) >= 5 for v in group_value_signatures.values()), ">=5 value signatures per group"))
    stereotype_terms = ["naturally", "always", "typical of", "all people", "political"]
    checks.append(("Stereotype heuristic", not any(term in p["long_persona_card"].lower() for p in pool for term in stereotype_terms), "blocked absolute/political wording"))

    census = census_distribution_summary(districts)
    lines = [
        "# Validation Report",
        "",
        "Generated from `scripts/generate_hk_personas.py` with deterministic seed `20260625`.",
        "",
        "## Automated Checks",
        "",
        md_table([(name, "PASS" if ok else "FAIL", detail) for name, ok, detail in checks], ["Check", "Status", "Detail"]),
        "",
        "## Census Reference Snapshots",
        "",
        "### 2021 Census District Population",
        "",
        md_table(census["district"], ["District", "Census population", "Share %"]),
        "",
        "### 2021 Census Age Bands",
        "",
        md_table(census["age"], ["Age band", "Census population", "Share %"]),
        "",
        "### 2021 Census Broad Ethnicity Fields Available In District Profiles",
        "",
        md_table(census["ethnicity"], ["Broad field", "Census population", "Share %"]),
        "",
        "## Pool Distribution Tables",
        "",
    ]
    for field in [
        "group_label",
        "district",
        "age_group",
        "gender",
        "housing_type",
        "income_level",
        "education_level",
        "employment_status",
        "language_profile",
        "ethnicity_or_community_background",
    ]:
        lines += [f"### Pool: {field}", "", md_table(distribution_table(pool, field), [field, "Count", "Share %"]), ""]
    lines += ["## Curated Panel Distribution Tables", ""]
    for field in [
        "group_label",
        "district",
        "age_group",
        "gender",
        "housing_type",
        "income_level",
        "education_level",
        "employment_status",
        "ethnicity_or_community_background",
    ]:
        lines += [f"### Curated: {field}", "", md_table(distribution_table(curated, field), [field, "Count", "Share %"]), ""]
    lines += [
        "## Residual Risks",
        "",
        "- The checks can catch duplicates, missing fields, over-concentration, and obvious unsafe patterns, but cannot prove that every narrative is free from subtle stereotyping.",
        "- District-profile census tables are aggregate marginals, not individual microdata. Cross-variable combinations are synthetic approximations.",
        "- The curated panel is diversity-maximizing for simulation coverage, not a statistically valid sample.",
    ]
    return "\n".join(lines) + "\n"


def write_data_sources() -> None:
    text = f"""# Data Sources

## Official sources used

- Hong Kong 2021 Population Census thematic website: {SOURCE_LINKS['census_index']}
- Main Tables page: {SOURCE_LINKS['main_tables_page']}
- District Profiles page: {SOURCE_LINKS['district_profiles_page']}
- District Council District statistics CSV ZIP: {SOURCE_LINKS['district_profile_csv_zip']}
- Large Tertiary Planning Unit Group CSV ZIP, downloaded for context: {SOURCE_LINKS['large_tertiary_planning_unit_csv_zip']}
- Small Tertiary Planning Unit Group CSV ZIP, downloaded for context: {SOURCE_LINKS['small_tertiary_planning_unit_csv_zip']}
- Large Subunit Group CSV ZIP, downloaded for context: {SOURCE_LINKS['large_subunit_group_csv_zip']}
- Small Subunit Group CSV ZIP, downloaded for context: {SOURCE_LINKS['small_subunit_group_csv_zip']}

## Fields extracted from the District Council District table

The generator reads the machine-readable short-code header row in `data/raw/DC_21C.csv`.
It uses:

- District and region identifiers: `dc_eng`, `dc`, `dc_class`
- Population weights: `t_pop`
- Sex: `pop_m`, `pop_f`
- Age: `age_1` to `age_5`
- Birthplace: `born_hk`, `born_chi`, `born_else`
- Broad ethnicity: `ethn_chi`, `ethn_phi`, `ethn_ind`, `ethn_wh`, `ethn_oth`
- Usual spoken language: `ul_can`, `ul_put`, `ul_othchi`, `ul_eng`, `ul_oth`
- Literacy support signals: `readchi_ablepctn`, `readeng_ablepctn`, `writechi_ablepctn`, `writeeng_ablepctn`
- Education: `edu_prepri`, `edu_pri`, `edu_lsed`, `edu_usec`, `edu_dip`, `edu_sub`, `edu_deg`
- Labour force and status: `lfpr_t`, `wp_ee`, `wp_er`, `wp_se`, `wp_fw`, `nwp_hm`, `nwp_st`, `nwp_re`, `nwp_care`, `nwp_oth`
- Income: `dhi_1` to `dhi_7`, `mearn_xfdhfw_1` to `mearn_xfdhfw_7`
- Occupation: `wp_a` to `wp_i`
- Household composition: `dhc_1` to `dhc_8`
- Housing type: `pop_pub`, `pop_s`, `pop_pri`, `pop_non`, `pop_tem`

## Fields estimated or inferred

- Exact age within a census age band is sampled.
- Area type is derived from official district identity plus broad district context.
- Persona values, media habits, survey style, campaign objections, and attention scores are inferred from demographic skeletons. They are synthetic behavioral assumptions, not observed attitudes.
- Group labels are inferred from clustering generated skeletons using census-derived variables.
- The 100-person panel is selected by a deterministic diversity-maximizing algorithm.

## Unused optional sources

HKPORI/HKUPOP public opinion data was not incorporated. Public opinion results may be useful for calibration, but mixing them into persona generation would require clear question-level mapping and licensing/access checks.
"""
    (DOCS_DIR / "data_sources.md").write_text(text, encoding="utf-8")


def write_readme() -> None:
    text = """# Hong Kong Synthetic Personas For Campaign Survey Simulation

This repository contains two synthetic persona datasets for campaign pre-testing with LLMs:

- `hk_personas_1000.csv` and `hk_personas_1000.jsonl`: a broad synthetic pool of 1,000 Hong Kong resident personas.
- `hk_personas_100.csv` and `hk_personas_100.jsonl`: a curated 100-person panel selected from the 1,000-person pool.

The personas are designed to help explore possible reactions, objections, messaging risks, language accessibility issues, and segment differences. They must not be interpreted as measured public opinion.

## Source basis

The main data source is the Hong Kong 2021 Population Census District Profiles CSV for District Council Districts, published by the Census and Statistics Department. The generator extracts district, age, sex, education, occupation, employment status, income, housing, household composition, broad ethnicity, usual spoken language, and birthplace distributions.

See `data_sources.md` for links and field-level notes.

## Method

The pipeline is:

1. Download official census district/profile datasets into `data/raw/`.
2. Parse the district profile table using the short-code header row.
3. Generate 1,000 demographic skeletons from census-weighted distributions.
4. Apply controlled oversampling for smaller but campaign-relevant groups: non-Chinese or non-Cantonese language profiles, older one-person households, lower-income public-rental residents, international/English-dominant residents, and lone-parent/caregiving household patterns.
5. Infer demographic groups by clustering the generated skeletons using census-derived features.
6. Compose persona cards sequentially and validate each accepted card before moving to the next.
7. Select a 100-person curated panel with data-aware, diversity-maximizing coverage.
8. Write validation and distribution tables.

## Important limitations

- This is not a statistically valid public opinion sample.
- Census district profiles are aggregate marginals, not person-level microdata.
- Cross-variable combinations are synthetic approximations.
- Persona attitudes are inferred for simulation readiness and are not observed survey responses.
- Controlled oversampling intentionally changes small-group representation for campaign testing coverage.
- The generator uses deterministic procedural composition for the persona cards. No external LLM API output or real respondent data is embedded in the files.

## Regenerate

```bash
python3 scripts/generate_hk_personas.py
```

## Run a survey simulation

Use `sample_survey_prompt.md` as the base prompt, or run:

```bash
python3 run_persona_survey.py --personas hk_personas_100.jsonl --campaign campaign.txt --question question.txt --dry-run
```

The dry-run mode writes prompt payloads without calling any model API.
"""
    (DOCS_DIR / "README.md").write_text(text, encoding="utf-8")


def write_methodology(group_summary: str) -> None:
    text = f"""# Methodology

## Principle

Demographic groups were not hand-authored first. The generator starts from official Hong Kong 2021 Population Census aggregate distributions, creates demographic skeletons, and then infers group structure from those skeletons.

## Data extraction

`scripts/generate_hk_personas.py` reads `data/raw/DC_21C.csv`, whose source is the official District Council District CSV ZIP from the 2021 Population Census District Profiles page.

The script filters the 18 District Council districts and excludes the land-total row and footnotes. All sampling weights for district, age, sex, birthplace, ethnicity, language, education, employment status, occupation, income, household composition, and housing come from census fields.

## Skeleton generation

For each persona, the script samples:

- district from population weights or a documented oversample lens;
- age group from district age distributions, then exact age within the band;
- sex from district male/female counts;
- language, broad ethnicity, and birthplace from district distributions;
- education, employment status, occupation, income, housing, and household composition from district distributions, with consistency adjustments based on age and status.

The under-15 census band is represented by ages 12 to 14 so the synthetic respondent can plausibly answer campaign survey questions. Younger children are not modeled.

## Controlled oversampling

The first 850 records are generated from census-weighted distributions. The remaining 150 records are controlled oversamples:

- non-Chinese or non-Cantonese language accessibility;
- older one-person households;
- lower-income public-rental residents;
- international or English-dominant residents;
- lone-parent or caregiving household patterns.

These oversamples are documented in `generation_notes`. They improve stress-testing coverage and are one reason the pool must not be treated as a representative sample.

## Group inference

After skeleton generation, the script encodes census-derived and persona-derived skeleton variables:

- age, income, education;
- housing;
- household type;
- working/non-working status;
- occupation class;
- language;
- broad ethnicity;
- birthplace;
- district median household income;
- district public-housing share;
- district non-Chinese share;
- district elderly share.

A deterministic k-means clustering step creates 12 clusters. Labels are assigned from cluster summaries, such as median age, dominant housing type, dominant occupation class, language/ethnicity concentration, family-household share, and region. These labels describe observed cluster characteristics rather than pre-imposed target groups.

## Persona-card generation

For each accepted skeleton:

1. Compose a short card.
2. Compose a 100-180 word long card.
3. Validate duplicate text, missing fields, exact-address patterns, title/name patterns, and card length.
4. Accept the persona only if validation passes.

The card text avoids names, exact addresses, employers, phone numbers, and political assumptions.

## Curated 100-person panel

The panel is selected from the 1,000-person pool. Group-level quotas are proportional with a minimum coverage floor, then a greedy diversity score maximizes coverage across district, age, income, housing, education, language, occupation, migration background, trust, price sensitivity, and novelty openness.

## Inferred group summary

{group_summary}
"""
    (DOCS_DIR / "methodology.md").write_text(text, encoding="utf-8")


def group_summary_markdown(pool: list[dict[str, Any]]) -> str:
    rows = []
    for group, members in sorted(grouped(pool, "group_label").items()):
        rows.append(
            (
                group,
                len(members),
                round(len(members) / len(pool) * 100, 1),
                Counter(p["age_group"] for p in members).most_common(1)[0][0],
                Counter(p["housing_type"] for p in members).most_common(1)[0][0],
                Counter(p["income_level"] for p in members).most_common(1)[0][0],
                Counter(p["_occupation_group"] for p in members).most_common(1)[0][0],
                Counter(DISTRICT_TO_REGION[p["district"]] for p in members).most_common(1)[0][0],
            )
        )
    return md_table(
        rows,
        [
            "Group label",
            "Pool count",
            "Pool share %",
            "Top age band",
            "Top housing",
            "Top income",
            "Top occupation class",
            "Top region",
        ],
    )


def write_groups_definition(pool: list[dict[str, Any]]) -> None:
    group_table = group_summary_markdown(pool)
    lines = [
        "# Groups Definition",
        "",
        "## How groups were derived",
        "",
        "Groups were derived after skeleton generation, not before. A deterministic k-means clustering step used census-derived variables and generated skeleton attributes: age, education, income, housing, household composition, occupation class, employment status, language, broad ethnicity, birthplace, district median household income, district public-housing share, district non-Chinese share, and district elderly share.",
        "",
        "The labels are descriptive summaries of cluster characteristics. They are not claims that these are fixed social categories in Hong Kong.",
        "",
        "## Group weights",
        "",
        group_table,
        "",
        "## Why each group exists",
        "",
    ]
    for group, members in sorted(grouped(pool, "group_label").items()):
        age = Counter(p["age_group"] for p in members).most_common(2)
        housing = Counter(p["housing_type"] for p in members).most_common(2)
        income = Counter(p["income_level"] for p in members).most_common(2)
        occupation = Counter(p["_occupation_group"] for p in members).most_common(2)
        language = Counter(p["_language_base"] for p in members).most_common(2)
        district = Counter(p["district"] for p in members).most_common(3)
        lines += [
            f"### {group}",
            "",
            f"- Approximate pool weight: {len(members)} / {len(pool)} ({len(members) / len(pool) * 100:.1f}%).",
            f"- Age concentration: {format_counts(age)}.",
            f"- Housing concentration: {format_counts(housing)}.",
            f"- Income concentration: {format_counts(income)}.",
            f"- Occupation concentration: {format_counts(occupation)}.",
            f"- Language concentration: {format_counts(language)}.",
            f"- District concentration: {format_counts(district)}.",
            "- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.",
            "",
        ]
    (DOCS_DIR / "groups_definition.md").write_text("\n".join(lines), encoding="utf-8")


def grouped(rows: list[dict[str, Any]], field: str) -> dict[str, list[dict[str, Any]]]:
    output: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        output[row[field]].append(row)
    return output


def format_counts(counts: list[tuple[str, int]]) -> str:
    return ", ".join(f"{name} ({count})" for name, count in counts)


def write_survey_prompt() -> None:
    text = """# Sample Survey Prompt Template

You are simulating one synthetic Hong Kong resident for campaign pre-testing. Stay consistent with the persona below. Do not answer as an average person. Answer as this specific persona.

Persona:
{persona_card}

Campaign:
{campaign_description}

Survey question:
{question}

Instructions:

1. First give a short natural reaction in this persona's voice.
2. Then answer the survey question using the available options.
3. Explain briefly why this persona chose that answer.
4. Mention any confusion, skepticism, or objection this persona may have.
5. Do not exaggerate. Do not make the persona a stereotype.

Output JSON:
{
  "persona_id": "...",
  "natural_reaction": "...",
  "selected_answer": "...",
  "confidence": 0,
  "reasoning_summary": "...",
  "possible_objection": "...",
  "message_improvement_suggestion": "..."
}
"""
    (DOCS_DIR / "sample_survey_prompt.md").write_text(text, encoding="utf-8")


def write_survey_scripts() -> None:
    run_script = '''#!/usr/bin/env python3
"""Prepare prompt payloads for persona survey simulation.

Dry-run is the default workflow here. To call an LLM provider, adapt
`call_model` with your approved provider/client and keep the JSON output schema.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


TEMPLATE = Path("sample_survey_prompt.md").read_text(encoding="utf-8")


def load_text(path_or_text: str) -> str:
    path = Path(path_or_text)
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return path_or_text


def prompt_for(persona: dict, campaign: str, question: str) -> str:
    persona_card = persona.get("long_persona_card") or persona.get("short_persona_card")
    return (
        TEMPLATE.replace("{persona_card}", persona_card)
        .replace("{campaign_description}", campaign)
        .replace("{question}", question)
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--personas", default="hk_personas_100.jsonl")
    parser.add_argument("--campaign", required=True, help="Campaign text or path to a text file")
    parser.add_argument("--question", required=True, help="Survey question text or path to a text file")
    parser.add_argument("--out", default="survey_prompts.jsonl")
    parser.add_argument("--dry-run", action="store_true", help="Write prompts only; do not call any model")
    args = parser.parse_args()

    campaign = load_text(args.campaign)
    question = load_text(args.question)
    with Path(args.personas).open(encoding="utf-8") as f:
        personas = [json.loads(line) for line in f]

    with Path(args.out).open("w", encoding="utf-8") as f:
        for persona in personas:
            payload = {
                "persona_id": persona["persona_id"],
                "prompt": prompt_for(persona, campaign, question),
            }
            f.write(json.dumps(payload, ensure_ascii=False) + "\\n")

    print(f"Wrote {len(personas)} prompt payloads to {args.out}")
    if not args.dry_run:
        print("No model call is implemented. Add an approved provider in call_model before live use.")


if __name__ == "__main__":
    main()
'''
    analyze_script = '''#!/usr/bin/env python3
"""Summarize JSONL survey results by persona fields."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


def load_jsonl(path: str) -> list[dict]:
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--personas", default="hk_personas_100.jsonl")
    parser.add_argument("--results", required=True, help="JSONL with persona_id and selected_answer")
    parser.add_argument("--out", default="survey_summary.csv")
    args = parser.parse_args()

    personas = {p["persona_id"]: p for p in load_jsonl(args.personas)}
    results = load_jsonl(args.results)
    rows = []
    for field in ["group_label", "age_group", "district", "income_level", "housing_type", "language_profile"]:
        buckets = defaultdict(Counter)
        for result in results:
            persona = personas.get(result.get("persona_id"))
            if not persona:
                continue
            buckets[persona[field]][result.get("selected_answer", "<missing>")] += 1
        for bucket, counts in buckets.items():
            for answer, count in counts.items():
                rows.append({"field": field, "bucket": bucket, "selected_answer": answer, "count": count})

    with Path(args.out).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["field", "bucket", "selected_answer", "count"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
'''
    (ROOT / "run_persona_survey.py").write_text(run_script, encoding="utf-8")
    (ROOT / "analyze_survey_results.py").write_text(analyze_script, encoding="utf-8")


def write_processed_summaries(pool: list[dict[str, Any]], curated: list[dict[str, Any]]) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, rows in [("pool_1000", pool), ("curated_100", curated)]:
        with (PROCESSED_DIR / f"distribution_{name}.json").open("w", encoding="utf-8") as f:
            json.dump(
                {
                    field: distribution_table(rows, field)
                    for field in ["group_label", "district", "age_group", "housing_type", "income_level"]
                },
                f,
                ensure_ascii=False,
                indent=2,
            )


def write_outputs(pool: list[dict[str, Any]], curated: list[dict[str, Any]], districts: list[DistrictRow]) -> None:
    write_csv(OUT_DIR / "hk_personas_1000.csv", pool)
    write_jsonl(OUT_DIR / "hk_personas_1000.jsonl", pool)
    write_csv(OUT_DIR / "hk_personas_100.csv", curated)
    write_jsonl(OUT_DIR / "hk_personas_100.jsonl", curated)
    write_data_sources()
    write_readme()
    summary = group_summary_markdown(pool)
    write_methodology(summary)
    write_groups_definition(pool)
    (DOCS_DIR / "validation_report.md").write_text(validation_report(pool, curated, districts), encoding="utf-8")
    write_survey_prompt()
    write_survey_scripts()
    write_processed_summaries(pool, curated)


def main() -> None:
    districts = read_census_districts()
    pool = generate_pool(districts)
    curated = select_curated_panel(pool)
    write_outputs(pool, curated, districts)
    print(f"Wrote {len(pool)} pool personas and {len(curated)} curated personas.")
    print("Outputs: hk_personas_1000.csv/jsonl, hk_personas_100.csv/jsonl, README.md, data_sources.md, methodology.md, groups_definition.md, validation_report.md")


if __name__ == "__main__":
    main()
