"""
Biopolymer prediction API routes
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, UploadFile, File
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import asyncio
import csv
from io import StringIO
from datetime import datetime
import asyncio

from models.prediction_models import (
    PredictionInput, 
    PredictionResponse, 
    PredictionRecord,
    PredictionListResponse,
    ErrorResponse
)
from services.ml_predictor import biopolymer_predictor
from database import get_database
import os

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("/", response_model=Dict[str, Any], 
             responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def create_prediction(
    prediction_input: PredictionInput,
    db = Depends(get_database)
):
    """
    Create a new biopolymer production prediction
    
    This endpoint accepts production parameters and returns optimized predictions
    for yield, molecular weight, viscosity, and other key metrics.
    """
    try:
        logger.info(f"Received prediction request with parameters: {prediction_input.dict()}")
        
        # Generate prediction using ML service
        prediction_result = biopolymer_predictor.predict_biopolymer_properties(
            prediction_input.dict()
        )
        
        # Prepare record for database storage
        db_record = PredictionRecord(
            id=prediction_result['id'],
            parameters=prediction_input.dict(),
            results=prediction_result['results'],
            timestamp=datetime.fromisoformat(prediction_result['timestamp'].replace('Z', '+00:00'))
        )
        
        # Store in database
        await db.predictions.insert_one(db_record.dict())
        logger.info(f"Stored prediction with ID: {prediction_result['id']}")
        
        return prediction_result
        
    except ValueError as ve:
        logger.error(f"Validation error in prediction: {str(ve)}")
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid input parameters: {str(ve)}"
        )
    except Exception as e:
        logger.error(f"Error creating prediction: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Internal server error during prediction generation"
        )


@router.get("/", response_model=PredictionListResponse,
            responses={500: {"model": ErrorResponse}})
async def get_predictions(
    limit: Optional[int] = 20,
    offset: Optional[int] = 0,
    db = Depends(get_database)
):
    """
    Retrieve stored biopolymer predictions
    
    Returns a paginated list of previous predictions with their results.
    """
    try:
        logger.info(f"Retrieving predictions with limit: {limit}, offset: {offset}")
        
        # Get total count
        total_count = await db.predictions.count_documents({})
        
        # Retrieve predictions with pagination
        cursor = db.predictions.find().sort("timestamp", -1).skip(offset).limit(limit)
        predictions = await cursor.to_list(length=limit)
        
        # Convert ObjectId to string and format response
        formatted_predictions = []
        for pred in predictions:
            pred['_id'] = str(pred['_id'])  # Convert ObjectId to string
            formatted_predictions.append({
                'id': pred['id'],
                'results': pred['results'],
                'timestamp': pred['timestamp'].isoformat() if isinstance(pred['timestamp'], datetime) else pred['timestamp'],
                'parameters': pred['parameters']
            })
        
        logger.info(f"Retrieved {len(formatted_predictions)} predictions")
        
        return PredictionListResponse(
            predictions=formatted_predictions,
            total=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error(f"Error retrieving predictions: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Internal server error while retrieving predictions"
        )


@router.get("/{prediction_id}", response_model=Dict[str, Any],
            responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def get_prediction_by_id(
    prediction_id: str,
    db = Depends(get_database)
):
    """
    Retrieve a specific prediction by ID
    """
    try:
        logger.info(f"Retrieving prediction with ID: {prediction_id}")
        
        prediction = await db.predictions.find_one({"id": prediction_id})
        
        if not prediction:
            logger.warning(f"Prediction not found: {prediction_id}")
            raise HTTPException(
                status_code=404, 
                detail=f"Prediction with ID {prediction_id} not found"
            )
        
        # Format response
        prediction['_id'] = str(prediction['_id'])
        result = {
            'id': prediction['id'],
            'results': prediction['results'],
            'timestamp': prediction['timestamp'].isoformat() if isinstance(prediction['timestamp'], datetime) else prediction['timestamp'],
            'parameters': prediction['parameters']
        }
        
        logger.info(f"Successfully retrieved prediction: {prediction_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving prediction {prediction_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Internal server error while retrieving prediction"
        )


@router.post("/batch", response_model=Dict[str, Any])
async def create_batch_predictions(
    file: UploadFile = File(...),
):
    """
    Process a CSV file containing multiple parameter sets for batch prediction.
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        content = await file.read()
        # Decode and parse CSV
        text_content = content.decode('utf-8')
        csv_reader = csv.DictReader(StringIO(text_content))
        
        results = []
        for row in csv_reader:
            try:
                # Clean and map row to prediction input
                input_params = {
                    "feedstockType": str(row.get("feedstockType", "glucose") or "glucose"),
                    "feedstockComposition": str(row.get("feedstockComposition", "")),
                    "temperature": float(row.get("temperature", 37.0) or 37.0),
                    "ph": float(row.get("ph", 7.0) or 7.0),
                    "microbialStrain": str(row.get("microbialStrain", "e-coli") or "e-coli"),
                    "fermentationTime": float(row.get("fermentationTime", 48.0) or 48.0),
                    "additionalParams": str(row.get("additionalParams", ""))
                }
                
                # Predict
                prediction_result = biopolymer_predictor.predict_biopolymer_properties(input_params)
                
                # Append summary
                results.append({
                    "params": input_params,
                    "yield": prediction_result["results"]["yield"]["value"],
                    "efficiency": prediction_result["results"]["efficiency"],
                    "quality": prediction_result["results"]["quality"],
                    "profit": prediction_result["results"].get("estimatedProfit", 0),
                    "ecoScore": prediction_result["results"].get("ecoScore", 0)
                })
            except Exception as row_error:
                logger.warning(f"Skipping row due to error: {str(row_error)}")
                continue
            
        # Sort by profit and return top
        results.sort(key=lambda x: x["profit"], reverse=True)
        top_results = results[:20]
        
        return {
            "total_processed": len(results),
            "top_results": top_results
        }
        
    except Exception as e:
        logger.error(f"Error processing batch prediction: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing CSV: {str(e)}"
        )


@router.get("/model/status", response_model=Dict[str, Any])
async def get_model_status():
    """
    Get the status of the ML models
    
    Returns information about whether ML models are loaded and their performance metrics.
    """
    try:
        status = {
            'models_loaded': biopolymer_predictor.models_loaded,
            'model_type': 'Gradient Boosting Regressor' if biopolymer_predictor.models_loaded else 'Rule-based (fallback)',
            'model_directory': biopolymer_predictor.model_dir
        }
        
        if biopolymer_predictor.models_loaded and hasattr(biopolymer_predictor.model_trainer, 'model_metrics'):
            status['model_metrics'] = biopolymer_predictor.model_trainer.model_metrics
        else:
            status['model_metrics'] = None
            status['message'] = 'Models not trained. Run train_models.py to train models.'
        
        return status
    except Exception as e:
        logger.error(f"Error getting model status: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while retrieving model status"
        )


@router.post("/model/retrain", response_model=Dict[str, Any])
async def retrain_models(
    background_tasks: BackgroundTasks,
    n_samples: Optional[int] = 5000,
    use_existing_data: bool = True
):
    """
    Retrain the ML models with new or existing data
    
    This endpoint triggers model retraining in the background.
    The training process will generate new data if needed and retrain all models.
    
    Args:
        n_samples: Number of samples to generate if creating new dataset
        use_existing_data: Whether to use existing dataset if available
    """
    def train_models_sync():
        """Synchronous model training function"""
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        
        from services.dataset_generator import BiopolymerDatasetGenerator
        from services.model_trainer import BiopolymerModelTrainer
        
        try:
            logger.info("Starting model retraining...")
            
            # Generate or load dataset
            generator = BiopolymerDatasetGenerator()
            dataset_path = 'backend/data/biopolymer_dataset.csv'
            
            if use_existing_data and os.path.exists(dataset_path):
                dataset = generator.load_dataset(dataset_path)
            else:
                dataset = generator.generate_dataset(n_samples=n_samples)
                generator.save_dataset(dataset, dataset_path)
            
            # Train models
            trainer = BiopolymerModelTrainer(model_dir=biopolymer_predictor.model_dir)
            metrics = trainer.train_models(dataset, test_size=0.2, random_state=42)
            
            # Reload models in predictor
            biopolymer_predictor.model_trainer.load_models()
            biopolymer_predictor.models_loaded = True
            
            logger.info("Model retraining completed successfully!")
            return metrics
        except Exception as e:
            logger.error(f"Error during model retraining: {str(e)}")
            raise
    
    try:
        # Run training in background
        background_tasks.add_task(train_models_sync)
        
        return {
            'status': 'training_started',
            'message': 'Model retraining has been started in the background. Check model status endpoint for updates.',
            'n_samples': n_samples,
            'use_existing_data': use_existing_data
        }
    except Exception as e:
        logger.error(f"Error starting model retraining: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error while starting model retraining: {str(e)}"
        )