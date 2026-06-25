# Methodology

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
