# Groups Definition

## How groups were derived

Groups were derived after skeleton generation, not before. A deterministic k-means clustering step used census-derived variables and generated skeleton attributes: age, education, income, housing, household composition, occupation class, employment status, language, broad ethnicity, birthplace, district median household income, district public-housing share, district non-Chinese share, and district elderly share.

The labels are descriptive summaries of cluster characteristics. They are not claims that these are fixed social categories in Hong Kong.

## Group weights

| Group label | Pool count | Pool share % | Top age band | Top housing | Top income | Top occupation class | Top region |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Family-household new-town segment | 70 | 7.0 | 45-64 | Private permanent housing | HK$60,000 and over | Elementary occupations | New Territories |
| Higher-education professional new-town segment | 129 | 12.9 | 45-64 | Private permanent housing | HK$60,000 and over | Associate professionals | New Territories |
| Higher-income private-market Hong Kong Island urban segment | 50 | 5.0 | 25-44 | Private permanent housing | HK$60,000 and over | Retired | Hong Kong Island |
| Non-Chinese and multilingual Hong Kong Island urban segment | 39 | 3.9 | 25-44 | Private permanent housing | HK$60,000 and over | Student | Hong Kong Island |
| Non-Chinese and multilingual new-town segment | 83 | 8.3 | 45-64 | Private permanent housing | HK$40,000-59,999 | Student | New Territories |
| Older and one-person Kowloon urban segment | 84 | 8.4 | 65+ | Public rental housing | HK$10,000-19,999 | Retired | Kowloon |
| Older and one-person new-town segment | 104 | 10.4 | 65+ | Private permanent housing | HK$40,000-59,999 | Retired | New Territories |
| Public-rental practical Kowloon urban segment | 123 | 12.3 | 45-64 | Public rental housing | HK$10,000-19,999 | Student | Kowloon |
| Public-rental practical new-town segment | 96 | 9.6 | 65+ | Public rental housing | HK$10,000-19,999 | Retired | New Territories |
| Public-rental practical new-town segment 2 | 54 | 5.4 | 45-64 | Public rental housing | Under HK$6,000 | Service and sales workers | New Territories |
| Youth and early-stage new-town segment | 71 | 7.1 | <15 | Public rental housing | HK$10,000-19,999 | Student | New Territories |
| Youth and early-stage new-town segment 2 | 97 | 9.7 | <15 | Private permanent housing | HK$60,000 and over | Student | New Territories |

## Why each group exists

### Family-household new-town segment

- Approximate pool weight: 70 / 1000 (7.0%).
- Age concentration: 45-64 (36), 25-44 (26).
- Housing concentration: Private permanent housing (51), Subsidised home ownership housing (18).
- Income concentration: HK$60,000 and over (16), HK$20,000-29,999 (14).
- Occupation concentration: Elementary occupations (36), Service and sales workers (34).
- Language concentration: Cantonese-dominant (66), Other Chinese dialect-dominant (2).
- District concentration: Yuen Long (13), Tai Po (10), Eastern (8).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Higher-education professional new-town segment

- Approximate pool weight: 129 / 1000 (12.9%).
- Age concentration: 45-64 (69), 25-44 (53).
- Housing concentration: Private permanent housing (69), Public rental housing (33).
- Income concentration: HK$60,000 and over (28), HK$10,000-19,999 (22).
- Occupation concentration: Associate professionals (58), Professionals (43).
- Language concentration: Cantonese-dominant (115), Putonghua-dominant (5).
- District concentration: Kowloon City (18), Sai Kung (17), Sha Tin (17).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Higher-income private-market Hong Kong Island urban segment

- Approximate pool weight: 50 / 1000 (5.0%).
- Age concentration: 25-44 (22), 45-64 (14).
- Housing concentration: Private permanent housing (48), Non-domestic housing (2).
- Income concentration: HK$60,000 and over (21), HK$30,000-39,999 (7).
- Occupation concentration: Retired (16), Student (8).
- Language concentration: Cantonese-dominant (42), Other-language-dominant (4).
- District concentration: Central and Western (30), Wan Chai (20).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Non-Chinese and multilingual Hong Kong Island urban segment

- Approximate pool weight: 39 / 1000 (3.9%).
- Age concentration: 25-44 (11), 65+ (10).
- Housing concentration: Private permanent housing (24), Public rental housing (8).
- Income concentration: HK$60,000 and over (11), HK$40,000-59,999 (6).
- Occupation concentration: Student (12), Retired (10).
- Language concentration: English-dominant (39).
- District concentration: Wan Chai (7), Islands (6), Yau Tsim Mong (3).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Non-Chinese and multilingual new-town segment

- Approximate pool weight: 83 / 1000 (8.3%).
- Age concentration: 45-64 (30), 25-44 (24).
- Housing concentration: Private permanent housing (46), Public rental housing (19).
- Income concentration: HK$40,000-59,999 (21), HK$60,000 and over (19).
- Occupation concentration: Student (21), Retired (18).
- Language concentration: Cantonese-dominant (75), Putonghua-dominant (6).
- District concentration: Eastern (9), Yau Tsim Mong (8), Islands (8).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Older and one-person Kowloon urban segment

- Approximate pool weight: 84 / 1000 (8.4%).
- Age concentration: 65+ (47), 45-64 (21).
- Housing concentration: Public rental housing (39), Private permanent housing (34).
- Income concentration: HK$10,000-19,999 (18), HK$20,000-29,999 (16).
- Occupation concentration: Retired (56), Student (11).
- Language concentration: Cantonese-dominant (77), Other Chinese dialect-dominant (3).
- District concentration: Kwun Tong (23), Sham Shui Po (11), Sha Tin (10).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Older and one-person new-town segment

- Approximate pool weight: 104 / 1000 (10.4%).
- Age concentration: 65+ (55), 45-64 (28).
- Housing concentration: Private permanent housing (102), Subsidised home ownership housing (1).
- Income concentration: HK$40,000-59,999 (36), HK$60,000 and over (20).
- Occupation concentration: Retired (61), Not in labour force/other (12).
- Language concentration: Cantonese-dominant (87), Other Chinese dialect-dominant (8).
- District concentration: Yuen Long (17), Sai Kung (14), Yau Tsim Mong (14).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Public-rental practical Kowloon urban segment

- Approximate pool weight: 123 / 1000 (12.3%).
- Age concentration: 45-64 (41), 25-44 (31).
- Housing concentration: Public rental housing (85), Subsidised home ownership housing (21).
- Income concentration: HK$10,000-19,999 (23), HK$20,000-29,999 (23).
- Occupation concentration: Student (47), Retired (39).
- Language concentration: Cantonese-dominant (116), Other Chinese dialect-dominant (3).
- District concentration: Kwun Tong (44), Kwai Tsing (43), Wong Tai Sin (26).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Public-rental practical new-town segment

- Approximate pool weight: 96 / 1000 (9.6%).
- Age concentration: 65+ (45), 45-64 (44).
- Housing concentration: Public rental housing (60), Subsidised home ownership housing (29).
- Income concentration: HK$10,000-19,999 (22), Under HK$6,000 (22).
- Occupation concentration: Retired (56), Not in labour force/other (12).
- Language concentration: Cantonese-dominant (92), Other-language-dominant (3).
- District concentration: Sha Tin (22), Tuen Mun (15), Sai Kung (11).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Public-rental practical new-town segment 2

- Approximate pool weight: 54 / 1000 (5.4%).
- Age concentration: 45-64 (32), 25-44 (15).
- Housing concentration: Public rental housing (37), Subsidised home ownership housing (12).
- Income concentration: Under HK$6,000 (10), HK$30,000-39,999 (10).
- Occupation concentration: Service and sales workers (27), Elementary occupations (27).
- Language concentration: Cantonese-dominant (48), Other Chinese dialect-dominant (3).
- District concentration: Kwun Tong (14), Tuen Mun (6), Sha Tin (6).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Youth and early-stage new-town segment

- Approximate pool weight: 71 / 1000 (7.1%).
- Age concentration: <15 (29), 25-44 (22).
- Housing concentration: Public rental housing (36), Subsidised home ownership housing (28).
- Income concentration: HK$10,000-19,999 (18), HK$20,000-29,999 (12).
- Occupation concentration: Student (50), Clerical support workers (6).
- Language concentration: Cantonese-dominant (66), Putonghua-dominant (3).
- District concentration: Tuen Mun (16), Sai Kung (13), Yuen Long (12).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.

### Youth and early-stage new-town segment 2

- Approximate pool weight: 97 / 1000 (9.7%).
- Age concentration: <15 (40), 25-44 (23).
- Housing concentration: Private permanent housing (97).
- Income concentration: HK$60,000 and over (25), HK$30,000-39,999 (15).
- Occupation concentration: Student (65), Retired (12).
- Language concentration: Cantonese-dominant (93), Other-language-dominant (4).
- District concentration: Tuen Mun (13), Sai Kung (11), Yuen Long (11).
- Exists because these attributes co-occurred in the generated skeleton feature space after census-weighted sampling and controlled oversampling.
