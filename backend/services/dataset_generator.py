"""
Biopolymer Production Dataset Generator
Generates realistic industry-standard datasets for biopolymer production
Based on real-world biopolymer production parameters and relationships
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import os
import json


class BiopolymerDatasetGenerator:
    """
    Generates realistic biopolymer production datasets based on industry standards
    """
    
    def __init__(self):
        # Industry-standard parameter ranges based on research literature
        self.feedstock_characteristics = {
            'glucose': {
                'yield_base': 50.0, 'yield_std': 8.0,
                'mw_base': 180.0, 'mw_std': 25.0,
                'visc_base': 2.8, 'visc_std': 0.5,
                'optimal_temp': 37.0, 'optimal_ph': 7.0
            },
            'sucrose': {
                'yield_base': 45.0, 'yield_std': 7.0,
                'mw_base': 165.0, 'mw_std': 22.0,
                'visc_base': 2.6, 'visc_std': 0.45,
                'optimal_temp': 35.0, 'optimal_ph': 6.8
            },
            'cellulose': {
                'yield_base': 38.0, 'yield_std': 6.0,
                'mw_base': 220.0, 'mw_std': 35.0,
                'visc_base': 3.2, 'visc_std': 0.6,
                'optimal_temp': 40.0, 'optimal_ph': 7.2
            },
            'starch': {
                'yield_base': 42.0, 'yield_std': 7.5,
                'mw_base': 195.0, 'mw_std': 28.0,
                'visc_base': 2.9, 'visc_std': 0.55,
                'optimal_temp': 38.0, 'optimal_ph': 7.0
            },
            'organic-waste': {
                'yield_base': 32.0, 'yield_std': 8.0,
                'mw_base': 140.0, 'mw_std': 30.0,
                'visc_base': 2.2, 'visc_std': 0.5,
                'optimal_temp': 36.0, 'optimal_ph': 6.5
            }
        }
        
        self.strain_characteristics = {
            'e-coli': {'yield_mult': 1.15, 'mw_mult': 1.0, 'visc_mult': 1.0},
            'bacillus': {'yield_mult': 1.1, 'mw_mult': 1.2, 'visc_mult': 1.1},
            'pseudomonas': {'yield_mult': 1.0, 'mw_mult': 1.1, 'visc_mult': 0.95},
            'cupriavidus': {'yield_mult': 1.25, 'mw_mult': 1.3, 'visc_mult': 1.15},
            'lactobacillus': {'yield_mult': 0.9, 'mw_mult': 0.85, 'visc_mult': 0.9}
        }
    
    def generate_dataset(self, n_samples: int = 5000, random_seed: int = 42) -> pd.DataFrame:
        """
        Generate a comprehensive biopolymer production dataset
        
        Args:
            n_samples: Number of samples to generate
            random_seed: Random seed for reproducibility
            
        Returns:
            DataFrame with features and target variables
        """
        np.random.seed(random_seed)
        
        data = []
        feedstocks = list(self.feedstock_characteristics.keys())
        strains = list(self.strain_characteristics.keys())
        
        for i in range(n_samples):
            # Randomly select feedstock and strain
            feedstock = np.random.choice(feedstocks)
            strain = np.random.choice(strains)
            
            # Get base characteristics
            feed_chars = self.feedstock_characteristics[feedstock]
            strain_chars = self.strain_characteristics[strain]
            
            # Generate realistic parameter ranges
            temp = np.random.normal(feed_chars['optimal_temp'], 3.0)
            temp = np.clip(temp, 20, 50)
            
            ph = np.random.normal(feed_chars['optimal_ph'], 0.5)
            ph = np.clip(ph, 5.0, 9.0)
            
            # Fermentation time (hours) - realistic distribution
            time = np.random.gamma(2, 25)  # Skewed towards 48-72 hours
            time = np.clip(time, 12, 300)
            
            # Calculate temperature effect (optimal around feedstock's optimal temp)
            temp_deviation = abs(temp - feed_chars['optimal_temp'])
            temp_effect = max(0.6, 1.0 - (temp_deviation / 15.0))
            
            # Calculate pH effect (optimal around feedstock's optimal pH)
            ph_deviation = abs(ph - feed_chars['optimal_ph'])
            ph_effect = max(0.7, 1.0 - (ph_deviation / 2.0))
            
            # Time effect (diminishing returns after 72 hours)
            time_effect = min(1.2, 0.7 + (time / 100.0))
            
            # Generate target variables with realistic relationships
            # Yield calculation
            base_yield = feed_chars['yield_base']
            yield_noise = np.random.normal(0, feed_chars['yield_std'])
            yield_value = (base_yield * 
                          strain_chars['yield_mult'] * 
                          temp_effect * 
                          ph_effect * 
                          time_effect + 
                          yield_noise)
            yield_value = max(10.0, yield_value)  # Minimum yield
            
            # Molecular weight calculation
            base_mw = feed_chars['mw_base']
            mw_noise = np.random.normal(0, feed_chars['mw_std'])
            mw_value = (base_mw * 
                       strain_chars['mw_mult'] * 
                       temp_effect * 
                       (1 + time_effect * 0.1) + 
                       mw_noise)
            mw_value = max(50.0, mw_value)  # Minimum MW
            
            # Viscosity calculation
            base_visc = feed_chars['visc_base']
            visc_noise = np.random.normal(0, feed_chars['visc_std'])
            visc_value = (base_visc * 
                         strain_chars['visc_mult'] * 
                         ph_effect * 
                         (1 + (mw_value / 200.0) * 0.3) + 
                         visc_noise)
            visc_value = max(0.5, visc_value)  # Minimum viscosity
            
            # Calculate derived metrics
            efficiency = 60 + (temp_effect * 20) + (ph_effect * 15) + np.random.normal(0, 5)
            efficiency = np.clip(efficiency, 40, 100)
            
            quality = 70 + ((strain_chars['yield_mult'] - 1) * 15) + (temp_effect * 10) + np.random.normal(0, 5)
            quality = np.clip(quality, 50, 100)
            
            cost_effectiveness = 65 + (feed_chars['yield_base'] / 10) + (time_effect * 8) + np.random.normal(0, 5)
            cost_effectiveness = np.clip(cost_effectiveness, 45, 100)
            
            # Store sample
            data.append({
                'feedstockType': feedstock,
                'microbialStrain': strain,
                'temperature': round(temp, 1),
                'ph': round(ph, 2),
                'fermentationTime': round(time, 1),
                'yield': round(yield_value, 1),
                'molecularWeight': round(mw_value, 1),
                'viscosity': round(visc_value, 2),
                'efficiency': round(efficiency, 1),
                'quality': round(quality, 1),
                'costEffectiveness': round(cost_effectiveness, 1)
            })
        
        return pd.DataFrame(data)
    
    def save_dataset(self, df: pd.DataFrame, filepath: str = 'data/biopolymer_dataset.csv'):
        """Save dataset to CSV file"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        df.to_csv(filepath, index=False)
        print(f"Dataset saved to {filepath}")
    
    def load_dataset(self, filepath: str = 'data/biopolymer_dataset.csv') -> pd.DataFrame:
        """Load dataset from CSV file"""
        if os.path.exists(filepath):
            return pd.read_csv(filepath)
        else:
            print(f"Dataset not found at {filepath}. Generating new dataset...")
            df = self.generate_dataset()
            self.save_dataset(df, filepath)
            return df


if __name__ == "__main__":
    # Generate and save dataset
    generator = BiopolymerDatasetGenerator()
    dataset = generator.generate_dataset(n_samples=5000)
    generator.save_dataset(dataset, 'backend/data/biopolymer_dataset.csv')
    print(f"\nDataset generated with {len(dataset)} samples")
    print("\nDataset Statistics:")
    print(dataset.describe())

