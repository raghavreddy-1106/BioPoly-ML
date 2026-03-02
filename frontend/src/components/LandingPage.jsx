import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { 
  FlaskConical, 
  TrendingUp, 
  Zap, 
  Shield, 
  ArrowRight,
  Beaker,
  BarChart3,
  Target
} from 'lucide-react';

const LandingPage = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-white">
      {/* Hero Section */}
      <section className="pt-20 pb-32 relative overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative">
          <div className="text-center max-w-4xl mx-auto">
            <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6 leading-tight">
              Predictive Optimization for
              <span className="text-emerald-600 block">Biopolymer Production</span>
            </h1>
            
            <p className="text-xl text-gray-600 mb-8 leading-relaxed max-w-3xl mx-auto">
              Harness the power of supervised learning to predict and optimize key parameters 
              in biopolymer production. Enhance efficiency, reduce costs, and improve quality 
              of sustainable biopolymers like PHA and PLA.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/predict">
                <Button size="lg" className="bg-emerald-600 hover:bg-emerald-700 text-white px-8 py-3 text-lg">
                  Start Prediction
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
              </Link>

            </div>
          </div>
        </div>
        
        {/* Background decoration */}
        <div className="absolute top-20 left-10 w-20 h-20 bg-emerald-100 rounded-full opacity-60 animate-pulse"></div>
        <div className="absolute top-40 right-20 w-32 h-32 bg-blue-100 rounded-full opacity-40 animate-pulse delay-1000"></div>
        <div className="absolute bottom-20 left-1/4 w-16 h-16 bg-green-100 rounded-full opacity-50 animate-pulse delay-500"></div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Advanced ML-Powered Optimization
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Our supervised learning algorithms analyze complex relationships between input parameters 
              and output characteristics to deliver precise predictions.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            <Card className="hover:shadow-lg transition-shadow duration-300 border-0 bg-gradient-to-br from-emerald-50 to-white">
              <CardHeader>
                <div className="w-12 h-12 bg-emerald-100 rounded-lg flex items-center justify-center mb-4">
                  <Target className="h-6 w-6 text-emerald-600" />
                </div>
                <CardTitle className="text-xl text-gray-900">Yield Optimization</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600">
                  Predict and optimize biopolymer yield based on feedstock composition, 
                  temperature, pH, and microbial strain selection.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-lg transition-shadow duration-300 border-0 bg-gradient-to-br from-blue-50 to-white">
              <CardHeader>
                <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                  <Beaker className="h-6 w-6 text-blue-600" />
                </div>
                <CardTitle className="text-xl text-gray-900">Molecular Weight Control</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600">
                  Precisely predict molecular weight distributions to achieve desired 
                  mechanical properties and biodegradation rates.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-lg transition-shadow duration-300 border-0 bg-gradient-to-br from-purple-50 to-white">
              <CardHeader>
                <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mb-4">
                  <FlaskConical className="h-6 w-6 text-purple-600" />
                </div>
                <CardTitle className="text-xl text-gray-900">Viscosity Prediction</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600">
                  Optimize viscosity parameters for better processing characteristics 
                  and end-product performance.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-lg transition-shadow duration-300 border-0 bg-gradient-to-br from-green-50 to-white">
              <CardHeader>
                <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
                  <TrendingUp className="h-6 w-6 text-green-600" />
                </div>
                <CardTitle className="text-xl text-gray-900">Cost Reduction</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600">
                  Minimize production costs by optimizing resource utilization and 
                  reducing waste in the manufacturing process.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-lg transition-shadow duration-300 border-0 bg-gradient-to-br from-orange-50 to-white">
              <CardHeader>
                <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center mb-4">
                  <Zap className="h-6 w-6 text-orange-600" />
                </div>
                <CardTitle className="text-xl text-gray-900">Process Efficiency</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600">
                  Enhance overall production efficiency through intelligent parameter 
                  optimization and predictive analytics.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-lg transition-shadow duration-300 border-0 bg-gradient-to-br from-teal-50 to-white">
              <CardHeader>
                <div className="w-12 h-12 bg-teal-100 rounded-lg flex items-center justify-center mb-4">
                  <Shield className="h-6 w-6 text-teal-600" />
                </div>
                <CardTitle className="text-xl text-gray-900">Quality Assurance</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600">
                  Ensure consistent product quality by predicting and controlling 
                  critical quality parameters in real-time.
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-r from-emerald-600 to-emerald-700">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-6">
            Ready to Optimize Your Biopolymer Production?
          </h2>
          <p className="text-xl text-emerald-100 mb-8 max-w-2xl mx-auto">
            Join researchers and manufacturers worldwide who are using BioPolyML 
            to create sustainable, high-quality biopolymers.
          </p>
          <Link to="/predict">
            <Button size="lg" variant="secondary" className="bg-white text-emerald-600 hover:bg-gray-100 px-8 py-3 text-lg font-semibold">
              <BarChart3 className="mr-2 h-5 w-5" />
              Start Your First Prediction
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
};

export default LandingPage;