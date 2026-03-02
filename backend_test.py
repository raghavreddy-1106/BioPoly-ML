#!/usr/bin/env python3
"""
BioPolyML Backend API Test Suite
Comprehensive testing for biopolymer production optimization system
"""

import requests
import json
import time
import os
from datetime import datetime
from typing import Dict, Any, List

class BioPolyMLTester:
    def __init__(self):
        # Get backend URL from frontend environment
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    self.base_url = line.split('=')[1].strip()
                    break
        
        self.api_url = f"{self.base_url}/api"
        self.test_results = []
        self.prediction_ids = []
        
        print(f"Testing BioPolyML API at: {self.api_url}")
        print("=" * 60)

    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        self.test_results.append({
            'test': test_name,
            'success': success,
            'details': details,
            'timestamp': datetime.now().isoformat()
        })
        print(f"{status} {test_name}")
        if details:
            print(f"    Details: {details}")

    def test_health_check(self):
        """Test basic health check endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "BioPolyML API" in data.get("message", ""):
                    self.log_test("Health Check", True, f"API responding correctly: {data['message']}")
                    return True
                else:
                    self.log_test("Health Check", False, f"Unexpected response: {data}")
                    return False
            else:
                self.log_test("Health Check", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Health Check", False, f"Connection error: {str(e)}")
            return False

    def test_prediction_valid_glucose_ecoli(self):
        """Test prediction with valid glucose + e-coli parameters"""
        payload = {
            "feedstockType": "glucose",
            "temperature": 37.0,
            "ph": 7.2,
            "microbialStrain": "e-coli",
            "fermentationTime": 72.0,
            "additionalParams": "Standard glucose fermentation conditions"
        }
        
        try:
            response = requests.post(f"{self.api_url}/predictions/", 
                                   json=payload, 
                                   headers={"Content-Type": "application/json"},
                                   timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['id', 'results', 'timestamp']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_test("Prediction - Glucose/E-coli", False, f"Missing fields: {missing_fields}")
                    return False
                
                # Validate results structure
                results = data['results']
                required_result_fields = ['yield', 'molecularWeight', 'viscosity', 'efficiency', 'quality', 'costEffectiveness', 'recommendations']
                missing_result_fields = [field for field in required_result_fields if field not in results]
                
                if missing_result_fields:
                    self.log_test("Prediction - Glucose/E-coli", False, f"Missing result fields: {missing_result_fields}")
                    return False
                
                # Validate yield values
                yield_data = results['yield']
                if not (20 <= yield_data['value'] <= 100):
                    self.log_test("Prediction - Glucose/E-coli", False, f"Yield out of realistic range: {yield_data['value']} g/L")
                    return False
                
                if not (0 <= yield_data['confidence'] <= 100):
                    self.log_test("Prediction - Glucose/E-coli", False, f"Confidence out of range: {yield_data['confidence']}%")
                    return False
                
                # Validate molecular weight
                mw_data = results['molecularWeight']
                if not (50 <= mw_data['value'] <= 500):
                    self.log_test("Prediction - Glucose/E-coli", False, f"Molecular weight out of range: {mw_data['value']} kDa")
                    return False
                
                # Validate viscosity
                visc_data = results['viscosity']
                if not (0.5 <= visc_data['value'] <= 10.0):
                    self.log_test("Prediction - Glucose/E-coli", False, f"Viscosity out of range: {visc_data['value']} Pa·s")
                    return False
                
                # Store prediction ID for later tests
                self.prediction_ids.append(data['id'])
                
                self.log_test("Prediction - Glucose/E-coli", True, 
                            f"Yield: {yield_data['value']} g/L, MW: {mw_data['value']} kDa, Confidence: {yield_data['confidence']}%")
                return True
                
            else:
                self.log_test("Prediction - Glucose/E-coli", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Prediction - Glucose/E-coli", False, f"Request error: {str(e)}")
            return False

    def test_prediction_cupriavidus_cellulose(self):
        """Test prediction with cupriavidus strain and cellulose feedstock"""
        payload = {
            "feedstockType": "cellulose",
            "temperature": 35.0,
            "ph": 7.0,
            "microbialStrain": "cupriavidus",
            "fermentationTime": 96.0,
            "feedstockComposition": "Microcrystalline cellulose with enzymatic pretreatment"
        }
        
        try:
            response = requests.post(f"{self.api_url}/predictions/", 
                                   json=payload, 
                                   headers={"Content-Type": "application/json"},
                                   timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                results = data['results']
                
                # Cupriavidus should give higher yields than e-coli
                yield_value = results['yield']['value']
                
                # Store prediction ID
                self.prediction_ids.append(data['id'])
                
                # Check for cupriavidus-specific recommendation
                recommendations = results['recommendations']
                has_cupriavidus_rec = any('Cupriavidus' in rec.get('title', '') for rec in recommendations)
                
                self.log_test("Prediction - Cupriavidus/Cellulose", True, 
                            f"Yield: {yield_value} g/L, Cupriavidus-specific rec: {has_cupriavidus_rec}")
                return True
                
            else:
                self.log_test("Prediction - Cupriavidus/Cellulose", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Prediction - Cupriavidus/Cellulose", False, f"Request error: {str(e)}")
            return False

    def test_prediction_validation_errors(self):
        """Test validation errors with invalid parameters"""
        test_cases = [
            {
                "name": "Invalid Temperature",
                "payload": {
                    "feedstockType": "glucose",
                    "temperature": 60.0,  # Too high
                    "ph": 7.0,
                    "microbialStrain": "e-coli"
                },
                "expected_status": 422
            },
            {
                "name": "Invalid pH",
                "payload": {
                    "feedstockType": "glucose",
                    "temperature": 37.0,
                    "ph": 10.0,  # Too high
                    "microbialStrain": "e-coli"
                },
                "expected_status": 422
            },
            {
                "name": "Invalid Feedstock",
                "payload": {
                    "feedstockType": "invalid_feedstock",
                    "temperature": 37.0,
                    "ph": 7.0,
                    "microbialStrain": "e-coli"
                },
                "expected_status": 422
            },
            {
                "name": "Invalid Strain",
                "payload": {
                    "feedstockType": "glucose",
                    "temperature": 37.0,
                    "ph": 7.0,
                    "microbialStrain": "invalid_strain"
                },
                "expected_status": 422
            }
        ]
        
        all_passed = True
        for test_case in test_cases:
            try:
                response = requests.post(f"{self.api_url}/predictions/", 
                                       json=test_case["payload"], 
                                       headers={"Content-Type": "application/json"},
                                       timeout=10)
                
                if response.status_code == test_case["expected_status"]:
                    self.log_test(f"Validation - {test_case['name']}", True, f"Correctly rejected with HTTP {response.status_code}")
                else:
                    self.log_test(f"Validation - {test_case['name']}", False, f"Expected {test_case['expected_status']}, got {response.status_code}")
                    all_passed = False
                    
            except Exception as e:
                self.log_test(f"Validation - {test_case['name']}", False, f"Request error: {str(e)}")
                all_passed = False
        
        return all_passed

    def test_missing_required_fields(self):
        """Test missing required fields"""
        test_cases = [
            {
                "name": "Missing Temperature",
                "payload": {
                    "feedstockType": "glucose",
                    "ph": 7.0,
                    "microbialStrain": "e-coli"
                }
            },
            {
                "name": "Missing pH",
                "payload": {
                    "feedstockType": "glucose",
                    "temperature": 37.0,
                    "microbialStrain": "e-coli"
                }
            },
            {
                "name": "Missing Feedstock",
                "payload": {
                    "temperature": 37.0,
                    "ph": 7.0,
                    "microbialStrain": "e-coli"
                }
            }
        ]
        
        all_passed = True
        for test_case in test_cases:
            try:
                response = requests.post(f"{self.api_url}/predictions/", 
                                       json=test_case["payload"], 
                                       headers={"Content-Type": "application/json"},
                                       timeout=10)
                
                if response.status_code == 422:
                    self.log_test(f"Missing Field - {test_case['name']}", True, f"Correctly rejected with HTTP 422")
                else:
                    self.log_test(f"Missing Field - {test_case['name']}", False, f"Expected 422, got {response.status_code}")
                    all_passed = False
                    
            except Exception as e:
                self.log_test(f"Missing Field - {test_case['name']}", False, f"Request error: {str(e)}")
                all_passed = False
        
        return all_passed

    def test_get_all_predictions(self):
        """Test retrieving all predictions"""
        try:
            response = requests.get(f"{self.api_url}/predictions/", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['predictions', 'total', 'limit', 'offset']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_test("Get All Predictions", False, f"Missing fields: {missing_fields}")
                    return False
                
                predictions = data['predictions']
                total = data['total']
                
                if len(predictions) > 0:
                    # Validate first prediction structure
                    first_pred = predictions[0]
                    pred_fields = ['id', 'results', 'timestamp', 'parameters']
                    missing_pred_fields = [field for field in pred_fields if field not in first_pred]
                    
                    if missing_pred_fields:
                        self.log_test("Get All Predictions", False, f"Missing prediction fields: {missing_pred_fields}")
                        return False
                
                self.log_test("Get All Predictions", True, f"Retrieved {len(predictions)} predictions, total: {total}")
                return True
                
            else:
                self.log_test("Get All Predictions", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Get All Predictions", False, f"Request error: {str(e)}")
            return False

    def test_get_prediction_by_id(self):
        """Test retrieving specific prediction by ID"""
        if not self.prediction_ids:
            self.log_test("Get Prediction by ID", False, "No prediction IDs available for testing")
            return False
        
        prediction_id = self.prediction_ids[0]
        
        try:
            response = requests.get(f"{self.api_url}/predictions/{prediction_id}", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['id', 'results', 'timestamp', 'parameters']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_test("Get Prediction by ID", False, f"Missing fields: {missing_fields}")
                    return False
                
                if data['id'] != prediction_id:
                    self.log_test("Get Prediction by ID", False, f"ID mismatch: expected {prediction_id}, got {data['id']}")
                    return False
                
                self.log_test("Get Prediction by ID", True, f"Successfully retrieved prediction {prediction_id}")
                return True
                
            elif response.status_code == 404:
                self.log_test("Get Prediction by ID", False, f"Prediction not found: {prediction_id}")
                return False
            else:
                self.log_test("Get Prediction by ID", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Get Prediction by ID", False, f"Request error: {str(e)}")
            return False

    def test_get_nonexistent_prediction(self):
        """Test retrieving non-existent prediction"""
        fake_id = "nonexistent-prediction-id"
        
        try:
            response = requests.get(f"{self.api_url}/predictions/{fake_id}", timeout=10)
            
            if response.status_code == 404:
                self.log_test("Get Non-existent Prediction", True, "Correctly returned 404 for non-existent prediction")
                return True
            else:
                self.log_test("Get Non-existent Prediction", False, f"Expected 404, got {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Get Non-existent Prediction", False, f"Request error: {str(e)}")
            return False

    def test_malformed_json(self):
        """Test malformed JSON request"""
        try:
            response = requests.post(f"{self.api_url}/predictions/", 
                                   data="invalid json", 
                                   headers={"Content-Type": "application/json"},
                                   timeout=10)
            
            if response.status_code == 422:
                self.log_test("Malformed JSON", True, "Correctly rejected malformed JSON")
                return True
            else:
                self.log_test("Malformed JSON", False, f"Expected 422, got {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Malformed JSON", False, f"Request error: {str(e)}")
            return False

    def test_pagination(self):
        """Test pagination functionality"""
        try:
            # Test with limit and offset
            response = requests.get(f"{self.api_url}/predictions/?limit=1&offset=0", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['limit'] == 1 and data['offset'] == 0:
                    self.log_test("Pagination", True, f"Pagination working: limit={data['limit']}, offset={data['offset']}")
                    return True
                else:
                    self.log_test("Pagination", False, f"Pagination parameters not respected: limit={data['limit']}, offset={data['offset']}")
                    return False
            else:
                self.log_test("Pagination", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Pagination", False, f"Request error: {str(e)}")
            return False

    def test_strain_performance_comparison(self):
        """Test that cupriavidus gives higher yields than other strains"""
        strains_to_test = ['e-coli', 'cupriavidus', 'bacillus']
        strain_yields = {}
        
        base_payload = {
            "feedstockType": "glucose",
            "temperature": 37.0,
            "ph": 7.0,
            "fermentationTime": 72.0
        }
        
        for strain in strains_to_test:
            payload = base_payload.copy()
            payload["microbialStrain"] = strain
            
            try:
                response = requests.post(f"{self.api_url}/predictions/", 
                                       json=payload, 
                                       headers={"Content-Type": "application/json"},
                                       timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    strain_yields[strain] = data['results']['yield']['value']
                else:
                    self.log_test("Strain Performance Comparison", False, f"Failed to get prediction for {strain}")
                    return False
                    
            except Exception as e:
                self.log_test("Strain Performance Comparison", False, f"Error testing {strain}: {str(e)}")
                return False
        
        # Cupriavidus should have the highest yield
        if strain_yields.get('cupriavidus', 0) > strain_yields.get('e-coli', 0):
            self.log_test("Strain Performance Comparison", True, 
                        f"Cupriavidus ({strain_yields['cupriavidus']:.1f}) > E-coli ({strain_yields['e-coli']:.1f}) g/L")
            return True
        else:
            self.log_test("Strain Performance Comparison", False, 
                        f"Cupriavidus ({strain_yields.get('cupriavidus', 0):.1f}) not higher than E-coli ({strain_yields.get('e-coli', 0):.1f})")
            return False

    def run_all_tests(self):
        """Run all test cases"""
        print("Starting BioPolyML Backend API Tests...")
        print("=" * 60)
        
        # Test sequence
        tests = [
            self.test_health_check,
            self.test_prediction_valid_glucose_ecoli,
            self.test_prediction_cupriavidus_cellulose,
            self.test_prediction_validation_errors,
            self.test_missing_required_fields,
            self.test_get_all_predictions,
            self.test_get_prediction_by_id,
            self.test_get_nonexistent_prediction,
            self.test_malformed_json,
            self.test_pagination,
            self.test_strain_performance_comparison
        ]
        
        passed = 0
        total = len(tests)
        
        for test in tests:
            try:
                if test():
                    passed += 1
            except Exception as e:
                print(f"❌ FAIL {test.__name__}: Unexpected error: {str(e)}")
        
        print("\n" + "=" * 60)
        print(f"TEST SUMMARY: {passed}/{total} tests passed")
        print("=" * 60)
        
        # Print detailed results
        print("\nDetailed Results:")
        for result in self.test_results:
            status = "✅" if result['success'] else "❌"
            print(f"{status} {result['test']}")
            if result['details']:
                print(f"    {result['details']}")
        
        return passed, total, self.test_results

if __name__ == "__main__":
    tester = BioPolyMLTester()
    passed, total, results = tester.run_all_tests()
    
    # Exit with appropriate code
    exit(0 if passed == total else 1)