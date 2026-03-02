"""
Gradient Boosting Model Trainer for Biopolymer Production Prediction
Trains separate tree-based gradient boosting models for all targets
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import os
import json
from typing import Dict, Tuple, List
import logging

logger = logging.getLogger(__name__)


class BiopolymerModelTrainer:
    """
    Trains and evaluates gradient boosting models for biopolymer production prediction.
    Uses sklearn's HistGradientBoostingRegressor which typically performs very
    well on tabular data like these bioprocess features.
    """
    
    def __init__(self, model_dir: str = 'backend/models/saved_models'):
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
        
        # Initialize models
        self.yield_model = None
        self.mw_model = None
        self.viscosity_model = None
        self.efficiency_model = None
        self.quality_model = None
        self.cost_effectiveness_model = None
        
        # Label encoders for categorical features
        self.feedstock_encoder = LabelEncoder()
        self.strain_encoder = LabelEncoder()
        
        # Model metrics
        self.model_metrics = {}
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Prepare features for model training
        
        Args:
            df: Input dataframe with raw data
            
        Returns:
            Tuple of (feature_matrix, encoders_dict)
        """
        # Create a copy to avoid modifying original
        df_processed = df.copy()
        
        # Encode categorical variables
        df_processed['feedstockType_encoded'] = self.feedstock_encoder.fit_transform(df_processed['feedstockType'])
        df_processed['microbialStrain_encoded'] = self.strain_encoder.fit_transform(df_processed['microbialStrain'])
        
        # Select features
        feature_columns = [
            'feedstockType_encoded',
            'microbialStrain_encoded',
            'temperature',
            'ph',
            'fermentationTime'
        ]
        
        X = df_processed[feature_columns]
        
        # Store encoding mappings
        encoders = {
            'feedstock': {
                'classes': self.feedstock_encoder.classes_.tolist(),
                'encoder': self.feedstock_encoder
            },
            'strain': {
                'classes': self.strain_encoder.classes_.tolist(),
                'encoder': self.strain_encoder
            }
        }
        
        return X, encoders
    
    def train_models(self, df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42) -> Dict:
        """
        Train gradient boosting models for all target variables
        
        Args:
            df: Training dataset
            test_size: Proportion of data for testing
            random_state: Random seed
            
        Returns:
            Dictionary with training metrics
        """
        logger.info("Starting model training...")
        
        # Prepare features
        X, encoders = self.prepare_features(df)
        
        # Define target variables
        targets = {
            'yield': 'yield',
            'molecularWeight': 'molecularWeight',
            'viscosity': 'viscosity',
            'efficiency': 'efficiency',
            'quality': 'quality',
            'costEffectiveness': 'costEffectiveness'
        }
        
        # Split data
        X_train, X_test, y_train_dict, y_test_dict = {}, {}, {}, {}
        for target_name, target_col in targets.items():
            y = df[target_col]
            X_tr, X_te, y_tr, y_te = train_test_split(
                X, y, test_size=test_size, random_state=random_state
            )
            X_train[target_name] = X_tr
            X_test[target_name] = X_te
            y_train_dict[target_name] = y_tr
            y_test_dict[target_name] = y_te
        
        # Train models
        models = {}
        metrics = {}
        
        for target_name in targets.keys():
            logger.info(f"Training {target_name} model...")

            # Initialize gradient boosting model with robust defaults for tabular data
            model = HistGradientBoostingRegressor(
                max_depth=12,
                learning_rate=0.06,
                max_iter=400,
                min_samples_leaf=20,
                l2_regularization=0.1,
                random_state=random_state
            )
            
            # Train model
            model.fit(X_train[target_name], y_train_dict[target_name])
            
            # Evaluate model
            train_pred = model.predict(X_train[target_name])
            test_pred = model.predict(X_test[target_name])
            
            train_rmse = np.sqrt(mean_squared_error(y_train_dict[target_name], train_pred))
            test_rmse = np.sqrt(mean_squared_error(y_test_dict[target_name], test_pred))
            train_mae = mean_absolute_error(y_train_dict[target_name], train_pred)
            test_mae = mean_absolute_error(y_test_dict[target_name], test_pred)
            train_r2 = r2_score(y_train_dict[target_name], train_pred)
            test_r2 = r2_score(y_test_dict[target_name], test_pred)
            
            # Cross-validation score
            cv_scores = cross_val_score(model, X_train[target_name], y_train_dict[target_name], 
                                       cv=5, scoring='r2')
            
            metrics[target_name] = {
                'train_rmse': float(train_rmse),
                'test_rmse': float(test_rmse),
                'train_mae': float(train_mae),
                'test_mae': float(test_mae),
                'train_r2': float(train_r2),
                'test_r2': float(test_r2),
                'cv_r2_mean': float(cv_scores.mean()),
                'cv_r2_std': float(cv_scores.std())
            }
            
            models[target_name] = model
            logger.info(f"{target_name} - Test R²: {test_r2:.4f}, Test RMSE: {test_rmse:.4f}")
        
        # Store models
        self.yield_model = models['yield']
        self.mw_model = models['molecularWeight']
        self.viscosity_model = models['viscosity']
        self.efficiency_model = models['efficiency']
        self.quality_model = models['quality']
        self.cost_effectiveness_model = models['costEffectiveness']
        
        self.model_metrics = metrics
        
        # Save models and encoders
        self.save_models(encoders)
        
        logger.info("Model training completed!")
        return metrics
    
    def save_models(self, encoders: Dict):
        """Save trained models and encoders to disk"""
        logger.info("Saving models...")
        
        # Save models
        joblib.dump(self.yield_model, os.path.join(self.model_dir, 'yield_model.pkl'))
        joblib.dump(self.mw_model, os.path.join(self.model_dir, 'molecular_weight_model.pkl'))
        joblib.dump(self.viscosity_model, os.path.join(self.model_dir, 'viscosity_model.pkl'))
        joblib.dump(self.efficiency_model, os.path.join(self.model_dir, 'efficiency_model.pkl'))
        joblib.dump(self.quality_model, os.path.join(self.model_dir, 'quality_model.pkl'))
        joblib.dump(self.cost_effectiveness_model, os.path.join(self.model_dir, 'cost_effectiveness_model.pkl'))
        
        # Save encoders
        joblib.dump(encoders, os.path.join(self.model_dir, 'encoders.pkl'))
        
        # Save metrics
        with open(os.path.join(self.model_dir, 'model_metrics.json'), 'w') as f:
            json.dump(self.model_metrics, f, indent=2)
        
        logger.info(f"Models saved to {self.model_dir}")
    
    def load_models(self) -> Dict:
        """Load trained models and encoders from disk"""
        logger.info("Loading models...")
        
        try:
            self.yield_model = joblib.load(os.path.join(self.model_dir, 'yield_model.pkl'))
            self.mw_model = joblib.load(os.path.join(self.model_dir, 'molecular_weight_model.pkl'))
            self.viscosity_model = joblib.load(os.path.join(self.model_dir, 'viscosity_model.pkl'))
            self.efficiency_model = joblib.load(os.path.join(self.model_dir, 'efficiency_model.pkl'))
            self.quality_model = joblib.load(os.path.join(self.model_dir, 'quality_model.pkl'))
            self.cost_effectiveness_model = joblib.load(os.path.join(self.model_dir, 'cost_effectiveness_model.pkl'))
            
            encoders = joblib.load(os.path.join(self.model_dir, 'encoders.pkl'))
            self.feedstock_encoder = encoders['feedstock']['encoder']
            self.strain_encoder = encoders['strain']['encoder']
            
            # Load metrics
            metrics_path = os.path.join(self.model_dir, 'model_metrics.json')
            if os.path.exists(metrics_path):
                with open(metrics_path, 'r') as f:
                    self.model_metrics = json.load(f)
            
            logger.info("Models loaded successfully!")
            return encoders
        except FileNotFoundError as e:
            logger.error(f"Models not found: {e}")
            raise
    
    def prepare_input_features(self, input_params: Dict) -> np.ndarray:
        """
        Prepare input features for prediction
        
        Args:
            input_params: Dictionary with prediction parameters
            
        Returns:
            Numpy array of features
        """
        feedstock = input_params.get('feedstockType', 'glucose')
        strain = input_params.get('microbialStrain', 'e-coli')
        temperature = float(input_params.get('temperature', 37))
        ph = float(input_params.get('ph', 7.0))
        fermentation_time = float(input_params.get('fermentationTime', 48)) if input_params.get('fermentationTime') else 48.0
        
        # Encode categorical features
        try:
            feedstock_encoded = self.feedstock_encoder.transform([feedstock])[0]
        except ValueError:
            # If new category, use default
            feedstock_encoded = 0
        
        try:
            strain_encoded = self.strain_encoder.transform([strain])[0]
        except ValueError:
            # If new category, use default
            strain_encoded = 0
        
        # Create feature array
        features = np.array([[feedstock_encoded, strain_encoded, temperature, ph, fermentation_time]])
        return features
    
    def predict(self, input_params: Dict) -> Dict:
        """
        Make predictions using trained models
        
        Args:
            input_params: Dictionary with prediction parameters
            
        Returns:
            Dictionary with predictions
        """
        if not all([self.yield_model, self.mw_model, self.viscosity_model]):
            raise ValueError("Models not loaded. Please train or load models first.")
        
        # Prepare features
        features = self.prepare_input_features(input_params)
        
        # Make predictions
        yield_pred = float(self.yield_model.predict(features)[0])
        mw_pred = float(self.mw_model.predict(features)[0])
        viscosity_pred = float(self.viscosity_model.predict(features)[0])
        efficiency_pred = float(self.efficiency_model.predict(features)[0])
        quality_pred = float(self.quality_model.predict(features)[0])
        cost_effectiveness_pred = float(self.cost_effectiveness_model.predict(features)[0])
        
        # Ensure predictions are within reasonable bounds
        yield_pred = max(5.0, min(100.0, yield_pred))
        mw_pred = max(30.0, min(500.0, mw_pred))
        viscosity_pred = max(0.3, min(10.0, viscosity_pred))
        efficiency_pred = max(30, min(100, int(efficiency_pred)))
        quality_pred = max(40, min(100, int(quality_pred)))
        cost_effectiveness_pred = max(35, min(100, int(cost_effectiveness_pred)))
        
        return {
            'yield': yield_pred,
            'molecularWeight': mw_pred,
            'viscosity': viscosity_pred,
            'efficiency': efficiency_pred,
            'quality': quality_pred,
            'costEffectiveness': cost_effectiveness_pred
        }


if __name__ == "__main__":
    # Example usage
    from services.dataset_generator import BiopolymerDatasetGenerator
    
    # Generate or load dataset
    generator = BiopolymerDatasetGenerator()
    dataset = generator.load_dataset('backend/data/biopolymer_dataset.csv')
    
    # Train models
    trainer = BiopolymerModelTrainer()
    metrics = trainer.train_models(dataset)
    
    print("\n=== Model Training Results ===")
    for model_name, model_metrics in metrics.items():
        print(f"\n{model_name}:")
        print(f"  Test R²: {model_metrics['test_r2']:.4f}")
        print(f"  Test RMSE: {model_metrics['test_rmse']:.4f}")
        print(f"  Test MAE: {model_metrics['test_mae']:.4f}")

