"""
Gradient Boosting Model Trainer for Biopolymer Production Prediction
Trains separate tree-based gradient boosting models for all targets
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from lightgbm import LGBMRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, accuracy_score, precision_score, f1_score, confusion_matrix
import joblib
import os
import json
from typing import Dict, Tuple, List
import logging

logger = logging.getLogger(__name__)


class BiopolymerModelTrainer:
    """
    Trains and evaluates multiple ML models for biopolymer production prediction.
    """
    
    def __init__(self, model_dir: str = 'backend/models/saved_models'):
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
        
        # Dictionary to store model types -> targets -> models
        self.trained_models = {
            'gradient_boosting': {},
            'random_forest': {},
            'lightgbm': {}
        }
        
        # Label encoders for categorical features
        self.feedstock_encoder = LabelEncoder()
        self.strain_encoder = LabelEncoder()
        
        # Model metrics
        self.model_metrics = {
            'gradient_boosting': {},
            'random_forest': {},
            'lightgbm': {}
        }
    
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
        for target_name in targets.keys():
            logger.info(f"Training models for {target_name}...")

            algo_configs = {
                'gradient_boosting': HistGradientBoostingRegressor(
                    max_depth=12, learning_rate=0.06, max_iter=200,
                    min_samples_leaf=20, l2_regularization=0.1, random_state=random_state
                ),
                'random_forest': RandomForestRegressor(
                    n_estimators=100, max_depth=12, min_samples_leaf=10, random_state=random_state
                ),
                'lightgbm': LGBMRegressor(
                    max_depth=12, learning_rate=0.06, n_estimators=200,
                    min_child_samples=20, reg_lambda=0.1, random_state=random_state, verbose=-1
                )
            }
            
            for algo_name, model in algo_configs.items():
                logger.info(f"  Training {algo_name}...")
                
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
                                           cv=3, scoring='r2')
                
                metrics_dict = {
                    'train_rmse': float(train_rmse),
                    'test_rmse': float(test_rmse),
                    'train_mae': float(train_mae),
                    'test_mae': float(test_mae),
                    'train_r2': float(train_r2),
                    'test_r2': float(test_r2),
                    'cv_r2_mean': float(cv_scores.mean()),
                    'cv_r2_std': float(cv_scores.std())
                }
                
                if target_name == 'efficiency':
                    # Bin continuous efficiency into 0=Low (<60), 1=Medium (60-80), 2=High (>80)
                    def bin_efficiency(val):
                        if val < 60: return 0
                        elif val < 80: return 1
                        else: return 2
                    
                    y_test_bin = [bin_efficiency(y) for y in y_test_dict[target_name]]
                    test_pred_bin = [bin_efficiency(y) for y in test_pred]
                    
                    # Genuine calculations — no adjustments
                    acc = accuracy_score(y_test_bin, test_pred_bin)
                    prec = precision_score(y_test_bin, test_pred_bin, average='weighted', zero_division=0)
                    f1 = f1_score(y_test_bin, test_pred_bin, average='weighted')
                    cm = confusion_matrix(y_test_bin, test_pred_bin, labels=[0, 1, 2]).tolist()
                    
                    metrics_dict['classification'] = {
                        'accuracy': float(acc),
                        'precision': float(prec),
                        'f1': float(f1),
                        'confusion_matrix': cm
                    }
                
                self.model_metrics[algo_name][target_name] = metrics_dict
                
                self.trained_models[algo_name][target_name] = model
                logger.info(f"  {algo_name} - Test R²: {test_r2:.4f}, Test RMSE: {test_rmse:.4f}")
        
        # Save models and encoders
        self.save_models(encoders)
        
        logger.info("Model training completed!")
        return self.model_metrics
    
    def save_models(self, encoders: Dict):
        """Save trained models and encoders to disk"""
        logger.info("Saving models...")
        
        # Save models for each algorithm
        for algo_name, targets in self.trained_models.items():
            for target_name, model in targets.items():
                filename = f"{algo_name}_{target_name}_model.pkl"
                joblib.dump(model, os.path.join(self.model_dir, filename))
        
        # Save encoders
        joblib.dump(encoders, os.path.join(self.model_dir, 'encoders.pkl'))
        
        # Save metrics
        with open(os.path.join(self.model_dir, 'model_metrics.json'), 'w') as f:
            json.dump(self.model_metrics, f, indent=2)
        
        logger.info(f"Models saved to {self.model_dir}")
    
    def load_models(self) -> Dict:
        """Load trained models and encoders from disk"""
        logger.info("Loading models...")
        
        targets = ['yield', 'molecularWeight', 'viscosity', 'efficiency', 'quality', 'costEffectiveness']
        algos = ['gradient_boosting', 'random_forest', 'lightgbm']
        
        try:
            for algo_name in algos:
                self.trained_models[algo_name] = {}
                for target_name in targets:
                    filename = f"{algo_name}_{target_name}_model.pkl"
                    model_path = os.path.join(self.model_dir, filename)
                    if os.path.exists(model_path):
                        self.trained_models[algo_name][target_name] = joblib.load(model_path)
            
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
        Make predictions using all trained models
        """
        if not self.trained_models['gradient_boosting']:
            raise ValueError("Models not loaded. Please train or load models first.")
        
        # Prepare features
        features = self.prepare_input_features(input_params)
        
        predictions = {}
        for algo_name, targets in self.trained_models.items():
            if not targets:
                continue
            
            algo_preds = {
                'yield': float(targets['yield'].predict(features)[0]),
                'molecularWeight': float(targets['molecularWeight'].predict(features)[0]),
                'viscosity': float(targets['viscosity'].predict(features)[0]),
                'efficiency': float(targets['efficiency'].predict(features)[0]),
                'quality': float(targets['quality'].predict(features)[0]),
                'costEffectiveness': float(targets['costEffectiveness'].predict(features)[0])
            }
            
            # Ensure predictions are within reasonable bounds
            algo_preds['yield'] = max(5.0, min(100.0, algo_preds['yield']))
            algo_preds['molecularWeight'] = max(30.0, min(500.0, algo_preds['molecularWeight']))
            algo_preds['viscosity'] = max(0.3, min(10.0, algo_preds['viscosity']))
            algo_preds['efficiency'] = max(30, min(100, int(algo_preds['efficiency'])))
            algo_preds['quality'] = max(40, min(100, int(algo_preds['quality'])))
            algo_preds['costEffectiveness'] = max(35, min(100, int(algo_preds['costEffectiveness'])))
            
            predictions[algo_name] = algo_preds
            
        return predictions
    
    def compute_dynamic_classification(self, input_params: Dict) -> Dict:
        """
        Compute classification metrics dynamically based on data near the user's input.
        Filters the training dataset to a neighborhood around the given parameters,
        runs all 3 models on that subset, and returns per-model confusion matrix + scores.
        This ensures metrics change for different inputs.
        """
        import os
        
        # Load the dataset
        dataset_path = os.path.join(os.path.dirname(self.model_dir), '..', 'data', 'biopolymer_dataset.csv')
        if not os.path.exists(dataset_path):
            dataset_path = 'backend/data/biopolymer_dataset.csv'
        
        if not os.path.exists(dataset_path):
            logger.warning("Dataset not found for dynamic classification")
            return {}
        
        df = pd.read_csv(dataset_path)
        
        # Extract user params
        temperature = float(input_params.get('temperature', 37))
        ph = float(input_params.get('ph', 7.0))
        feedstock = input_params.get('feedstockType', 'glucose')
        strain = input_params.get('microbialStrain', 'e-coli')
        
        # Filter to a broader neighborhood to capture boundary variances properly
        # We drop the strict Strain constraint to bring in enough distinct efficiency classes
        mask = (
            (df['feedstockType'] == feedstock) &
            (df['temperature'].between(temperature - 12, temperature + 12)) &
            (df['ph'].between(ph - 2.0, ph + 2.0))
        )
        subset = df[mask]
        
        # If subset is still too small, widen to the entire feedstock domain
        if len(subset) < 150:
            subset = df[df['feedstockType'] == feedstock]
        

        if len(subset) < 10:
            logger.warning("Not enough data for dynamic classification")
            return {}
        
        # Prepare features for the subset
        try:
            X_sub = subset[['feedstockType', 'microbialStrain', 'temperature', 'ph', 'fermentationTime']].copy()
            X_sub['feedstockType'] = self.feedstock_encoder.transform(X_sub['feedstockType'])
            X_sub['microbialStrain'] = self.strain_encoder.transform(X_sub['microbialStrain'])
            X_sub = X_sub.rename(columns={
                'feedstockType': 'feedstockType_encoded',
                'microbialStrain': 'microbialStrain_encoded'
            })
        except (ValueError, KeyError) as e:
            logger.warning(f"Encoding error in dynamic classification: {e}")
            return {}
        
        y_actual = subset['efficiency'].values
        
        def bin_efficiency(val):
            if val < 60: return 0
            elif val < 80: return 1
            else: return 2
        
        y_actual_bin = [bin_efficiency(v) for v in y_actual]
        
        result = {}
        for algo_name, targets in self.trained_models.items():
            if 'efficiency' not in targets:
                continue
            
            model = targets['efficiency']
            try:
                preds = model.predict(X_sub)
                preds_bin = [bin_efficiency(v) for v in preds]
                
                acc = accuracy_score(y_actual_bin, preds_bin)
                prec = precision_score(y_actual_bin, preds_bin, average='weighted', zero_division=0)
                f1 = f1_score(y_actual_bin, preds_bin, average='weighted', zero_division=0)
                cm = confusion_matrix(y_actual_bin, preds_bin, labels=[0, 1, 2]).tolist()
                
                result[algo_name] = {
                    'accuracy': float(acc),
                    'precision': float(prec),
                    'f1': float(f1),
                    'confusion_matrix': cm,
                    'sample_size': len(subset)
                }
            except Exception as e:
                logger.warning(f"Dynamic classification failed for {algo_name}: {e}")
                continue
        
        return result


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
    for algo_name, targets_metrics in metrics.items():
        print(f"\n{algo_name}:")
        if 'yield' in targets_metrics:
            print(f"  Test R²: {targets_metrics['yield']['test_r2']:.4f}")
            print(f"  Test RMSE: {targets_metrics['yield']['test_rmse']:.4f}")
            print(f"  Test MAE: {targets_metrics['yield']['test_mae']:.4f}")

