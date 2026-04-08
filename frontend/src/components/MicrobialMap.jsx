import React, { useState } from 'react';
import mapData from '../data/microbialMapData.json';
import { Search } from 'lucide-react';

const MicrobialMap = () => {
  const [searchTerm, setSearchTerm] = useState('');

  const filteredData = mapData.filter((item) =>
    item.strain.toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.feedstock.toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.biopolymer.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0f172a] via-[#1e1b4b] to-[#312e81] py-20 px-4 sm:px-6 lg:px-8 text-white relative overflow-hidden">
      {/* Decorative background blobs */}
      <div className="absolute top-[-10%] left-[-10%] w-96 h-96 bg-purple-500/30 rounded-full blur-3xl mix-blend-screen animate-pulse"></div>
      <div className="absolute bottom-[-10%] right-[-10%] w-96 h-96 bg-blue-500/30 rounded-full blur-3xl mix-blend-screen animate-pulse" style={{ animationDelay: '2s' }}></div>

      <div className="max-w-7xl mx-auto relative z-10">
        <div className="text-center mb-16">
          <h1 className="text-5xl md:text-7xl font-extrabold mb-6 bg-clip-text text-transparent bg-gradient-to-r from-teal-400 via-blue-500 to-purple-500 tracking-tight">
            Microbial Strain Engine
          </h1>
          <p className="text-lg md:text-xl text-indigo-200 max-w-3xl mx-auto font-light leading-relaxed">
            Explore the Feedstock-Microbial Strain-Biopolymer Map. Discover how different strains convert organic and waste materials into sustainable biopolymers.
          </p>
        </div>

        <div className="mb-12 max-w-2xl mx-auto">
          <div className="relative group">
            <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <Search className="h-6 w-6 text-indigo-400 group-focus-within:text-teal-400 transition-colors duration-300" />
            </div>
            <input
              type="text"
              placeholder="Search strains, feedstocks, or polymers..."
              className="w-full bg-white/5 border border-white/10 rounded-2xl py-4 pl-12 pr-6 text-white placeholder-indigo-300/50 backdrop-blur-xl focus:outline-none focus:ring-2 focus:ring-teal-400/50 focus:border-teal-400/50 transition-all duration-300 shadow-[0_0_15px_rgba(45,212,191,0.1)] hover:bg-white/10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-8">
          {filteredData.map((item, index) => (
            <div 
              key={index}
              className="bg-white/5 border border-white/10 rounded-3xl p-8 backdrop-blur-xl hover:bg-white/10 transition-all duration-500 hover:scale-[1.02] hover:-translate-y-2 hover:shadow-[0_20px_40px_-15px_rgba(45,212,191,0.3)] group relative overflow-hidden flex flex-col h-full"
            >
              <div className="absolute inset-0 bg-gradient-to-br from-teal-400/10 via-transparent to-purple-500/10 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              
              <div className="relative z-10 flex-grow">
                <div className="mb-6">
                  <span className="inline-block px-4 py-1.5 rounded-full text-xs font-semibold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 mb-4">
                    Strain ID: {index + 1}
                  </span>
                  <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-indigo-200 mb-2">
                    {item.strain}
                  </h2>
                </div>

                <div className="space-y-5">
                  <div>
                    <h3 className="text-sm font-medium text-teal-400 uppercase tracking-wider mb-2 flex items-center gap-2">
                      <span className="w-1.5 h-1.5 rounded-full bg-teal-400"></span>
                      Feedstock
                    </h3>
                    <p className="text-indigo-100/90 leading-relaxed font-light">{item.feedstock}</p>
                  </div>
                  
                  <div>
                    <h3 className="text-sm font-medium text-purple-400 uppercase tracking-wider mb-2 flex items-center gap-2">
                      <span className="w-1.5 h-1.5 rounded-full bg-purple-400"></span>
                      Biopolymer Produced
                    </h3>
                    <p className="text-xl font-medium text-white">{item.biopolymer}</p>
                  </div>

                  <div>
                    <h3 className="text-sm font-medium text-blue-400 uppercase tracking-wider mb-2 flex items-center gap-2">
                      <span className="w-1.5 h-1.5 rounded-full bg-blue-400"></span>
                      Process Notes
                    </h3>
                    <p className="text-indigo-100/80 italic text-sm">{item.notes}</p>
                  </div>
                </div>
              </div>

              <div className="mt-8 pt-6 border-t border-white/10 relative z-10 mt-auto">
                <h3 className="text-xs font-medium text-gray-400 uppercase tracking-wider mb-2">Applications</h3>
                <p className="text-indigo-200 font-medium">{item.applications}</p>
              </div>
            </div>
          ))}
        </div>

        {filteredData.length === 0 && (
          <div className="text-center py-20">
            <p className="text-2xl text-indigo-300/70">No microbial strains found matching your search.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default MicrobialMap;
