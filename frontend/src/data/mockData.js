// Mock data for biopolymer predictions
export const mockPredictionData = {
  generatePrediction: (formData) => {
    // Simulate ML prediction based on input parameters
    const { feedstockType, temperature, ph, microbialStrain, fermentationTime } = formData;
    
    // Base values for different feedstock types
    const feedstockFactors = {
      'glucose': { yieldFactor: 1.2, mwFactor: 1.1, viscFactor: 1.0 },
      'sucrose': { yieldFactor: 1.1, mwFactor: 1.0, viscFactor: 0.95 },
      'cellulose': { yieldFactor: 0.9, mwFactor: 1.3, viscFactor: 1.2 },
      'starch': { yieldFactor: 1.0, mwFactor: 1.05, viscFactor: 1.1 },
      'organic-waste': { yieldFactor: 0.8, mwFactor: 0.9, viscFactor: 0.85 }
    };

    // Microbial strain effects
    const strainFactors = {
      'e-coli': { yieldBoost: 1.15, mwMod: 1.0, viscMod: 1.0 },
      'bacillus': { yieldBoost: 1.1, mwMod: 1.2, viscMod: 1.1 },
      'pseudomonas': { yieldBoost: 1.0, mwMod: 1.1, viscMod: 0.95 },
      'cupriavidus': { yieldBoost: 1.25, mwMod: 1.3, viscMod: 1.15 },
      'lactobacillus': { yieldBoost: 0.9, mwMod: 0.85, viscMod: 0.9 }
    };

    const feedFactor = feedstockFactors[feedstockType] || feedstockFactors['glucose'];
    const strainFactor = strainFactors[microbialStrain] || strainFactors['e-coli'];

    // Temperature and pH effects (optimal ranges)
    const tempEffect = Math.max(0.7, 1 - Math.abs(37 - parseFloat(temperature)) * 0.02);
    const phEffect = Math.max(0.8, 1 - Math.abs(7.0 - parseFloat(ph)) * 0.1);
    
    // Time effect (diminishing returns after 72 hours)
    const timeHours = parseFloat(fermentationTime) || 48;
    const timeEffect = Math.min(1.2, 0.8 + (timeHours / 120));

    // Calculate predictions
    const baseYield = 45; // g/L
    const baseMW = 150; // kDa
    const baseVisc = 2.5; // Pa·s

    const predictedYield = (baseYield * feedFactor.yieldFactor * strainFactor.yieldBoost * tempEffect * phEffect * timeEffect).toFixed(1);
    const predictedMW = (baseMW * feedFactor.mwFactor * strainFactor.mwMod * tempEffect).toFixed(0);
    const predictedVisc = (baseVisc * feedFactor.viscFactor * strainFactor.viscMod * phEffect).toFixed(2);

    // Calculate confidence based on parameter completeness and optimality
    const confidence = Math.round(85 + (tempEffect * 10) + (phEffect * 5));
    
    // Generate recommendations
    const recommendations = [];
    
    if (parseFloat(temperature) < 30) {
      recommendations.push({
        title: "Temperature Optimization",
        description: "Consider increasing temperature to 35-40°C for better microbial activity and yield."
      });
    }
    
    if (parseFloat(ph) < 6.5 || parseFloat(ph) > 7.5) {
      recommendations.push({
        title: "pH Adjustment",
        description: "Optimal pH range is 6.8-7.2 for most biopolymer-producing strains."
      });
    }
    
    if (!fermentationTime || parseFloat(fermentationTime) < 48) {
      recommendations.push({
        title: "Fermentation Time",
        description: "Extend fermentation to 48-72 hours for maximum yield potential."
      });
    }

    if (recommendations.length === 0) {
      recommendations.push({
        title: "Excellent Parameters",
        description: "Your parameters are well-optimized. Consider testing scale-up conditions."
      });
    }

    return {
      yield: {
        value: predictedYield,
        confidence: confidence,
        unit: 'g/L'
      },
      molecularWeight: {
        value: predictedMW,
        range: `${Math.round(predictedMW * 0.85)}-${Math.round(predictedMW * 1.15)} kDa`,
        unit: 'kDa'
      },
      viscosity: {
        value: predictedVisc,
        temperature: temperature,
        unit: 'Pa·s'
      },
      efficiency: Math.round(75 + (tempEffect * 15) + (phEffect * 10)),
      quality: Math.round(80 + (strainFactor.yieldBoost - 1) * 20 + (tempEffect * 10)),
      costEffectiveness: Math.round(70 + (feedFactor.yieldFactor * 15) + (timeEffect * 10)),
      recommendations: recommendations,
      timestamp: new Date().toISOString(),
      parameters: {
        feedstockType,
        temperature,
        ph,
        microbialStrain,
        fermentationTime
      }
    };
  },

  // Sample historical data for charts/graphs (for future use)
  historicalData: [
    { date: '2024-01-01', yield: 42.5, mw: 145, viscosity: 2.3 },
    { date: '2024-01-15', yield: 48.2, mw: 152, viscosity: 2.7 },
    { date: '2024-02-01', yield: 51.1, mw: 148, viscosity: 2.5 },
    { date: '2024-02-15', yield: 46.8, mw: 156, viscosity: 2.8 },
    { date: '2024-03-01', yield: 53.4, mw: 159, viscosity: 3.1 }
  ]
};