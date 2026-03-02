# Machine Learning Implementation Guide

## Overview

This project uses **Random Forest** machine learning models to predict biopolymer production parameters. The ML system replaces the previous rule-based approach with trained models based on industry-standard datasets.

## Architecture

### Components

1. **Dataset Generator** (`services/dataset_generator.py`)
   - Generates realistic biopolymer production datasets
   - Based on industry-standard parameter ranges and relationships
   - Creates 5000+ samples with realistic distributions

2. **Model Trainer** (`services/model_trainer.py`)
   - Trains separate Random Forest models for:
     - Yield (g/L)
     - Molecular Weight (kDa)
     - Viscosity (Pa·s)
     - Efficiency (%)
     - Quality (%)
     - Cost Effectiveness (%)
   - Handles model persistence (save/load)
   - Provides evaluation metrics

3. **ML Predictor** (`services/ml_predictor.py`)
   - Uses trained Random Forest models for predictions
   - Falls back to rule-based system if models not available
   - Generates optimization recommendations

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Train Models

```bash
cd backend
python3 train_models.py
```

This will:
- Generate a dataset with 5000 samples (if not exists)
- Train 6 Random Forest models
- Save models to `backend/models/saved_models/`
- Display training metrics

### 3. Start Server

```bash
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --reload
```

The server will automatically load trained models on startup.

## Model Training

### Training Script

The `train_models.py` script handles the complete training pipeline:

```bash
python3 train_models.py
```

### Training Process

1. **Dataset Generation/Loading**
   - Checks for existing dataset at `backend/data/biopolymer_dataset.csv`
   - Generates new dataset if not found
   - Dataset includes realistic biopolymer production parameters

2. **Data Preprocessing**
   - Encodes categorical variables (feedstock type, microbial strain)
   - Splits data into train/test sets (80/20)

3. **Model Training**
   - Trains Random Forest models with optimized hyperparameters:
     - `n_estimators=200`
     - `max_depth=15`
     - `min_samples_split=5`
     - `min_samples_leaf=2`
   - Evaluates with cross-validation

4. **Model Persistence**
   - Saves models to `backend/models/saved_models/`
   - Saves encoders and metrics

### Expected Performance

Typical model performance metrics:
- **Yield Model**: R² > 0.85, RMSE < 8.0 g/L
- **Molecular Weight Model**: R² > 0.80, RMSE < 25 kDa
- **Viscosity Model**: R² > 0.75, RMSE < 0.5 Pa·s
- **Efficiency/Quality/Cost Models**: R² > 0.70

## API Endpoints

### Prediction Endpoint

```bash
POST /api/predictions/
Content-Type: application/json

{
  "feedstockType": "glucose",
  "microbialStrain": "e-coli",
  "temperature": 37.0,
  "ph": 7.0,
  "fermentationTime": 48.0
}
```

### Model Status Endpoint

```bash
GET /api/predictions/model/status
```

Returns:
- Whether models are loaded
- Model type (Random Forest or Rule-based)
- Model performance metrics

### Retrain Models Endpoint

```bash
POST /api/predictions/model/retrain
Content-Type: application/json

{
  "n_samples": 5000,
  "use_existing_data": true
}
```

Triggers background model retraining.

## Model Files

Trained models are saved in `backend/models/saved_models/`:

- `yield_model.pkl` - Yield prediction model
- `molecular_weight_model.pkl` - Molecular weight model
- `viscosity_model.pkl` - Viscosity model
- `efficiency_model.pkl` - Efficiency model
- `quality_model.pkl` - Quality model
- `cost_effectiveness_model.pkl` - Cost effectiveness model
- `encoders.pkl` - Label encoders for categorical features
- `model_metrics.json` - Training metrics

## Dataset

### Dataset Location

- Default: `backend/data/biopolymer_dataset.csv`
- Generated automatically if not exists
- Can be replaced with real industry data

### Dataset Format

| Column | Description | Range |
|--------|-------------|-------|
| feedstockType | Type of feedstock | glucose, sucrose, cellulose, starch, organic-waste |
| microbialStrain | Microbial strain | e-coli, bacillus, pseudomonas, cupriavidus, lactobacillus |
| temperature | Temperature (°C) | 20-50 |
| ph | pH level | 5.0-9.0 |
| fermentationTime | Fermentation time (hours) | 12-300 |
| yield | Biopolymer yield (g/L) | 10-100 |
| molecularWeight | Molecular weight (kDa) | 50-500 |
| viscosity | Viscosity (Pa·s) | 0.5-10 |
| efficiency | Efficiency (%) | 40-100 |
| quality | Quality score (%) | 50-100 |
| costEffectiveness | Cost effectiveness (%) | 45-100 |

## Using Real Industry Data

To use real industry datasets:

1. **Prepare CSV file** with columns matching the format above
2. **Place file** at `backend/data/biopolymer_dataset.csv`
3. **Run training**: `python3 train_models.py`
4. The trainer will automatically use your real data

## Model Retraining

### When to Retrain

- After collecting new production data
- When model performance degrades
- When adding new feedstock types or strains
- Periodically (e.g., monthly) to incorporate new data

### Retraining Methods

1. **Via API** (Background):
   ```bash
   curl -X POST http://localhost:8000/api/predictions/model/retrain \
     -H "Content-Type: application/json" \
     -d '{"n_samples": 5000, "use_existing_data": true}'
   ```

2. **Via Script**:
   ```bash
   python3 train_models.py
   ```

## Troubleshooting

### Models Not Loading

If models fail to load:
1. Check that models exist in `backend/models/saved_models/`
2. Run `python3 train_models.py` to train models
3. Check file permissions

### Low Prediction Accuracy

1. **Retrain with more data**: Increase `n_samples` in training
2. **Use real data**: Replace synthetic dataset with industry data
3. **Check input ranges**: Ensure inputs are within training data ranges
4. **Review metrics**: Check `model_metrics.json` for model performance

### Import Errors

Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

Key ML dependencies:
- `scikit-learn>=1.3.0`
- `joblib>=1.3.0`
- `pandas>=2.2.0`
- `numpy>=1.26.0`

## Advanced Configuration

### Custom Hyperparameters

Edit `services/model_trainer.py` to adjust Random Forest parameters:

```python
model = RandomForestRegressor(
    n_estimators=300,  # Increase for better accuracy (slower)
    max_depth=20,      # Increase for complex patterns
    min_samples_split=3,
    min_samples_leaf=1,
    max_features='sqrt',
    random_state=42
)
```

### Dataset Customization

Modify `services/dataset_generator.py` to:
- Adjust parameter ranges
- Add new feedstock types
- Add new microbial strains
- Change distribution characteristics

## Performance Considerations

- **Training Time**: ~30-60 seconds for 5000 samples
- **Prediction Time**: <10ms per prediction
- **Model Size**: ~5-10 MB per model
- **Memory Usage**: ~200-500 MB during training

## Next Steps

1. **Collect Real Data**: Replace synthetic dataset with industry data
2. **Feature Engineering**: Add more input features (nutrients, aeration, etc.)
3. **Model Optimization**: Tune hyperparameters for better performance
4. **Ensemble Methods**: Combine multiple model types
5. **Real-time Learning**: Implement online learning from new predictions

## References

- Random Forest: Scikit-learn documentation
- Biopolymer Production: Industry research papers and standards
- Model Evaluation: Cross-validation and metrics best practices

