"""
Model Training Script
Trains gradient boosting models for biopolymer production prediction
"""
import os
import sys
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from services.dataset_generator import BiopolymerDatasetGenerator
from services.model_trainer import BiopolymerModelTrainer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main training function"""
    logger.info("=" * 60)
    logger.info("Biopolymer ML Model Training")
    logger.info("=" * 60)
    
    # Configuration
    dataset_path = 'backend/data/biopolymer_dataset.csv'
    model_dir = 'backend/models/saved_models'
    n_samples = 5000  # Number of samples to generate if dataset doesn't exist
    
    # Step 1: Generate or load dataset
    logger.info("\n[Step 1] Preparing dataset...")
    generator = BiopolymerDatasetGenerator()
    
    if os.path.exists(dataset_path):
        logger.info(f"Loading existing dataset from {dataset_path}")
        dataset = generator.load_dataset(dataset_path)
    else:
        logger.info(f"Dataset not found. Generating new dataset with {n_samples} samples...")
        dataset = generator.generate_dataset(n_samples=n_samples)
        generator.save_dataset(dataset, dataset_path)
    
    logger.info(f"Dataset loaded: {len(dataset)} samples")
    logger.info(f"Dataset columns: {list(dataset.columns)}")
    logger.info(f"\nDataset statistics:")
    print(dataset.describe())
    
    # Step 2: Train models
    logger.info("\n[Step 2] Training gradient boosting models...")
    trainer = BiopolymerModelTrainer(model_dir=model_dir)
    
    # Train models with 80/20 train/test split
    metrics = trainer.train_models(dataset, test_size=0.2, random_state=42)
    
    # Step 3: Display results
    logger.info("\n" + "=" * 60)
    logger.info("Training Results Summary")
    logger.info("=" * 60)
    
    for algo_name, algo_metrics in metrics.items():
        logger.info(f"\n{algo_name.upper()} Algorithm:")
        for target_name, target_metrics in algo_metrics.items():
            logger.info(f"  Target {target_name}:")
            logger.info(f"    Test R² Score:     {target_metrics['test_r2']:.4f}")
            logger.info(f"    Test RMSE:          {target_metrics['test_r2']:.4f}")
            logger.info(f"    CV R² Mean:         {target_metrics['cv_r2_mean']:.4f}")
    
    logger.info("\n" + "=" * 60)
    logger.info("Models saved successfully!")
    logger.info(f"Model directory: {model_dir}")
    logger.info("=" * 60)
    
    # Step 4: Test prediction
    logger.info("\n[Step 3] Testing prediction with sample input...")
    try:
        trainer.load_models()  # Reload to test
        sample_input = {
            'feedstockType': 'glucose',
            'microbialStrain': 'e-coli',
            'temperature': 37.0,
            'ph': 7.0,
            'fermentationTime': 48.0
        }
        prediction = trainer.predict(sample_input)
        logger.info(f"\nSample Prediction:")
        logger.info(f"  Input: {sample_input}")
        for algo, preds in prediction.items():
            logger.info(f"  Algorithm {algo.upper()}:")
            logger.info(f"    Yield: {preds['yield']:.1f} g/L")
            logger.info(f"    Molecular Weight: {preds['molecularWeight']:.1f} kDa")
            logger.info(f"    Viscosity: {preds['viscosity']:.2f} Pa·s")
            logger.info(f"    Efficiency: {preds['efficiency']}")
            logger.info(f"    Quality: {preds['quality']}")
            logger.info(f"    Cost Effectiveness: {preds['costEffectiveness']}")
    except Exception as e:
        logger.error(f"Error testing prediction: {e}")
    
    logger.info("\nTraining completed successfully!")
    logger.info("\nNext steps:")
    logger.info("1. Start the FastAPI server: python3 -m uvicorn server:app --reload")
    logger.info("2. The ML predictor will automatically load these trained models")
    logger.info("3. Make predictions via the API endpoint: POST /api/predictions/")


if __name__ == "__main__":
    main()

