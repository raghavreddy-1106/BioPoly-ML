# BioPolyML Backend Integration Contracts

## API Contracts

### 1. Prediction Endpoint
**POST** `/api/predictions`

**Request Body:**
```json
{
  "feedstockType": "glucose|sucrose|cellulose|starch|organic-waste",
  "feedstockComposition": "string (optional)",
  "temperature": "number (25-45°C)",
  "ph": "number (6.0-8.0)",
  "microbialStrain": "e-coli|bacillus|pseudomonas|cupriavidus|lactobacillus",
  "fermentationTime": "number (hours, optional)",
  "additionalParams": "string (optional)"
}
```

**Response:**
```json
{
  "id": "string (prediction ID)",
  "results": {
    "yield": {
      "value": "number",
      "confidence": "number (0-100)",
      "unit": "g/L"
    },
    "molecularWeight": {
      "value": "number",
      "range": "string (e.g., '128-172 kDa')",
      "unit": "kDa"
    },
    "viscosity": {
      "value": "number",
      "temperature": "number",
      "unit": "Pa·s"
    },
    "efficiency": "number (0-100)",
    "quality": "number (0-100)",
    "costEffectiveness": "number (0-100)",
    "recommendations": [
      {
        "title": "string",
        "description": "string"
      }
    ]
  },
  "timestamp": "ISO datetime",
  "parameters": "object (input params)"
}
```

### 2. Prediction History Endpoint
**GET** `/api/predictions`

**Response:**
```json
{
  "predictions": [
    {
      "id": "string",
      "results": "object (same as prediction response)",
      "timestamp": "ISO datetime",
      "parameters": "object"
    }
  ],
  "total": "number"
}
```

### 3. Health Check Endpoint (existing)
**GET** `/api/`
- Returns: `{"message": "Hello World"}`

## Mock Data to Replace

### Current Mock Implementation
- **File**: `/app/frontend/src/data/mockData.js`
- **Function**: `mockPredictionData.generatePrediction(formData)`
- **Logic**: Sophisticated ML simulation with feedstock factors, strain factors, temperature/pH effects

### Backend ML Algorithm Requirements
1. **Feedstock Factors**: Different base multipliers for glucose, sucrose, cellulose, starch, organic-waste
2. **Microbial Strain Effects**: Yield boost, molecular weight, and viscosity modifiers
3. **Environmental Optimization**: Temperature (optimal 37°C) and pH (optimal 7.0) curves
4. **Time Dependency**: Fermentation time effects with diminishing returns
5. **Confidence Calculation**: Based on parameter completeness and optimality
6. **Recommendations Engine**: Context-aware optimization suggestions

## Backend Implementation Plan

### 1. Database Models
```python
class PredictionInput(BaseModel):
    feedstock_type: str
    feedstock_composition: Optional[str]
    temperature: float
    ph: float
    microbial_strain: str
    fermentation_time: Optional[float]
    additional_params: Optional[str]

class PredictionResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    parameters: PredictionInput
    results: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_id: Optional[str] = None  # For future user management
```

### 2. ML Prediction Service
- **File**: `/app/backend/services/ml_predictor.py`
- **Purpose**: Core ML logic (currently rule-based, extensible to real ML models)
- **Methods**: 
  - `predict_biopolymer_properties(input_params)`
  - `calculate_confidence_score(input_params)`
  - `generate_recommendations(input_params, results)`

### 3. API Endpoints
- **File**: `/app/backend/routes/predictions.py`
- **Endpoints**: POST `/api/predictions`, GET `/api/predictions`
- **Validation**: Pydantic models for input validation
- **Error Handling**: Proper HTTP status codes and error messages

## Frontend Integration Changes

### 1. Replace Mock Data Usage
**File**: `/app/frontend/src/components/PredictionInterface.jsx`

**Current Mock Call:**
```javascript
const results = mockPredictionData.generatePrediction(formData);
```

**Replace With API Call:**
```javascript
const response = await axios.post(`${REACT_APP_BACKEND_URL}/api/predictions`, formData);
const results = response.data.results;
```

### 2. Error Handling
- Add try-catch blocks around API calls
- Display appropriate error messages using toast notifications
- Handle loading states during API requests

### 3. Data Transformation
- Ensure frontend data matches API contract format
- Add any necessary data mapping between frontend form and API payload

## Database Schema

### Collections

#### predictions
```javascript
{
  _id: ObjectId,
  id: "string (UUID)",
  parameters: {
    feedstock_type: "string",
    feedstock_composition: "string",
    temperature: "number",
    ph: "number",
    microbial_strain: "string",
    fermentation_time: "number",
    additional_params: "string"
  },
  results: {
    yield: { value: "number", confidence: "number", unit: "string" },
    molecular_weight: { value: "number", range: "string", unit: "string" },
    viscosity: { value: "number", temperature: "number", unit: "string" },
    efficiency: "number",
    quality: "number",
    cost_effectiveness: "number",
    recommendations: [{ title: "string", description: "string" }]
  },
  timestamp: "DateTime",
  created_at: "DateTime",
  updated_at: "DateTime"
}
```

## Implementation Sequence

1. ✅ **Frontend with Mock Data** - COMPLETED
2. 🔄 **Backend ML Service** - NEXT
3. 🔄 **API Endpoints** - NEXT  
4. 🔄 **Database Integration** - NEXT
5. 🔄 **Frontend-Backend Integration** - NEXT
6. 🔄 **Testing & Validation** - NEXT

## Success Criteria

- [ ] POST `/api/predictions` returns accurate biopolymer predictions
- [ ] GET `/api/predictions` retrieves stored prediction history
- [ ] Frontend successfully replaces mock data with real API calls
- [ ] ML algorithm produces scientifically reasonable results
- [ ] Error handling works for invalid inputs
- [ ] Database stores and retrieves predictions correctly
- [ ] All existing frontend functionality preserved
- [ ] Response times under 3 seconds for predictions

## Notes

- Keep the sophisticated ML logic from mock data as baseline
- Ensure all current frontend features continue working
- Add proper input validation and error handling
- Consider future extensibility for real ML model integration