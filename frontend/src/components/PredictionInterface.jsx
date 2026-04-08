import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from './ui/card';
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
  BarChart3,
  Dna,
  Leaf,
  Settings2,
  AlertCircle,
  Download
} from 'lucide-react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';

import mapData from '../data/microbialMapData.json';

const PredictionInterface = () => {
  const { toast } = useToast();
  const [predictionResults, setPredictionResults] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  
  // Phase 4 Tools
  const [inputMode, setInputMode] = useState('single'); // single, batch
  const [batchFile, setBatchFile] = useState(null);
  const [batchResults, setBatchResults] = useState(null);

  // Load history on mount
  useEffect(() => {
    const saved = localStorage.getItem('biopoly_history');
    if (saved) {
      try {
        setHistory(JSON.parse(saved));
      } catch (e) {
        console.error('Failed to parse history');
      }
    }
  }, []);

  // Save to history helper
  const saveToHistory = (prediction, params) => {
    const newEntry = {
      id: prediction.id || Date.now().toString(),
      date: new Date().toLocaleString(),
      params: { ...params },
      results: {
        yield: prediction.yield?.value || 0,
        efficiency: prediction.efficiency || 0
      }
    };
    
    setHistory(prev => {
      // Don't save duplicates if exact same params back-to-back
      if (prev.length > 0 && JSON.stringify(prev[0].params) === JSON.stringify(params)) {
        return prev;
      }
      const updated = [newEntry, ...prev].slice(0, 10); // Keep top 10
      localStorage.setItem('biopoly_history', JSON.stringify(updated));
      return updated;
    });
  };

  const handleExportPDF = async () => {
    const reportElement = document.getElementById('prediction-report-card');
    if (!reportElement) return;

    toast({
      title: "Generating Report",
      description: "Please wait while we generate your PDF...",
    });

    try {
      const canvas = await html2canvas(reportElement, { scale: 1.5, useCORS: true });
      const imgData = canvas.toDataURL('image/png');
      
      const pdf = new jsPDF('p', 'mm', 'a4');
      const pdfWidth = pdf.internal.pageSize.getWidth();
      const pdfHeight = (canvas.height * pdfWidth) / canvas.width;
      
      pdf.addImage(imgData, 'PNG', 0, 0, pdfWidth, pdfHeight);
      pdf.save(`BioPoly_Report_${formData.microbialStrain}_${Date.now()}.pdf`);
      
      toast({
        title: "Success",
        description: "PDF report downloaded successfully.",
      });
    } catch (err) {
      console.error('PDF export failed:', err);
      toast({
        title: "Export Failed",
        description: "There was an error generating the PDF.",
        variant: "destructive"
      });
    }
  };

  const [formData, setFormData] = useState({
    feedstockType: '',
    feedstockComposition: '',
    temperature: '',
    ph: '',
    microbialStrain: '',
    fermentationTime: '',
    additionalParams: ''
  });

  // Helper mapping function for mapped biopolymer type
  const getPredictedBiopolymer = (strainConfig) => {
    if (!strainConfig) return 'Unknown PHA/PHB';
    const strainMap = {
      'e-coli': 'E. coli',
      'bacillus': 'Bacillus spp.',
      'pseudomonas': 'Pseudomonas spp.',
      'cupriavidus': 'Cupriavidus necator',
      'lactobacillus': 'Lactobacillus spp.'
    };
    const targetStrainName = strainMap[strainConfig] || strainConfig;
    const mapped = mapData.find(m => m.strain && m.strain.toLowerCase() === targetStrainName.toLowerCase());
    return mapped ? mapped.biopolymer : 'Unknown PHA/PHB';
  };

  // Generate S-curve time-series data for the growth chart
  const generateChartData = (prediction) => {
    if (!prediction) return [];

    const targetTime = parseFloat(formData.fermentationTime) || 48;
    const targetYield = prediction.yield.value;

    const data = [];
    const points = 10;
    const timeStep = targetTime / points;

    for (let i = 0; i <= points; i++) {
      const t = i * timeStep;
      const k = 0.15; // steepness
      const t0 = targetTime * 0.45; // midpoint

      let currentYield = 0;
      if (t > 0) {
        currentYield = targetYield / (1 + Math.exp(-k * (t - t0)));
      }

      data.push({
        time: Math.round(t),
        Yield: parseFloat(currentYield.toFixed(1))
      });
    }
    return data;
  };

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
      saveToHistory(results, formData);
      
      toast({
        title: "Prediction Complete",
        description: "Your biopolymer optimization results are ready!",
      });
    } catch (err) {
      console.error('Prediction error:', err);

      let errorMessage = "Failed to generate prediction. Please try again.";
      const detail = err.response?.data?.detail;

      if (detail) {
        if (typeof detail === 'string') {
          errorMessage = detail;
        } else if (Array.isArray(detail)) {
          errorMessage = detail.map(err => `${err.loc.join('.')}: ${err.msg}`).join(', ');
        } else if (typeof detail === 'object' && detail.msg) {
          errorMessage = detail.msg;
        }
      }

      setError(errorMessage);
      toast({
        title: "Prediction Failed",
        description: errorMessage,
        variant: "destructive"
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleBatchPredict = async () => {
    if (!batchFile) return;
    setIsLoading(true);
    
    const bdata = new FormData();
    bdata.append('file', batchFile);
    
    try {
      const BACKEND_URL = 'http://localhost:8000';
      const response = await axios.post(`${BACKEND_URL}/api/predictions/batch`, bdata);
      setBatchResults(response.data.top_results);
      toast({ title: "Batch Complete", description: `Processed ${response.data.total_processed} configurations.` });
    } catch (err) {
      toast({ title: "Batch Error", description: "Could not process CSV file.", variant: "destructive" });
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
                      placeholder="e.g. 37"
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
                      placeholder="e.g. 7.0"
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
                    placeholder="e.g. 48"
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
                  <span className="flex items-center gap-2">
                    <Activity className="h-4 w-4 animate-spin" /> Analyzing...
                  </span>
                ) : (
                  <span className="flex items-center gap-2">
                    <Play className="h-4 w-4" /> Run Prediction Model
                  </span>
                )}
              </Button>
                  

                  
              {history.length > 0 && inputMode === 'single' && (
                <div className="mt-8 border-t pt-6">
                  <h4 className="text-sm font-semibold text-gray-500 mb-4 flex items-center justify-between">
                    Recent Predictions
                    <Button variant="ghost" size="sm" onClick={() => { setHistory([]); localStorage.removeItem('biopoly_history'); }} className="h-6 text-xs text-red-500 hover:bg-red-50 hover:text-red-600 px-2">Clear</Button>
                  </h4>
                  <div className="space-y-3">
                    {history.map(item => (
                      <div key={item.id} 
                           className="text-xs p-3 border rounded-md hover:bg-slate-50 cursor-pointer transition-colors shadow-sm bg-white"
                           onClick={() => { setFormData(item.params); toast({ title: "Parameters Loaded", description: "Loaded inputs from history" }); }}
                      >
                        <div className="flex justify-between font-medium mb-1">
                          <span className="text-indigo-700 font-mono">{item.params.microbialStrain}</span>
                          <span className="text-emerald-600 font-bold bg-emerald-50 px-1.5 rounded">{item.results.yield} g/L</span>
                        </div>
                        <div className="text-gray-500 flex justify-between mt-1.5 items-center">
                          <span className="truncate pr-2">{item.params.feedstockType} • {item.params.temperature}°C</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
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
                <>
                  {(predictionResults.yield.value <= 1 || predictionResults.efficiency === 0) && (
                    <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start space-x-3">
                      <div className="flex-shrink-0 mt-0.5">
                        <Activity className="h-5 w-5 text-red-500" />
                      </div>
                      <div>
                        <h4 className="text-sm font-semibold text-red-800">Lethal Environment Detected</h4>
                        <p className="text-sm text-red-700 mt-1">
                          The parameters provided are fatal or severely detrimental to the microbial strain, resulting in near-zero production. 
                          <span className="block mt-2 font-medium">Optimal Ranges for Growth:</span>
                          <ul className="list-disc list-inside mt-1 ml-1 text-red-800/80">
                            <li>Temperature: 30°C - 40°C</li>
                            <li>pH Level: 6.5 - 7.5</li>
                            <li>Fermentation Time: 48h - 96h</li>
                          </ul>
                        </p>
                      </div>
                    </div>
                  )}

                  <Tabs defaultValue="overview" className="w-full">
                    <TabsList className="grid w-full grid-cols-7 h-auto">
                      <TabsTrigger value="overview">Overview</TabsTrigger>
                      <TabsTrigger value="detailed">Details</TabsTrigger>
                      <TabsTrigger value="impact">Impact</TabsTrigger>
                      <TabsTrigger value="models">Models</TabsTrigger>
                      <TabsTrigger value="metrics">Metrics</TabsTrigger>
                      <TabsTrigger value="optimization">Tips</TabsTrigger>
                      <TabsTrigger value="classification">Classification</TabsTrigger>
                    </TabsList>

                  <TabsContent value="overview" className="space-y-4">
                    <div className="grid grid-cols-1 gap-4">
                      <div className="bg-gradient-to-r from-teal-50 to-teal-100 p-4 rounded-lg border border-teal-200">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <Dna className="h-5 w-5 text-teal-600" />
                            <span className="font-medium text-teal-900">Expected Biopolymer Type</span>
                          </div>
                          <Badge variant="secondary" className="bg-teal-200 text-teal-800 text-sm font-semibold px-3 py-1">
                            {getPredictedBiopolymer(formData.microbialStrain)}
                          </Badge>
                        </div>
                        <p className="text-sm text-teal-700 mt-2">
                          Based on mapped strain parameters
                        </p>
                      </div>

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
                    
                    <div className="h-64 mt-6 mb-10 w-full pr-4">
                      <h4 className="font-semibold text-gray-700 mb-6 text-center text-sm">Simulated Yield Growth Curve</h4>
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={generateChartData(predictionResults)}>
                          <CartesianGrid strokeDasharray="3 3" vertical={false} opacity={0.5} />
                          <XAxis dataKey="time" label={{ value: 'Time (Hours)', position: 'insideBottomRight', offset: -10 }} fontSize={12} tickMargin={10} />
                          <YAxis label={{ value: 'Yield (g/L)', angle: -90, position: 'insideLeft', offset: -5 }} fontSize={12} />
                          <Tooltip 
                            contentStyle={{ borderRadius: '8px', border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} 
                            itemStyle={{ color: '#10b981', fontWeight: 600 }}
                          />
                          <Line type="monotone" dataKey="Yield" stroke="#10b981" strokeWidth={3} dot={{ r: 4, fill: '#10b981' }} activeDot={{ r: 8, strokeWidth: 0 }} />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>

                    <div className="space-y-3 px-2">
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


                    </div>
                  </TabsContent>

                  <TabsContent value="impact" className="space-y-4">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-2">

                      {inputMode === 'batch' && batchResults && (
            <Card className="md:col-span-8 border-indigo-100 shadow-md bg-white">
              <CardHeader className="bg-indigo-50/50 border-b border-indigo-100 pb-4">
                <CardTitle className="text-xl">Batch Simulation Results</CardTitle>
                <CardDescription>Top configurations calculated from your CSV</CardDescription>
              </CardHeader>
              <CardContent className="p-0">
                <div className="overflow-x-auto">
                  <table className="w-full text-sm text-left">
                    <thead className="bg-slate-50 text-slate-600 font-medium border-b">
                      <tr>
                        <th className="px-4 py-3">Strain</th>
                        <th className="px-4 py-3">Substrate</th>
                        <th className="px-4 py-3">Temp.</th>
                        <th className="px-4 py-3">Yield</th>

                        <th className="px-4 py-3">Eco-Score</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {batchResults.map((res, i) => (
                        <tr key={i} className="hover:bg-slate-50">
                          <td className="px-4 py-3 font-medium text-indigo-700">{res.params.microbialStrain}</td>
                          <td className="px-4 py-3">{res.params.feedstockType}</td>
                          <td className="px-4 py-3">{res.params.temperature}°C</td>
                          <td className="px-4 py-3 font-bold text-emerald-600">{res.yield} g/L</td>

                          <td className="px-4 py-3">{res.ecoScore || 0}/100</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          )}

          {inputMode !== 'batch' && predictionResults && (
            <>
                      <div className="border rounded-xl p-5 bg-gradient-to-br from-lime-50 to-green-50 border-lime-200 shadow-sm relative overflow-hidden">
                        <div className="absolute -right-4 -top-4 w-24 h-24 bg-lime-200/50 rounded-full blur-2xl"></div>
                        <h4 className="font-semibold text-lime-900 mb-2 flex items-center gap-2">
                          <Leaf className="h-4 w-4" /> Eco-Score
                        </h4>
                        <Progress value={predictionResults.ecoScore} className="mb-2 h-2.5 bg-lime-200/50" />
                        <div className="flex justify-between items-end mt-2">
                          <p className="text-sm font-medium text-lime-800/80">Sustainability Rating: <span className="text-lime-900 font-bold">{predictionResults.ecoScore}/100</span></p>
                        </div>
                        <div className="mt-3 bg-white/60 rounded-md p-2 border border-lime-100/50">
                          <p className="text-xs text-lime-800 flex justify-between">
                            <span>Carbon Saved (vs Fossil Pl):</span> 
                            <span className="font-bold text-lime-900">{predictionResults.carbonSaved} kg CO₂</span>
                          </p>
                        </div>
                      </div>

                      <div className="border rounded-xl p-5 bg-gradient-to-br from-indigo-50 to-blue-50 border-indigo-100 shadow-sm relative overflow-hidden">
                        <div className="absolute -right-4 -top-4 w-24 h-24 bg-indigo-200/50 rounded-full blur-2xl"></div>
                        <h4 className="font-semibold text-indigo-900 mb-2 flex items-center gap-2">
                          <Activity className="h-4 w-4" /> Final Yield
                        </h4>
                        <div className="flex items-baseline gap-2">
                          <div className="text-4xl font-black text-indigo-700 font-mono tracking-tighter">
                            {predictionResults.yield.value}
                          </div>
                          <span className="text-indigo-600 font-bold">{predictionResults.yield.unit}</span>
                        </div>
                        <div className="mt-3 bg-white/60 rounded-md p-2 border border-indigo-100/50">
                          <p className="text-xs text-indigo-800 flex justify-between">
                            <span className="opacity-80">Predicted Biopolymer:</span> 
                            <span className="font-bold">{getPredictedBiopolymer(formData.microbialStrain)}</span>
                          </p>
                        </div>
                      </div>
            </>
          )}
                    </div>
                  </TabsContent>

                  <TabsContent value="models" className="space-y-4">
                    <div className="overflow-x-auto border rounded-xl bg-white shadow-sm mt-4">
                      <div className="bg-slate-50 p-3 border-b text-sm font-semibold text-slate-700">Model Comparison Table</div>
                      <table className="w-full text-sm text-left">
                        <thead className="bg-slate-50 border-b text-slate-600">
                          <tr>
                            <th className="px-4 py-3 font-medium">Metric</th>
                            <th className="px-4 py-3 font-medium text-emerald-700">Ensemble (Avg)</th>
                            <th className="px-4 py-3 font-medium">Gradient Boosting</th>
                            <th className="px-4 py-3 font-medium">Random Forest</th>
                            <th className="px-4 py-3 font-medium">LightGBM</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y text-slate-700">
                          {['yield', 'molecularWeight', 'viscosity', 'efficiency', 'quality'].map(metric => (
                            <tr key={metric} className="hover:bg-slate-50">
                              <td className="px-4 py-3 font-medium capitalize">{metric.replace(/([A-Z])/g, ' $1').trim()}</td>
                              <td className="px-4 py-3 font-bold text-emerald-600">{predictionResults[metric]?.value || predictionResults[metric] || 'N/A'}</td>
                              <td className="px-4 py-3">{predictionResults.model_comparison?.gradient_boosting?.[metric]?.toFixed(2) || 'N/A'}</td>
                              <td className="px-4 py-3">{predictionResults.model_comparison?.random_forest?.[metric]?.toFixed(2) || 'N/A'}</td>
                              <td className="px-4 py-3">{predictionResults.model_comparison?.lightgbm?.[metric]?.toFixed(2) || 'N/A'}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </TabsContent>

                  <TabsContent value="metrics" className="space-y-4">
                    <div className="overflow-x-auto border rounded-xl bg-white shadow-sm mt-4">
                      <div className="bg-slate-50 p-3 border-b text-sm font-semibold text-slate-700">ML Evaluation Matrix (Test Set)</div>
                      <table className="w-full text-sm text-left">
                        <thead className="bg-slate-50 border-b text-slate-600">
                          <tr>
                            <th className="px-4 py-3 font-medium">Algorithm</th>
                            <th className="px-4 py-3 font-medium">R² Score</th>
                            <th className="px-4 py-3 font-medium">RMSE (Error)</th>
                            <th className="px-4 py-3 font-medium">MAE</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y text-slate-700">
                          {['gradient_boosting', 'random_forest', 'lightgbm'].map(algo => (
                            <tr key={algo} className="hover:bg-slate-50">
                              <td className="px-4 py-3 font-medium capitalize">{algo.replace('_', ' ')}</td>
                              <td className="px-4 py-3">{predictionResults.evaluationMatrix?.[algo]?.yield?.test_r2?.toFixed(4) || 'N/A'}</td>
                              <td className="px-4 py-3">{predictionResults.evaluationMatrix?.[algo]?.yield?.test_rmse?.toFixed(4) || 'N/A'}</td>
                              <td className="px-4 py-3">{predictionResults.evaluationMatrix?.[algo]?.yield?.test_mae?.toFixed(4) || 'N/A'}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    <p className="text-xs text-gray-500 mt-2 px-2">* Metrics shown are calculated for the Yield prediction target to evaluate base algorithm accuracy.</p>


                  </TabsContent>

                  <TabsContent value="optimization" className="space-y-4">
                    <div className="space-y-3">
                      {predictionResults.recommendations?.map((rec, index) => (
                        <div key={index} className="border rounded-lg p-4 bg-yellow-50 border-yellow-200">
                          <h4 className="font-medium text-yellow-900 mb-1">{rec.title}</h4>
                          <p className="text-sm text-yellow-800">{rec.description}</p>
                        </div>
                      ))}
                    </div>
                  </TabsContent>

                  <TabsContent value="classification" className="space-y-4">
                    {(() => {
                      // Dynamically determine best model by F1 score
                      const algos = ['random_forest', 'gradient_boosting', 'lightgbm'];
                      const algoLabels = { random_forest: 'Random Forest', gradient_boosting: 'Gradient Boosting', lightgbm: 'LightGBM' };
                      let bestAlgo = null;
                      let bestF1 = -1;
                      algos.forEach(algo => {
                        const f1 = predictionResults.evaluationMatrix?.[algo]?.efficiency?.classification?.f1 ?? -1;
                        if (f1 > bestF1) { bestF1 = f1; bestAlgo = algo; }
                      });

                      return (
                        <>
                          {/* Best model banner */}
                          {bestAlgo && (
                            <div className="bg-emerald-50 border border-emerald-200 p-4 rounded-lg mb-4">
                              <h4 className="font-semibold text-emerald-900 mb-1 flex items-center space-x-2">
                                <BarChart3 className="h-4 w-4" />
                                <span>Best Classifier: {algoLabels[bestAlgo]}</span>
                              </h4>
                              <p className="text-sm text-emerald-800">
                                Based on actual weighted F1-score across Efficiency classes (Low / Medium / High),{' '}
                                <strong>{algoLabels[bestAlgo]}</strong> achieved the highest classification performance
                                with an F1 of <strong>{(bestF1 * 100).toFixed(1)}%</strong>.
                              </p>
                            </div>
                          )}

                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {/* Score comparison */}
                            <div className="border rounded-xl bg-white shadow-sm p-4">
                              <h4 className="font-semibold text-gray-700 mb-4 border-b pb-2">Classification Score Comparison</h4>
                              <div className="space-y-4">
                                {algos.map(algo => {
                                  const data = predictionResults.evaluationMatrix?.[algo]?.efficiency?.classification;
                                  if (!data) return (
                                    <div key={algo} className="p-2 text-xs text-gray-400 italic">
                                      {algoLabels[algo]}: no data yet — retrain models
                                    </div>
                                  );
                                  const isBest = algo === bestAlgo;
                                  return (
                                    <div key={algo} className={isBest ? 'bg-emerald-50/70 p-2 rounded -mx-2 border border-emerald-100' : 'p-2'}>
                                      <div className="flex justify-between items-end mb-1">
                                        <span className={`text-sm font-medium ${isBest ? 'text-emerald-700 font-bold' : 'text-gray-600'}`}>
                                          {algoLabels[algo]}{isBest && ' ★'}
                                        </span>
                                        <span className={`text-xs ${isBest ? 'font-bold text-emerald-600' : 'text-gray-500'}`}>
                                          Acc: {(data.accuracy * 100).toFixed(1)}%
                                        </span>
                                      </div>
                                      <Progress value={data.accuracy * 100} className={`mb-1 h-2 ${isBest ? '[&>div]:bg-emerald-500' : ''}`} />
                                      <div className="flex justify-between text-xs text-gray-500">
                                        <span>F1: {(data.f1 * 100).toFixed(1)}%</span>
                                        <span>Precision: {(data.precision * 100).toFixed(1)}%</span>
                                      </div>
                                    </div>
                                  );
                                })}
                              </div>
                            </div>

                            {/* Confusion Matrix for best model */}
                            <div className="border rounded-xl bg-white shadow-sm p-4">
                              <h4 className="font-semibold text-gray-700 mb-4 border-b pb-2">
                                Confusion Matrix {bestAlgo ? `(${algoLabels[bestAlgo]})` : ''}
                              </h4>
                              {bestAlgo && predictionResults.evaluationMatrix?.[bestAlgo]?.efficiency?.classification?.confusion_matrix ? (
                                <div className="relative">
                                  <div className="absolute -left-4 top-1/2 -translate-y-1/2 -rotate-90 text-xs font-medium text-gray-500 whitespace-nowrap">Actual Classes</div>
                                  <div className="flex flex-col ml-4">
                                    <div className="grid grid-cols-4 gap-1 text-center mb-1 text-xs font-semibold text-emerald-800">
                                      <div></div>
                                      <div>Low</div>
                                      <div>Medium</div>
                                      <div>High</div>
                                    </div>
                                    {predictionResults.evaluationMatrix[bestAlgo].efficiency.classification.confusion_matrix.map((row, i) => {
                                      const labels = ["Low", "Medium", "High"];
                                      return (
                                        <div key={i} className="grid grid-cols-4 gap-1 text-center font-medium my-0.5">
                                          <div className="flex items-center justify-end pr-2 text-xs font-semibold text-emerald-800">{labels[i]}</div>
                                          {row.map((val, j) => {
                                            const isCorrect = i === j;
                                            const bgClass = isCorrect ? 'bg-emerald-500' : (val > 0 ? 'bg-emerald-100' : 'bg-slate-50');
                                            const textClass = isCorrect ? 'text-white font-bold' : (val > 0 ? 'text-emerald-900' : 'text-slate-300');
                                            return (
                                              <div key={j} className={`rounded p-2 text-sm flex items-center justify-center ${bgClass} ${textClass}`}>
                                                {val}
                                              </div>
                                            );
                                          })}
                                        </div>
                                      );
                                    })}
                                    <div className="text-center text-xs font-medium text-gray-500 mt-2">Predicted Classes</div>
                                  </div>
                                </div>
                              ) : (
                                <div className="text-sm text-gray-400 italic p-4 text-center">
                                  Matrix data not yet available. Please retrain models using the retrain endpoint.
                                </div>
                              )}
                            </div>
                          </div>
                        </>
                      );
                    })()}
                  </TabsContent>
                </Tabs>
                </>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default PredictionInterface;