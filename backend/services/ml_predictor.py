"""
BioPolyML Prediction Service
Core ML logic for biopolymer production optimization using gradient boosting models
"""
import math
import os
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import uuid

from services.model_trainer import BiopolymerModelTrainer

logger = logging.getLogger(__name__)


class BiopolymerPredictor:
    """
    Advanced ML prediction service for biopolymer production optimization
    Uses trained gradient boosting models for accurate predictions
    """
    
    def __init__(self, model_dir: str = 'backend/models/saved_models'):
        self.model_dir = model_dir
        self.model_trainer = BiopolymerModelTrainer(model_dir=model_dir)
        self.models_loaded = False
        
        # Try to load existing models
        try:
            self.model_trainer.load_models()
            self.models_loaded = True
            logger.info("Gradient boosting models loaded successfully")
        except (FileNotFoundError, Exception) as e:
            logger.warning(f"Could not load trained models: {e}")
            logger.warning("Falling back to rule-based predictions. Please train models first.")
            self.models_loaded = False
            # Fallback to rule-based system
            self._init_fallback_system()
    
    def _init_fallback_system(self):
        """Initialize fallback rule-based system"""
        # Feedstock base effects on production parameters
        self.feedstock_factors = {
            'glucose': {'yield_factor': 1.2, 'mw_factor': 1.1, 'visc_factor': 1.0},
            'sucrose': {'yield_factor': 1.1, 'mw_factor': 1.0, 'visc_factor': 0.95},
            'cellulose': {'yield_factor': 0.9, 'mw_factor': 1.3, 'visc_factor': 1.2},
            'starch': {'yield_factor': 1.0, 'mw_factor': 1.05, 'visc_factor': 1.1},
            'organic-waste': {'yield_factor': 0.8, 'mw_factor': 0.9, 'visc_factor': 0.85}
        }
        
        # Microbial strain performance characteristics
        self.strain_factors = {
            'e-coli': {'yield_boost': 1.15, 'mw_mod': 1.0, 'visc_mod': 1.0},
            'bacillus': {'yield_boost': 1.1, 'mw_mod': 1.2, 'visc_mod': 1.1},
            'pseudomonas': {'yield_boost': 1.0, 'mw_mod': 1.1, 'visc_mod': 0.95},
            'cupriavidus': {'yield_boost': 1.25, 'mw_mod': 1.3, 'visc_mod': 1.15},
            'lactobacillus': {'yield_boost': 0.9, 'mw_mod': 0.85, 'visc_mod': 0.9}
        }
        
        # Base production parameters
        self.base_values = {
            'yield': 45.0,  # g/L
            'molecular_weight': 150.0,  # kDa
            'viscosity': 2.5  # Pa·s
        }
    
    def predict_biopolymer_properties(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate biopolymer production predictions based on input parameters
        Uses ML models if available, otherwise falls back to rule-based system
        
        Args:
            input_params: Dictionary containing production parameters
            
        Returns:
            Dictionary with prediction results and metadata
        """
        if self.models_loaded:
            return self._predict_with_ml_models(input_params)
        else:
            return self._predict_with_fallback(input_params)
    
    def _predict_with_ml_models(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        """Make predictions using trained gradient boosting models"""
        try:
            # Get ML predictions
            ml_predictions = self.model_trainer.predict(input_params)
            
            # Extract parameters for recommendations
            temperature = float(input_params.get('temperature', 37))
            ph = float(input_params.get('ph', 7.0))
            fermentation_time = float(input_params.get('fermentationTime', 48)) if input_params.get('fermentationTime') else 48.0
            
            # Calculate confidence based on model metrics
            confidence = self._calculate_ml_confidence(input_params)
            
            # Generate optimization recommendations
            recommendations = self._generate_recommendations(input_params, None, None, fermentation_time)
            
            # Compile results
            results = {
                'id': str(uuid.uuid4()),
                'results': {
                    'yield': {
                        'value': round(ml_predictions['yield'], 1),
                        'confidence': confidence,
                        'unit': 'g/L'
                    },
                    'molecularWeight': {
                        'value': int(ml_predictions['molecularWeight']),
                        'range': f"{int(ml_predictions['molecularWeight'] * 0.85)}-{int(ml_predictions['molecularWeight'] * 1.15)} kDa",
                        'unit': 'kDa'
                    },
                    'viscosity': {
                        'value': round(ml_predictions['viscosity'], 2),
                        'temperature': temperature,
                        'unit': 'Pa·s'
                    },
                    'efficiency': ml_predictions['efficiency'],
                    'quality': ml_predictions['quality'],
                    'costEffectiveness': ml_predictions['costEffectiveness'],
                    'recommendations': recommendations
                },
                'timestamp': datetime.utcnow().isoformat(),
                'parameters': input_params,
                'model_type': 'Gradient Boosting Regressor'
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error in ML prediction: {e}")
            logger.warning("Falling back to rule-based prediction")
            return self._predict_with_fallback(input_params)
    
    def _predict_with_fallback(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback rule-based prediction system"""
        # Extract and validate parameters
        feedstock_type = input_params.get('feedstockType', 'glucose')
        temperature = float(input_params.get('temperature', 37))
        ph = float(input_params.get('ph', 7.0))
        microbial_strain = input_params.get('microbialStrain', 'e-coli')
        fermentation_time = float(input_params.get('fermentationTime', 48)) if input_params.get('fermentationTime') else 48.0
        
        # Get factor multipliers
        feed_factor = self.feedstock_factors.get(feedstock_type, self.feedstock_factors['glucose'])
        strain_factor = self.strain_factors.get(microbial_strain, self.strain_factors['e-coli'])
        
        # Calculate environmental effects
        temp_effect = self._calculate_temperature_effect(temperature)
        ph_effect = self._calculate_ph_effect(ph)
        time_effect = self._calculate_time_effect(fermentation_time)
        
        # Generate core predictions
        predicted_yield = self._calculate_yield(feed_factor, strain_factor, temp_effect, ph_effect, time_effect)
        predicted_mw = self._calculate_molecular_weight(feed_factor, strain_factor, temp_effect)
        predicted_viscosity = self._calculate_viscosity(feed_factor, strain_factor, ph_effect)
        
        # Calculate performance metrics
        efficiency = self._calculate_efficiency(temp_effect, ph_effect, time_effect)
        quality = self._calculate_quality(strain_factor, temp_effect)
        cost_effectiveness = self._calculate_cost_effectiveness(feed_factor, time_effect)
        
        # Generate confidence score
        confidence = self._calculate_confidence_score(input_params, temp_effect, ph_effect)
        
        # Generate optimization recommendations
        recommendations = self._generate_recommendations(input_params, temp_effect, ph_effect, fermentation_time)
        
        # Compile results
        results = {
            'id': str(uuid.uuid4()),
            'results': {
                'yield': {
                    'value': round(predicted_yield, 1),
                    'confidence': confidence,
                    'unit': 'g/L'
                },
                'molecularWeight': {
                    'value': int(predicted_mw),
                    'range': f"{int(predicted_mw * 0.85)}-{int(predicted_mw * 1.15)} kDa",
                    'unit': 'kDa'
                },
                'viscosity': {
                    'value': round(predicted_viscosity, 2),
                    'temperature': temperature,
                    'unit': 'Pa·s'
                },
                'efficiency': int(efficiency),
                'quality': int(quality),
                'costEffectiveness': int(cost_effectiveness),
                'recommendations': recommendations
            },
            'timestamp': datetime.utcnow().isoformat(),
            'parameters': input_params,
            'model_type': 'Rule-based (fallback)'
        }
        
        return results
    
    def _calculate_ml_confidence(self, input_params: Dict) -> int:
        """Calculate confidence score for ML predictions based on model metrics"""
        base_confidence = 90  # Higher base confidence for ML models
        
        # Adjust based on parameter completeness
        if not input_params.get('fermentationTime'):
            base_confidence -= 5
        
        # Use model R² scores if available
        if hasattr(self.model_trainer, 'model_metrics') and self.model_trainer.model_metrics:
            avg_r2 = sum([m.get('test_r2', 0.8) for m in self.model_trainer.model_metrics.values()]) / len(self.model_trainer.model_metrics)
            confidence = int(base_confidence * avg_r2)
        else:
            confidence = base_confidence
        
        return min(100, max(70, confidence))
    
    def _calculate_temperature_effect(self, temperature: float) -> float:
        """Calculate temperature optimization effect (optimal at 37°C)"""
        return max(0.7, 1 - abs(37 - temperature) * 0.02)
    
    def _calculate_ph_effect(self, ph: float) -> float:
        """Calculate pH optimization effect (optimal at 7.0)"""
        return max(0.8, 1 - abs(7.0 - ph) * 0.1)
    
    def _calculate_time_effect(self, fermentation_time: float) -> float:
        """Calculate fermentation time effect (diminishing returns after 72 hours)"""
        return min(1.2, 0.8 + (fermentation_time / 120))
    
    def _calculate_yield(self, feed_factor: Dict, strain_factor: Dict, 
                       temp_effect: float, ph_effect: float, time_effect: float) -> float:
        """Calculate predicted biopolymer yield"""
        base_yield = self.base_values['yield']
        return (base_yield * 
                feed_factor['yield_factor'] * 
                strain_factor['yield_boost'] * 
                temp_effect * 
                ph_effect * 
                time_effect)
    
    def _calculate_molecular_weight(self, feed_factor: Dict, strain_factor: Dict, temp_effect: float) -> float:
        """Calculate predicted molecular weight"""
        base_mw = self.base_values['molecular_weight']
        return (base_mw * 
                feed_factor['mw_factor'] * 
                strain_factor['mw_mod'] * 
                temp_effect)
    
    def _calculate_viscosity(self, feed_factor: Dict, strain_factor: Dict, ph_effect: float) -> float:
        """Calculate predicted viscosity"""
        base_visc = self.base_values['viscosity']
        return (base_visc * 
                feed_factor['visc_factor'] * 
                strain_factor['visc_mod'] * 
                ph_effect)
    
    def _calculate_efficiency(self, temp_effect: float, ph_effect: float, time_effect: float) -> float:
        """Calculate overall production efficiency"""
        return 75 + (temp_effect * 15) + (ph_effect * 10)
    
    def _calculate_quality(self, strain_factor: Dict, temp_effect: float) -> float:
        """Calculate product quality score"""
        return 80 + ((strain_factor['yield_boost'] - 1) * 20) + (temp_effect * 10)
    
    def _calculate_cost_effectiveness(self, feed_factor: Dict, time_effect: float) -> float:
        """Calculate cost effectiveness score"""
        return 70 + (feed_factor['yield_factor'] * 15) + (time_effect * 10)
    
    def _calculate_confidence_score(self, input_params: Dict, temp_effect: float, ph_effect: float) -> int:
        """Calculate prediction confidence based on parameter completeness and optimality"""
        base_confidence = 85
        
        # Boost confidence for optimal conditions
        confidence = base_confidence + (temp_effect * 10) + (ph_effect * 5)
        
        # Reduce confidence for missing optional parameters
        if not input_params.get('fermentationTime'):
            confidence -= 5
        if not input_params.get('feedstockComposition'):
            confidence -= 3
        
        return min(100, int(confidence))
    
    def _generate_recommendations(self, input_params: Dict, temp_effect: Optional[float], 
                                ph_effect: Optional[float], fermentation_time: float) -> List[Dict[str, str]]:
        """Generate optimization recommendations based on current parameters"""
        recommendations = []
        
        temperature = float(input_params.get('temperature', 37))
        ph = float(input_params.get('ph', 7.0))
        
        # Calculate effects if not provided (for ML predictions)
        if temp_effect is None:
            temp_effect = self._calculate_temperature_effect(temperature)
        if ph_effect is None:
            ph_effect = self._calculate_ph_effect(ph)
        
        # Temperature recommendations
        if temperature < 30:
            recommendations.append({
                'title': 'Temperature Optimization',
                'description': 'Consider increasing temperature to 35-40°C for better microbial activity and yield.'
            })
        elif temperature > 42:
            recommendations.append({
                'title': 'Temperature Control',
                'description': 'High temperature may reduce microbial viability. Consider reducing to 35-40°C.'
            })
        
        # pH recommendations
        if ph < 6.5:
            recommendations.append({
                'title': 'pH Adjustment',
                'description': 'Low pH may inhibit growth. Consider adjusting to optimal range of 6.8-7.2.'
            })
        elif ph > 7.5:
            recommendations.append({
                'title': 'pH Control',
                'description': 'High pH may affect polymer properties. Optimal range is 6.8-7.2.'
            })
        
        # Fermentation time recommendations
        if fermentation_time < 48:
            recommendations.append({
                'title': 'Fermentation Time',
                'description': 'Extend fermentation to 48-72 hours for maximum yield potential.'
            })
        elif fermentation_time > 120:
            recommendations.append({
                'title': 'Process Efficiency',
                'description': 'Extended fermentation shows diminishing returns. Consider optimizing other parameters.'
            })
        
        # Strain-specific recommendations
        strain = input_params.get('microbialStrain', '')
        if strain == 'cupriavidus':
            recommendations.append({
                'title': 'Cupriavidus Optimization',
                'description': 'Excellent strain choice for PHA production. Consider nutrient limitation for better polymer accumulation.'
            })
        
        # ML-specific recommendation
        if self.models_loaded:
            recommendations.append({
                'title': 'ML-Powered Prediction',
                'description': 'This prediction uses trained gradient boosting models based on industry data for enhanced accuracy.'
            })
        
        # Default recommendation if parameters are optimal
        if len(recommendations) == 0:
            recommendations.append({
                'title': 'Excellent Parameters',
                'description': 'Your parameters are well-optimized. Consider testing scale-up conditions or exploring different feedstock compositions.'
            })
        
        return recommendations


# Global predictor instance
biopolymer_predictor = BiopolymerPredictor()