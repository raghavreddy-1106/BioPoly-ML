import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Button } from './ui/button';
import { FlaskConical, BarChart3 } from 'lucide-react';

const Header = () => {
  const location = useLocation();

  return (
    <header className="bg-white border-b border-gray-200 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center space-x-2">
            <FlaskConical className="h-8 w-8 text-emerald-600" />
            <span className="text-xl font-bold text-gray-900">BioPolyML</span>
          </Link>
          
          <nav className="flex items-center space-x-6">
            <Link 
              to="/" 
              className={`text-sm font-medium transition-colors duration-200 ${
                location.pathname === '/' 
                  ? 'text-emerald-600' 
                  : 'text-gray-600 hover:text-emerald-600'
              }`}
            >
              Home
            </Link>
            <Link to="/predict">
              <Button 
                variant={location.pathname === '/predict' ? 'default' : 'outline'}
                className="flex items-center space-x-2"
              >
                <BarChart3 className="h-4 w-4" />
                <span>Predict</span>
              </Button>
            </Link>
          </nav>
        </div>
      </div>
    </header>
  );
};

export default Header;