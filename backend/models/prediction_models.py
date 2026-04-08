"""
Pydantic models for biopolymer prediction API
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


class PredictionInput(BaseModel):
    """Input parameters for biopolymer prediction"""
    feedstockType: str = Field(..., description="Type of feedstock used")
    feedstockComposition: Optional[str] = Field(None, description="Detailed feedstock composition")
    temperature: float = Field(..., description="Temperature in Celsius")
    ph: float = Field(..., description="pH level")
    microbialStrain: str = Field(..., description="Microbial strain used for production")
    fermentationTime: Optional[float] = Field(None, description="Fermentation time in hours")
    additionalParams: Optional[str] = Field(None, description="Additional process parameters")
    
    @validator('feedstockType')
    def validate_feedstock_type(cls, v):
        allowed_types = ['glucose', 'sucrose', 'cellulose', 'starch', 'organic-waste']
        if v not in allowed_types:
            raise ValueError(f'feedstockType must be one of: {allowed_types}')
        return v
    
    @validator('microbialStrain')
    def validate_microbial_strain(cls, v):
        allowed_strains = ['e-coli', 'bacillus', 'pseudomonas', 'cupriavidus', 'lactobacillus']
        if v not in allowed_strains:
            raise ValueError(f'microbialStrain must be one of: {allowed_strains}')
        return v


class YieldPrediction(BaseModel):
    """Yield prediction result"""
    value: float = Field(..., description="Predicted yield value")
    confidence: int = Field(..., ge=0, le=100, description="Confidence percentage")
    unit: str = Field(default="g/L", description="Unit of measurement")


class MolecularWeightPrediction(BaseModel):
    """Molecular weight prediction result"""
    value: int = Field(..., description="Predicted molecular weight value")
    range: str = Field(..., description="Molecular weight range")
    unit: str = Field(default="kDa", description="Unit of measurement")


class ViscosityPrediction(BaseModel):
    """Viscosity prediction result"""
    value: float = Field(..., description="Predicted viscosity value")
    temperature: float = Field(..., description="Temperature at which viscosity was measured")
    unit: str = Field(default="Pa·s", description="Unit of measurement")


class Recommendation(BaseModel):
    """Optimization recommendation"""
    title: str = Field(..., description="Recommendation title")
    description: str = Field(..., description="Detailed recommendation description")


class PredictionResults(BaseModel):
    """Complete prediction results"""
    yield_: YieldPrediction = Field(..., alias="yield", description="Yield prediction")
    molecularWeight: MolecularWeightPrediction = Field(..., description="Molecular weight prediction")
    viscosity: ViscosityPrediction = Field(..., description="Viscosity prediction")
    efficiency: int = Field(..., ge=0, le=100, description="Production efficiency score")
    quality: int = Field(..., ge=0, le=100, description="Product quality score")
    ecoScore: int = Field(..., ge=0, le=100, description="Sustainability eco-score (0-100)")
    carbonSaved: float = Field(..., description="Estimated carbon emissions saved (kg CO2e)")
    recommendations: List[Recommendation] = Field(..., description="Optimization recommendations")
    model_comparison: Optional[Dict[str, Dict[str, Any]]] = Field(None, description="Detailed predictions from each algorithm")
    evaluationMatrix: Optional[Dict[str, Dict[str, Any]]] = Field(None, description="Training evaluation matrix for the models")


class PredictionResponse(BaseModel):
    """Complete prediction API response"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Prediction ID")
    results: PredictionResults = Field(..., description="Prediction results")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Prediction timestamp")
    parameters: PredictionInput = Field(..., description="Input parameters used for prediction")


class PredictionRecord(BaseModel):
    """Database record for prediction"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique prediction ID")
    parameters: Dict[str, Any] = Field(..., description="Input parameters")
    results: Dict[str, Any] = Field(..., description="Prediction results")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        allow_population_by_field_name = True


class PredictionListResponse(BaseModel):
    """Response for listing predictions"""
    predictions: List[Dict[str, Any]] = Field(..., description="List of predictions")
    total: int = Field(..., description="Total number of predictions")
    limit: Optional[int] = Field(None, description="Number of results per page")
    offset: Optional[int] = Field(None, description="Offset for pagination")


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    code: Optional[str] = Field(None, description="Error code")