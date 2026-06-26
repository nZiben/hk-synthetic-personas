# Hong Kong Synthetic Personas For Campaign Survey Simulation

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

## Citation

If you use this dataset, please cite:

```bibtex
@dataset{volkov_2026_hk_synthetic_personas,
  author    = {Volkov, Sergey},
  title     = {HK Synthetic Personas: Census-Grounded Synthetic Personas for Hong Kong},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0},
  doi       = {10.5281/zenodo.20922880},
  url       = {https://doi.org/10.5281/zenodo.20922880}
}
```

For exact reproducibility, please also mention the dataset version used.
