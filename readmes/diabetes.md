# Diabetes prediction (Kaggle, Applied Machine Learning)

Predict from a health survey whether a person has diabetes. This was a small Kaggle competition in my course at the University of Southern Denmark, and I finished first.

## Result

| Model, after tuning | Cross-validated accuracy |
| --- | --- |
| Gradient boosting (final choice) | 75.8% |
| LightGBM, XGBoost | 75.75% |
| CatBoost | 75.7% |
| Random forest | 75.5% |
| Logistic regression | 75.4% |

I tuned 14 models. The best ones were almost equal, so I spent my time on checking whether each small gain was real.

- First place on the final ranking, with 0.76304. We were a team of three on Kaggle, and I did the modelling. The entry is the model from `nb3_final_gb.ipynb`, trained on all 53,019 people.
- Adding a count of risk factors gave my best single score, 75.9%. Over 20 random splits it beat the plain model only 12 times, by 0.02 points on average. That could be luck.
- The survey itself sets a limit. I grouped people with nearly the same answers, and 792 of 2,221 groups contained both yes and no.

## Files

| File | What it does |
| --- | --- |
| `nb1_EDA.ipynb` | First look at the data and first models |
| `nb2_complete_process.ipynb` | Features, tuning and comparison of all models |
| `nb3_final_gb.ipynb` | Final gradient boosting model, and the test over 20 random splits |
| `test_dl.ipynb` | A neural network, as a comparison |
| `test_inspect.ipynb` | People with the same answers but a different result |
| `test_dbscan_failed.ipynb` | An idea with clustering that did not work |
| `best_models.txt` | The settings of the tuned models |

## Running it

The competition data is not in this repository. Put `X_train.csv`, `y_train.csv` and `X_test.csv` in one folder and change the folder path at the top of the notebook. `nb3_final_gb.ipynb` needs only pandas and scikit-learn. The others also use LightGBM, XGBoost, CatBoost, feature-engine and PyTorch.

## Limits

Half of the people in this data had diabetes, far more than in a normal population. The score is therefore too high for people in general. This is an exercise and not medical advice.
