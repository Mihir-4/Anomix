# ML Pipeline

This folder contains the first training pipeline for the Anomix fraud model.

## Flow

1. generate synthetic labeled transactions
2. train `XGBoost`
3. save artifacts into `backend/ml/artifacts/`
4. backend scoring service loads the latest saved model automatically

## Commands

Generate a dataset:

```powershell
cd backend
python -m ml.generate_dataset --rows 15000
```

Train the model:

```powershell
cd backend
python -m ml.train_model --dataset ml\data\synthetic_transactions.csv
```

## Evaluation Notes

- training now uses a user-based split, not a random row split
- reported metrics are therefore harder and more realistic
- threshold selection is reported explicitly in the artifact metadata
- if metrics drop compared to earlier runs, that is expected and healthier
