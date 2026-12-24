# Life expectancy analysis

A course project by a team of five at the University of Southern Denmark, on life expectancy around the world since 1800. Each member looked at a question of their own, and a Dash app brings parts of the work together.

## My part: finding unusual years

I (Si-Yu Fang) did the anomaly detection and part of the data cleaning. The question: in which years did a country move differently from the rest of the world?

- **Sudden change:** how much life expectancy moved since the year before.
- **Off its trend:** how far it is from its average over the last ten years.

Each number is compared with the same number for all 184 countries in the same year. The score says how many standard deviations the country is from the average. A score above 3 marks the year. In my notebook, 130 countries had at least one sudden change.

A marked year can be a real event, such as a war or a famine. It can also come from the way old values were estimated. The score cannot tell the two apart. A disaster that hits every country at once, such as 1918, is not marked.

## Files

| File | What it does |
| --- | --- |
| `cleaning/` | Checks for missing values, and removes ten small countries that each lack 150 years |
| `modules/siyu_analysis/`, `modules/si_yu.ipynb` | My anomaly scores and charts |
| `modules/` | One module for each member, and the app in `main.py` |
| `main.py` | Runs everything and starts the app |

## Running it

The notebooks keep their saved output, so you can read the results without running anything.

The code does not run as it is, because the data file is missing. It expects the exact table we used, from [Gapminder](https://www.gapminder.org/data/), with 194 countries, saved as `cleaning/life expected.csv`. A newer download has another number of countries and stops with an error. The code was written for pandas 2, and also needs matplotlib, plotly, dash and dash-bootstrap-components.

Data: based on free material from Gapminder.org, CC BY 4.0.
