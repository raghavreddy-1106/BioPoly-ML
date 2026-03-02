import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Textarea } from './ui/textarea';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Progress } from './ui/progress';
import { Badge } from './ui/badge';
import { useToast } from '../hooks/use-toast';
import { 
  FlaskConical, 
  Play, 
  TrendingUp, 
  Beaker, 
  Droplets,
  ThermometerSun,
  Activity,
  BarChart3
} from 'lucide-react';
import axios from 'axios';

const PredictionInterface = () => {
  const { toast } = useToast();
  const [isLoading, setIsLoading] = useState(false);
  const [predictionResults, setPredictionResults] = useState(null);
  const [formData, setFormData] = useState({
    feedstockType: '',
    feedstockComposition: '',
    temperature: '',
    ph: '',
    microbialStrain: '',
    fermentationTime: '',
    additionalParams: ''
  });

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handlePredict = async () => {
    // Validation
    if (!formData.feedstockType || !formData.temperature || !formData.ph || !formData.microbialStrain) {
      toast({
        title: "Missing Required Fields",
        description: "Please fill in all required fields before running prediction.",
        variant: "destructive"
      });
      return;
    }

    setIsLoading(true);
    
    try {
      const BACKEND_URL = 'http://localhost:8000';
      const response = await axios.post(`${BACKEND_URL}/api/predictions/`, formData);
      
      const results = response.data.results;
      setPredictionResults(results);
      
      toast({
        title: "Prediction Complete",
        description: "Your biopolymer optimization results are ready!",
      });
    } catch (error) {
      console.error('Prediction error:', error);

      let errorMessage = "Failed to generate prediction. Please try again.";
      const detail = error.response?.data?.detail;

      if (detail) {
        if (typeof detail === 'string') {
          errorMessage = detail;
        } else if (Array.isArray(detail)) {
          // FastAPI validation errors come as a list of objects with a msg field
          const messages = detail
            .map((d) => {
              if (typeof d === 'string') return d;
              if (d && typeof d === 'object' && d.msg) return d.msg;
              return JSON.stringify(d);
            })
            .join('; ');
          errorMessage = messages;
        } else if (typeof detail === 'object') {
          if (detail.msg) {
            errorMessage = detail.msg;
          } else {
            errorMessage = JSON.stringify(detail);
          }
        }
      }

      toast({
        title: "Prediction Failed",
        description: errorMessage,
        variant: "destructive"
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Biopolymer Production Predictor
          </h1>
          <p className="text-gray-600">
            Enter your production parameters to get optimized predictions for yield, molecular weight, and viscosity.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Form */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <FlaskConical className="h-5 w-5 text-emerald-600" />
                <span>Production Parameters</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="feedstockType">Feedstock Type *</Label>
                  <Select value={formData.feedstockType} onValueChange={(value) => handleInputChange('feedstockType', value)}>
                    <SelectTrigger data-testid="feedstock-select">
                      <SelectValue placeholder="Select feedstock" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="glucose">Glucose</SelectItem>
                      <SelectItem value="sucrose">Sucrose</SelectItem>
                      <SelectItem value="cellulose">Cellulose</SelectItem>
                      <SelectItem value="starch">Starch</SelectItem>
                      <SelectItem value="organic-waste">Organic Waste</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="microbialStrain">Microbial Strain *</Label>
                  <Select value={formData.microbialStrain} onValueChange={(value) => handleInputChange('microbialStrain', value)}>
                    <SelectTrigger data-testid="strain-select">
                      <SelectValue placeholder="Select strain" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="e-coli">E. coli</SelectItem>
                      <SelectItem value="bacillus">Bacillus spp.</SelectItem>
                      <SelectItem value="pseudomonas">Pseudomonas spp.</SelectItem>
                      <SelectItem value="cupriavidus">Cupriavidus necator</SelectItem>
                      <SelectItem value="lactobacillus">Lactobacillus spp.</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="temperature">Temperature (°C) *</Label>
                  <div className="relative">
                    <ThermometerSun className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
                    <Input
                      id="temperature"
                      type="number"
                      placeholder="25-45"
                      className="pl-10"
                      value={formData.temperature}
                      onChange={(e) => handleInputChange('temperature', e.target.value)}
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="ph">pH Level *</Label>
                  <div className="relative">
                    <Activity className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
                    <Input
                      id="ph"
                      type="number"
                      step="0.1"
                      placeholder="6.0-8.0"
                      className="pl-10"
                      value={formData.ph}
                      onChange={(e) => handleInputChange('ph', e.target.value)}
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="fermentationTime">Time (hours)</Label>
                  <Input
                    id="fermentationTime"
                    type="number"
                    placeholder="24-168"
                    value={formData.fermentationTime}
                    onChange={(e) => handleInputChange('fermentationTime', e.target.value)}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="feedstockComposition">Feedstock Composition (g/L)</Label>
                <Input
                  id="feedstockComposition"
                  placeholder="e.g., 20 g/L glucose, 5 g/L yeast extract"
                  value={formData.feedstockComposition}
                  onChange={(e) => handleInputChange('feedstockComposition', e.target.value)}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="additionalParams">Additional Parameters</Label>
                <Textarea
                  id="additionalParams"
                  placeholder="Enter any additional process conditions or notes..."
                  rows={3}
                  value={formData.additionalParams}
                  onChange={(e) => handleInputChange('additionalParams', e.target.value)}
                />
              </div>

              <Button 
                onClick={handlePredict} 
                disabled={isLoading}
                className="w-full bg-emerald-600 hover:bg-emerald-700"
                size="lg"
              >
                {isLoading ? (
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Running Prediction...</span>
                  </div>
                ) : (
                  <div className="flex items-center space-x-2">
                    <Play className="h-4 w-4" />
                    <span>Run Prediction</span>
                  </div>
                )}
              </Button>
            </CardContent>
          </Card>

          {/* Results Panel */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <BarChart3 className="h-5 w-5 text-blue-600" />
                <span>Prediction Results</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {isLoading && (
                <div className="space-y-4">
                  <div className="text-center text-gray-600">
                    <div className="w-16 h-16 border-4 border-emerald-200 border-t-emerald-600 rounded-full animate-spin mx-auto mb-4"></div>
                    Analyzing parameters and generating predictions...
                  </div>
                  <Progress value={33} className="w-full" />
                </div>
              )}

              {!isLoading && !predictionResults && (
                <div className="text-center py-12 text-gray-500">
                  <FlaskConical className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                  <p>Enter parameters and run prediction to see results</p>
                </div>
              )}

              {predictionResults && (
                <Tabs defaultValue="overview" className="w-full">
                  <TabsList className="grid w-full grid-cols-3">
                    <TabsTrigger value="overview">Overview</TabsTrigger>
                    <TabsTrigger value="detailed">Detailed</TabsTrigger>
                    <TabsTrigger value="optimization">Tips</TabsTrigger>
                  </TabsList>

                  <TabsContent value="overview" className="space-y-4">
                    <div className="grid grid-cols-1 gap-4">
                      <div className="bg-gradient-to-r from-emerald-50 to-emerald-100 p-4 rounded-lg border border-emerald-200">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <TrendingUp className="h-5 w-5 text-emerald-600" />
                            <span className="font-medium text-emerald-900">Predicted Yield</span>
                          </div>
                          <Badge variant="secondary" className="bg-emerald-200 text-emerald-800">
                            {predictionResults.yield.value} g/L
                          </Badge>
                        </div>
                        <p className="text-sm text-emerald-700 mt-2">
                          Confidence: {predictionResults.yield.confidence}%
                        </p>
                      </div>

                      <div className="bg-gradient-to-r from-blue-50 to-blue-100 p-4 rounded-lg border border-blue-200">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <Beaker className="h-5 w-5 text-blue-600" />
                            <span className="font-medium text-blue-900">Molecular Weight</span>
                          </div>
                          <Badge variant="secondary" className="bg-blue-200 text-blue-800">
                            {predictionResults.molecularWeight.value} kDa
                          </Badge>
                        </div>
                        <p className="text-sm text-blue-700 mt-2">
                          Range: {predictionResults.molecularWeight.range}
                        </p>
                      </div>

                      <div className="bg-gradient-to-r from-purple-50 to-purple-100 p-4 rounded-lg border border-purple-200">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <Droplets className="h-5 w-5 text-purple-600" />
                            <span className="font-medium text-purple-900">Viscosity</span>
                          </div>
                          <Badge variant="secondary" className="bg-purple-200 text-purple-800">
                            {predictionResults.viscosity.value} Pa·s
                          </Badge>
                        </div>
                        <p className="text-sm text-purple-700 mt-2">
                          Temperature: {formData.temperature}°C
                        </p>
                      </div>
                    </div>
                  </TabsContent>

                  <TabsContent value="detailed" className="space-y-4">
                    <div className="space-y-3">
                      <div className="border rounded-lg p-4">
                        <h4 className="font-medium mb-2">Production Efficiency</h4>
                        <Progress value={predictionResults.efficiency} className="mb-2" />
                        <p className="text-sm text-gray-600">{predictionResults.efficiency}% efficiency score</p>
                      </div>
                      
                      <div className="border rounded-lg p-4">
                        <h4 className="font-medium mb-2">Quality Score</h4>
                        <Progress value={predictionResults.quality} className="mb-2" />
                        <p className="text-sm text-gray-600">{predictionResults.quality}% quality rating</p>
                      </div>

                      <div className="border rounded-lg p-4">
                        <h4 className="font-medium mb-2">Cost Effectiveness</h4>
                        <Progress value={predictionResults.costEffectiveness} className="mb-2" />
                        <p className="text-sm text-gray-600">{predictionResults.costEffectiveness}% cost optimization</p>
                      </div>
                    </div>
                  </TabsContent>

                  <TabsContent value="optimization" className="space-y-4">
                    <div className="space-y-3">
                      {predictionResults.recommendations.map((rec, index) => (
                        <div key={index} className="border rounded-lg p-4 bg-yellow-50 border-yellow-200">
                          <h4 className="font-medium text-yellow-900 mb-1">{rec.title}</h4>
                          <p className="text-sm text-yellow-800">{rec.description}</p>
                        </div>
                      ))}
                    </div>
                  </TabsContent>
                </Tabs>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default PredictionInterface;