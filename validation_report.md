# Validation Report

Generated from `scripts/generate_hk_personas.py` with deterministic seed `20260625`.

## Automated Checks

| Check | Status | Detail |
| --- | --- | --- |
| Pool row count | PASS | 1000 |
| Curated row count | PASS | 100 |
| Duplicate short cards | PASS | 0 duplicates |
| Duplicate long cards | PASS | 0 duplicates |
| No real-name/title pattern | PASS | regex check |
| No exact street-address pattern | PASS | regex check |
| All major groups in curated panel | PASS | 12 groups |
| Every persona has survey fields | PASS | non-empty |
| No single district above 12 percent of pool | PASS | max=93 |
| No occupation detail above 16 percent of pool | PASS | max=115 |
| Each group has internal value diversity | PASS | >=5 value signatures per group |
| Stereotype heuristic | PASS | blocked absolute/political wording |

## Census Reference Snapshots

### 2021 Census District Population

| District | Census population | Share % |
| --- | --- | --- |
| Central and Western | 235953 | 3.2 |
| Wan Chai | 166695 | 2.2 |
| Eastern | 529603 | 7.1 |
| Southern | 263278 | 3.6 |
| Yau Tsim Mong | 310647 | 4.2 |
| Sham Shui Po | 431090 | 5.8 |
| Kowloon City | 410634 | 5.5 |
| Wong Tai Sin | 406802 | 5.5 |
| Kwun Tong | 673166 | 9.1 |
| Kwai Tsing | 495798 | 6.7 |
| Tsuen Wan | 320094 | 4.3 |
| Tuen Mun | 506879 | 6.8 |
| Yuen Long | 668080 | 9.0 |
| North | 309631 | 4.2 |
| Tai Po | 316470 | 4.3 |
| Sha Tin | 692806 | 9.3 |
| Sai Kung | 489037 | 6.6 |
| Islands | 185282 | 2.5 |

### 2021 Census Age Bands

| Age band | Census population | Share % |
| --- | --- | --- |
| <15 | 807737 | 10.9 |
| 15-24 | 591073 | 8.0 |
| 25-44 | 2159351 | 29.1 |
| 45-64 | 2402340 | 32.4 |
| 65+ | 1451444 | 19.6 |

### 2021 Census Broad Ethnicity Fields Available In District Profiles

| Broad field | Census population | Share % |
| --- | --- | --- |
| Chinese community background | 6792393 | 91.6 |
| Filipino community background | 201288 | 2.7 |
| Indonesian community background | 142065 | 1.9 |
| White/international community background | 61579 | 0.8 |
| Other non-Chinese community background | 214620 | 2.9 |

## Pool Distribution Tables

### Pool: group_label

| group_label | Count | Share % |
| --- | --- | --- |
| Higher-education professional new-town segment | 129 | 12.9 |
| Public-rental practical Kowloon urban segment | 123 | 12.3 |
| Older and one-person new-town segment | 104 | 10.4 |
| Youth and early-stage new-town segment 2 | 97 | 9.7 |
| Public-rental practical new-town segment | 96 | 9.6 |
| Older and one-person Kowloon urban segment | 84 | 8.4 |
| Non-Chinese and multilingual new-town segment | 83 | 8.3 |
| Youth and early-stage new-town segment | 71 | 7.1 |
| Family-household new-town segment | 70 | 7.0 |
| Public-rental practical new-town segment 2 | 54 | 5.4 |
| Higher-income private-market Hong Kong Island urban segment | 50 | 5.0 |
| Non-Chinese and multilingual Hong Kong Island urban segment | 39 | 3.9 |

### Pool: district

| district | Count | Share % |
| --- | --- | --- |
| Kwun Tong | 93 | 9.3 |
| Sha Tin | 85 | 8.5 |
| Tuen Mun | 84 | 8.4 |
| Sai Kung | 78 | 7.8 |
| Yuen Long | 75 | 7.5 |
| Kwai Tsing | 70 | 7.0 |
| Eastern | 67 | 6.7 |
| Sham Shui Po | 58 | 5.8 |
| Kowloon City | 55 | 5.5 |
| Yau Tsim Mong | 46 | 4.6 |
| Tai Po | 44 | 4.4 |
| North | 42 | 4.2 |
| Wong Tai Sin | 41 | 4.1 |
| Southern | 39 | 3.9 |
| Tsuen Wan | 36 | 3.6 |
| Central and Western | 33 | 3.3 |
| Islands | 27 | 2.7 |
| Wan Chai | 27 | 2.7 |

### Pool: age_group

| age_group | Count | Share % |
| --- | --- | --- |
| 45-64 | 342 | 34.2 |
| 25-44 | 266 | 26.6 |
| 65+ | 206 | 20.6 |
| <15 | 110 | 11.0 |
| 15-24 | 76 | 7.6 |

### Pool: gender

| gender | Count | Share % |
| --- | --- | --- |
| Female | 545 | 54.5 |
| Male | 455 | 45.5 |

### Pool: housing_type

| housing_type | Count | Share % |
| --- | --- | --- |
| Private permanent housing | 496 | 49.6 |
| Public rental housing | 318 | 31.8 |
| Subsidised home ownership housing | 164 | 16.4 |
| Non-domestic housing | 14 | 1.4 |
| Temporary housing | 8 | 0.8 |

### Pool: income_level

| income_level | Count | Share % |
| --- | --- | --- |
| HK$60,000 and over | 180 | 18.0 |
| HK$10,000-19,999 | 164 | 16.4 |
| HK$40,000-59,999 | 159 | 15.9 |
| HK$20,000-29,999 | 157 | 15.7 |
| HK$30,000-39,999 | 118 | 11.8 |
| Under HK$6,000 | 116 | 11.6 |
| HK$6,000-9,999 | 106 | 10.6 |

### Pool: education_level

| education_level | Count | Share % |
| --- | --- | --- |
| Upper secondary | 265 | 26.5 |
| Lower secondary | 261 | 26.1 |
| Post-secondary degree | 214 | 21.4 |
| Primary | 117 | 11.7 |
| Post-secondary diploma/certificate | 53 | 5.3 |
| Post-secondary sub-degree | 49 | 4.9 |
| No schooling/Pre-primary | 41 | 4.1 |

### Pool: employment_status

| employment_status | Count | Share % |
| --- | --- | --- |
| Employee | 344 | 34.4 |
| Retired | 274 | 27.4 |
| Student | 234 | 23.4 |
| Not in labour force/other | 55 | 5.5 |
| Home-maker | 37 | 3.7 |
| Self-employed | 30 | 3.0 |
| Employer | 14 | 1.4 |
| Unpaid carer | 11 | 1.1 |
| Unpaid family worker | 1 | 0.1 |

### Pool: language_profile

| language_profile | Count | Share % |
| --- | --- | --- |
| Cantonese is the everyday language; reads some English | 330 | 33.0 |
| Cantonese is the everyday language; reads some English; understands some Putonghua | 270 | 27.0 |
| Cantonese is the everyday language | 129 | 12.9 |
| Cantonese is the everyday language; understands some Putonghua | 83 | 8.3 |
| Cantonese is the everyday language; can read English materials | 33 | 3.3 |
| Cantonese is the everyday language; understands some Putonghua; can read English materials | 32 | 3.2 |
| Putonghua is easiest; uses Cantonese for local errands; reads some English | 24 | 2.4 |
| uses a non-Chinese home language; uses English or simple Cantonese for services | 18 | 1.8 |
| English is easiest; uses some Cantonese for daily needs; often switches between English and Cantonese | 15 | 1.5 |
| uses another Chinese dialect at home; uses Cantonese in public; reads basic English | 12 | 1.2 |
| English is easiest; uses some Cantonese for daily needs; often switches between English and Cantonese; can read English materials | 10 | 1.0 |
| uses a non-Chinese home language; uses English or simple Cantonese for services; can read English materials | 8 | 0.8 |
| uses another Chinese dialect at home; uses Cantonese in public; reads basic English; can read English materials | 7 | 0.7 |
| English is easiest; uses some Cantonese for daily needs; can read English materials | 6 | 0.6 |
| uses another Chinese dialect at home; uses Cantonese in public; can read English materials | 5 | 0.5 |
| Putonghua is easiest; uses Cantonese for local errands | 4 | 0.4 |
| uses another Chinese dialect at home; uses Cantonese in public | 4 | 0.4 |
| English is easiest; uses some Cantonese for daily needs | 4 | 0.4 |
| English is easiest; often switches between English and Cantonese; can read English materials | 2 | 0.2 |
| Putonghua is easiest; uses Cantonese for local errands; can read English materials | 2 | 0.2 |
| English is easiest; often switches between English and Cantonese | 1 | 0.1 |
| English is easiest; can read English materials | 1 | 0.1 |

### Pool: ethnicity_or_community_background

| ethnicity_or_community_background | Count | Share % |
| --- | --- | --- |
| Chinese community background | 896 | 89.6 |
| Other non-Chinese community background | 35 | 3.5 |
| Filipino community background | 32 | 3.2 |
| Indonesian community background | 31 | 3.1 |
| White/international community background | 6 | 0.6 |

## Curated Panel Distribution Tables

### Curated: group_label

| group_label | Count | Share % |
| --- | --- | --- |
| Higher-education professional new-town segment | 13 | 13.0 |
| Public-rental practical Kowloon urban segment | 12 | 12.0 |
| Older and one-person new-town segment | 10 | 10.0 |
| Public-rental practical new-town segment | 10 | 10.0 |
| Youth and early-stage new-town segment 2 | 10 | 10.0 |
| Older and one-person Kowloon urban segment | 8 | 8.0 |
| Non-Chinese and multilingual new-town segment | 8 | 8.0 |
| Family-household new-town segment | 7 | 7.0 |
| Youth and early-stage new-town segment | 7 | 7.0 |
| Public-rental practical new-town segment 2 | 6 | 6.0 |
| Higher-income private-market Hong Kong Island urban segment | 5 | 5.0 |
| Non-Chinese and multilingual Hong Kong Island urban segment | 4 | 4.0 |

### Curated: district

| district | Count | Share % |
| --- | --- | --- |
| Sham Shui Po | 8 | 8.0 |
| Eastern | 8 | 8.0 |
| Kwun Tong | 7 | 7.0 |
| Tuen Mun | 7 | 7.0 |
| Sha Tin | 7 | 7.0 |
| North | 6 | 6.0 |
| Yuen Long | 6 | 6.0 |
| Yau Tsim Mong | 6 | 6.0 |
| Sai Kung | 6 | 6.0 |
| Tai Po | 6 | 6.0 |
| Tsuen Wan | 5 | 5.0 |
| Kwai Tsing | 5 | 5.0 |
| Wong Tai Sin | 5 | 5.0 |
| Southern | 4 | 4.0 |
| Islands | 4 | 4.0 |
| Kowloon City | 4 | 4.0 |
| Wan Chai | 3 | 3.0 |
| Central and Western | 3 | 3.0 |

### Curated: age_group

| age_group | Count | Share % |
| --- | --- | --- |
| 45-64 | 29 | 29.0 |
| 25-44 | 25 | 25.0 |
| 65+ | 22 | 22.0 |
| 15-24 | 14 | 14.0 |
| <15 | 10 | 10.0 |

### Curated: gender

| gender | Count | Share % |
| --- | --- | --- |
| Female | 66 | 66.0 |
| Male | 34 | 34.0 |

### Curated: housing_type

| housing_type | Count | Share % |
| --- | --- | --- |
| Private permanent housing | 42 | 42.0 |
| Public rental housing | 31 | 31.0 |
| Subsidised home ownership housing | 18 | 18.0 |
| Temporary housing | 5 | 5.0 |
| Non-domestic housing | 4 | 4.0 |

### Curated: income_level

| income_level | Count | Share % |
| --- | --- | --- |
| HK$40,000-59,999 | 16 | 16.0 |
| HK$60,000 and over | 15 | 15.0 |
| HK$20,000-29,999 | 15 | 15.0 |
| HK$30,000-39,999 | 15 | 15.0 |
| HK$10,000-19,999 | 14 | 14.0 |
| HK$6,000-9,999 | 13 | 13.0 |
| Under HK$6,000 | 12 | 12.0 |

### Curated: education_level

| education_level | Count | Share % |
| --- | --- | --- |
| Upper secondary | 23 | 23.0 |
| Post-secondary degree | 21 | 21.0 |
| Lower secondary | 18 | 18.0 |
| Primary | 12 | 12.0 |
| Post-secondary diploma/certificate | 10 | 10.0 |
| No schooling/Pre-primary | 10 | 10.0 |
| Post-secondary sub-degree | 6 | 6.0 |

### Curated: employment_status

| employment_status | Count | Share % |
| --- | --- | --- |
| Employee | 39 | 39.0 |
| Student | 20 | 20.0 |
| Retired | 17 | 17.0 |
| Not in labour force/other | 7 | 7.0 |
| Home-maker | 6 | 6.0 |
| Self-employed | 5 | 5.0 |
| Unpaid carer | 4 | 4.0 |
| Employer | 1 | 1.0 |
| Unpaid family worker | 1 | 1.0 |

### Curated: ethnicity_or_community_background

| ethnicity_or_community_background | Count | Share % |
| --- | --- | --- |
| Chinese community background | 92 | 92.0 |
| Other non-Chinese community background | 5 | 5.0 |
| Filipino community background | 2 | 2.0 |
| Indonesian community background | 1 | 1.0 |

## Residual Risks

- The checks can catch duplicates, missing fields, over-concentration, and obvious unsafe patterns, but cannot prove that every narrative is free from subtle stereotyping.
- District-profile census tables are aggregate marginals, not individual microdata. Cross-variable combinations are synthetic approximations.
- The curated panel is diversity-maximizing for simulation coverage, not a statistically valid sample.
