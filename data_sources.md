# Data Sources

## Official sources used

- Hong Kong 2021 Population Census thematic website: https://www.census2021.gov.hk/en/index.html
- Main Tables page: https://www.census2021.gov.hk/en/main_tables.html
- District Profiles page: https://www.census2021.gov.hk/en/district_profiles.html
- District Council District statistics CSV ZIP: https://www.census2021.gov.hk/doc/DC_21C.zip
- Large Tertiary Planning Unit Group CSV ZIP, downloaded for context: https://www.census2021.gov.hk/doc/LTPUG_21C.zip
- Small Tertiary Planning Unit Group CSV ZIP, downloaded for context: https://www.census2021.gov.hk/doc/STPUG_21C.zip
- Large Subunit Group CSV ZIP, downloaded for context: https://www.census2021.gov.hk/doc/LSUG_21C.zip
- Small Subunit Group CSV ZIP, downloaded for context: https://www.census2021.gov.hk/doc/SSUG_21C.zip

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
