import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Shield, Search, Upload, FileText, CheckCircle, AlertTriangle, Activity, Database, Server, Brain, Network, X, Key, History } from 'lucide-react';

const API_BASE = (import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000').replace(/\/$/, '');

function App() {
  const [activeTab, setActiveTab] = useState('analyze');
  const [textInput, setTextInput] = useState('');
  
  // Analyze State
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  
  // Search State
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  
  // Recent Policies
  const [recentPolicies, setRecentPolicies] = useState([]);

  // UI States
  const [showArchModal, setShowArchModal] = useState(false);
  const [showHistoryModal, setShowHistoryModal] = useState(false);
  const [policyHistory, setPolicyHistory] = useState([]);
  const [loadingStep, setLoadingStep] = useState(0);
  
  const fileInputRef = useRef(null);

  const loadingSteps = [
    'Ingesting policy parameters...',
    'Extracting semantic entities...',
    'Running domain classification...',
    'Evaluating regulatory compliance gaps...',
    'Generating intelligence summary...',
    'Resolving historical lineage...',
    'Finalizing forensic report...'
  ];

  useEffect(() => {
    fetchRecentPolicies();
  }, []);

  const fetchRecentPolicies = async () => {
    try {
      const res = await axios.get(`${API_BASE}/policies/recent`);
      setRecentPolicies(res.data);
    } catch (e) {
      console.error(e);
    }
  };

  const fetchHistory = async (policyId) => {
    try {
      const res = await axios.get(`${API_BASE}/policy/${policyId}/history`);
      setPolicyHistory(res.data);
      setShowHistoryModal(true);
    } catch (err) {
      console.error("Error fetching policy timeline:", err);
      alert("Could not load policy lineage.");
    }
  };

  const handleAnalyze = async () => {
    if (!textInput.trim()) return;
    setIsAnalyzing(true);
    setAnalysisResult(null);
    setLoadingStep(0);
    
    const interval = setInterval(() => {
      setLoadingStep(s => Math.min(s + 1, loadingSteps.length - 1));
    }, 1200);

    try {
      const response = await axios.post(`${API_BASE}/analyze`, {
        text: textInput,
        source_name: 'Manual Upload'
      });
      setAnalysisResult(response.data);
      fetchRecentPolicies();
    } catch (error) {
      console.error("Error analyzing policy:", error);
      alert("Failed to analyze policy. Make sure backend is running on port 8000.");
    } finally {
      clearInterval(interval);
      setIsAnalyzing(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    setIsAnalyzing(true);
    setAnalysisResult(null);
    setLoadingStep(0);
    
    const interval = setInterval(() => {
      setLoadingStep(s => Math.min(s + 1, loadingSteps.length - 1));
    }, 1200);

    const formData = new FormData();
    formData.append("file", file);

    console.log(`[FRONTEND TRACE] 📤 Dispatching FormData to backend endpoint: ${API_BASE}/analyze/file`);
    console.log(`[FRONTEND TRACE] 📂 Selected file: ${file.name} (${file.size} bytes)`);

    try {
      const response = await axios.post(`${API_BASE}/analyze/file`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      console.log("[FRONTEND TRACE] ✅ Successfully received analysis array from backend!");
      setAnalysisResult(response.data);
      fetchRecentPolicies();
    } catch (error) {
      console.error("Error analyzing file:", error);
      const detail = error.response?.data?.detail || error.message;
      const networkHint = !error.response
        ? ` Could not reach backend at ${API_BASE}.`
        : "";
      alert("Upload failed: " + detail + networkHint);
    } finally {
      clearInterval(interval);
      setIsAnalyzing(false);
      e.target.value = null;
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    executeSearch(`${API_BASE}/search`, { query: searchQuery });
  };

  const executeSearch = async (endpoint, params = {}) => {
    setIsSearching(true);
    try {
      const response = await axios.get(endpoint, { params });
      setSearchResults(response.data);
    } catch (error) {
      console.error("Error searching policy:", error);
    } finally {
      setIsSearching(false);
    }
  };

  const runKillerDemo = () => {
    setActiveTab('search');
    setSearchQuery('Non-Compliant Filters Applied');
    executeSearch(`${API_BASE}/filter`, { max_compliance: 50 });
  };

  const getComplianceUI = (score) => {
    if (score >= 70) return { label: 'Fully Compliant', color: 'text-green-400', bg: 'bg-green-500', pill: 'bg-green-500/20 border-green-500/30' };
    if (score >= 40) return { label: 'Partial Compliance', color: 'text-amber-400', bg: 'bg-amber-500', pill: 'bg-amber-500/20 border-amber-500/30' };
    return { label: 'Non-Compliant', color: 'text-red-400', bg: 'bg-red-500', pill: 'bg-red-500/20 border-red-500/30' };
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 font-sans p-6 overflow-x-hidden relative">
      
      {/* HEADER */}
      <header className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between py-6 mb-8 border-b border-slate-700 gap-4">
        <div className="flex flex-col">
          <div className="flex items-center space-x-3">
            <Shield className="w-8 h-8 text-blue-500" />
            <h1 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-400">
              GovPolicy Intelligence
            </h1>
          </div>
          <p className="text-xs text-slate-400 mt-1 uppercase tracking-widest font-semibold ml-11">AI-Powered Compliance Engine</p>
        </div>
        
        <div className="flex items-center gap-4">
          <button 
            onClick={() => setShowArchModal(true)}
            className="flex items-center text-xs font-semibold uppercase tracking-wider text-slate-400 hover:text-indigo-400 border border-slate-700 hover:border-indigo-500/50 rounded-lg px-3 py-1.5 transition-all"
          >
            <Network className="w-4 h-4 mr-2" /> View Architecture
          </button>
          <div className="flex bg-slate-800 rounded-lg p-1 border border-slate-700">
            <button 
              onClick={() => setActiveTab('analyze')}
              className={`px-4 py-2 rounded-md transition-all text-sm font-medium ${activeTab === 'analyze' ? 'bg-blue-600 shadow-md text-white' : 'text-slate-400 hover:text-white'}`}
            >
              Intelligence Engine
            </button>
            <button 
              onClick={() => setActiveTab('search')}
              className={`px-4 py-2 rounded-md transition-all text-sm font-medium ${activeTab === 'search' ? 'bg-blue-600 shadow-md text-white' : 'text-slate-400 hover:text-white'}`}
            >
              Policy Search
            </button>
          </div>
        </div>
      </header>

      {/* MAIN CONTENT */}
      <main className="max-w-7xl mx-auto">
        
        {/* --- ANALYZE TAB --- */}
        {activeTab === 'analyze' && (
          <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
            
            {/* LEFT COLUMN: Input & Recent */}
            <div className="xl:col-span-5 flex flex-col gap-6">
              
              <div className="bg-slate-800/60 backdrop-blur-sm border border-slate-700 rounded-xl p-6 shadow-2xl relative overflow-hidden group">
                <div className="absolute top-0 right-0 w-32 h-32 bg-blue-600/10 rounded-full blur-3xl -mr-10 -mt-10 pointer-events-none group-hover:bg-blue-500/20 transition-all duration-700"></div>
                <h2 className="text-xl font-semibold mb-3 flex items-center text-white">
                  <Database className="w-5 h-5 mr-3 text-blue-400"/> Ingest Policy Data
                </h2>
                <textarea 
                  value={textInput}
                  onChange={(e) => setTextInput(e.target.value)}
                  placeholder="Paste organizational privacy policy, legal clauses, or compliance text here to begin forensic analysis..."
                  className="w-full h-64 bg-slate-900 border border-slate-600 rounded-lg p-4 text-slate-300 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none leading-relaxed text-sm shadow-inner"
                />
                <div className="flex justify-between items-center mt-5">
                  <input type="file" ref={fileInputRef} onChange={handleFileUpload} accept=".pdf,.txt" className="hidden" />
                  <button onClick={() => fileInputRef.current?.click()} className="flex items-center text-xs text-slate-400 hover:text-blue-400 transition-colors uppercase font-bold tracking-wider">
                    <Upload className="w-4 h-4 mr-2" /> Upload PDF
                  </button>
                  <button 
                    onClick={handleAnalyze}
                    disabled={isAnalyzing || !textInput.trim()}
                    className="bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white px-6 py-2.5 rounded-lg font-medium transition-all shadow-lg shadow-blue-500/30 flex items-center transform hover:scale-105 active:scale-95"
                  >
                    {isAnalyzing ? (
                      <span className="flex items-center animate-pulse"><Activity className="w-4 h-4 mr-2" /> Processing</span>
                    ) : 'Analyze Policy'}
                  </button>
                </div>
              </div>

              {/* Recent Panel */}
              <div className="bg-slate-800/40 border border-slate-700/50 rounded-xl p-5 shadow-lg hidden xl:block">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400">Recent Analyzes</h3>
                  {recentPolicies.length > 0 && (
                    <button 
                      onClick={runKillerDemo}
                      className="text-xs bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20 rounded px-2 py-1 transition-colors flex items-center"
                    >
                      <AlertTriangle className="w-3 h-3 mr-1" /> Find Violations
                    </button>
                  )}
                </div>
                {recentPolicies.length === 0 ? (
                  <p className="text-xs text-slate-600 italic">No recent scans.</p>
                ) : (
                  <div className="space-y-3">
                    {recentPolicies.slice(0, 4).map(p => (
                      <div key={p.record_id} className="flex justify-between items-center bg-slate-900/50 p-3 rounded-lg border border-slate-800 hover:border-slate-600 transition-colors cursor-pointer text-xs" onClick={() => fetchHistory(p.policy_id)}>
                        <div className="flex flex-col truncate pr-2">
                          <span className="text-slate-300 truncate font-medium flex items-center gap-2">
                             {p.extracted_info?.title || p.source}
                             {p.status === 'new' && <span className="bg-green-500/20 text-green-400 text-[9px] px-1.5 py-0.5 rounded border border-green-500/30 uppercase tracking-wider">New</span>}
                             {p.status === 'updated' && <span className="bg-blue-500/20 text-blue-400 text-[9px] px-1.5 py-0.5 rounded border border-blue-500/30 uppercase tracking-wider">v{p.version} Updated</span>}
                          </span>
                          <span className="text-slate-500 uppercase mt-0.5">
                            {p.category} • {p.extracted_info?.effective_date || "Unknown Date"}
                          </span>
                        </div>
                        <span className={`font-bold px-2 py-1 rounded bg-slate-950 border border-slate-800 ${getComplianceUI(p.compliance?.compliance_score || 0).color}`}>
                          {p.compliance?.compliance_score || 0}%
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* RIGHT COLUMN: Results */}
            <div className="xl:col-span-7">
              {isAnalyzing ? (
                <div className="h-full border border-slate-700 rounded-xl bg-slate-800/30 flex flex-col items-center justify-center text-slate-400 p-8 min-h-[500px] shadow-inner relative overflow-hidden">
                  <div className="absolute inset-0 bg-gradient-to-t from-blue-900/10 to-transparent"></div>
                  <Brain className="w-16 h-16 mb-6 text-indigo-400 animate-pulse" />
                  <div className="w-64 h-2 bg-slate-800 rounded-full overflow-hidden mb-6">
                    <div className="h-full bg-indigo-500 transition-all duration-1000" style={{ width: `${((loadingStep + 1) / loadingSteps.length) * 100}%` }}></div>
                  </div>
                  <h3 className="text-lg font-medium text-slate-200 transition-opacity duration-300">{loadingSteps[loadingStep]}</h3>
                  <p className="text-sm mt-3 text-slate-500">Executing transformer pipelines and knowledge mapping.</p>
                </div>
              ) : !analysisResult ? (
                <div className="h-full border border-dashed border-slate-700 rounded-xl bg-slate-800/20 flex flex-col items-center justify-center text-slate-500 p-8 min-h-[500px]">
                  <Search className="w-12 h-12 mb-4 opacity-30" />
                  <p className="text-lg font-medium text-slate-400">System Ready</p>
                  <p className="text-sm mt-2 text-center max-w-sm">Submit text to automatically extract, analyze, classify, and evaluate policies for regulatory compliance.</p>
                  
                  <button 
                    onClick={runKillerDemo}
                    className="mt-8 px-5 py-2.5 bg-slate-800 hover:bg-slate-700 border border-slate-600 rounded-lg text-sm text-slate-300 transition-colors shadow-lg flex items-center group cursor-pointer"
                  >
                    <AlertTriangle className="w-4 h-4 mr-2 text-amber-500 group-hover:scale-110 transition-transform" /> Demo: Find Non-Compliant Policies
                  </button>
                </div>
              ) : (
                <div className="space-y-5 animate-in fade-in slide-in-from-right-8 duration-500">
                  
                  {/* Summary & Domain Grid */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                    {/* Domain Box */}
                    <div className="bg-slate-800/80 border border-slate-700 rounded-xl p-5 shadow-lg flex flex-col justify-center items-center text-center relative overflow-hidden">
                      <div className="absolute -top-6 -right-6 w-24 h-24 bg-blue-500/10 rounded-full blur-xl"></div>
                      <p className="text-[10px] text-slate-400 mb-1 uppercase tracking-widest font-bold">Domain Categorization</p>
                      <h3 className="text-lg font-bold text-white mt-2 leading-tight">{analysisResult.category}</h3>
                    </div>
                    
                    {/* Summary Box */}
                    <div className="md:col-span-2 bg-slate-800/80 border border-slate-700 rounded-xl p-5 shadow-lg relative">
                      <div className="flex justify-between items-start mb-2">
                        <p className="text-[10px] text-slate-400 uppercase tracking-widest font-bold flex items-center">
                          <Brain className="w-3 h-3 mr-1 text-indigo-400"/> AI Extractor & Summary
                        </p>
                        <div className="flex items-center gap-2">
                           {analysisResult.status === 'new' && <span className="bg-green-500/20 text-green-400 text-[10px] px-2 py-0.5 rounded border border-green-500/30 font-bold uppercase tracking-wider">🆕 New Policy</span>}
                           {analysisResult.status === 'updated' && <span className="bg-blue-500/20 text-blue-400 text-[10px] px-2 py-0.5 rounded border border-blue-500/30 font-bold uppercase tracking-wider">🔄 Updated v{analysisResult.version}</span>}
                           {analysisResult.status === 'existing' && <span className="bg-slate-500/20 text-slate-400 text-[10px] px-2 py-0.5 rounded border border-slate-500/30 font-bold uppercase tracking-wider">✅ Identical Record</span>}
                           
                           {analysisResult.version > 1 && (
                             <button onClick={() => fetchHistory(analysisResult.policy_id)} className="bg-slate-700 hover:bg-slate-600 text-white rounded border border-slate-600 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider transition-colors flex items-center shadow-lg transform hover:scale-105">
                               <History className="w-3 h-3 mr-1" /> View Timeline
                             </button>
                           )}
                        </div>
                      </div>
                      
                      <h4 className="text-lg font-bold text-white mb-1 pr-16">{analysisResult.extracted_info?.title || "Untitled Policy"}</h4>
                      <p className="text-[10px] text-slate-400 mb-3 tracking-widest uppercase font-bold">Effective: {analysisResult.extracted_info?.effective_date || "Unknown"}</p>
                      
                      <p className="text-sm text-slate-300 leading-relaxed italic border-l-2 border-indigo-500/50 pl-3 mb-4">
                        "{analysisResult.summary}"
                      </p>
                      
                      {analysisResult.extracted_info?.key_points?.length > 0 && (
                        <div>
                          <p className="text-[10px] text-slate-500 uppercase tracking-widest font-bold mb-2 mt-4 pt-4 border-t border-slate-700">Crucial Extracted Directives</p>
                          <ul className="list-disc list-inside space-y-1 text-xs text-slate-300">
                            {analysisResult.extracted_info.key_points.map((pt, i) => (
                              <li key={i} className="truncate" title={pt}>{pt}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Compliance Box */}
                  <div className="bg-slate-800/80 border border-slate-700 rounded-xl p-6 shadow-xl relative overflow-hidden">
                    <div className="flex justify-between items-end mb-4 relative z-10">
                      <div>
                        <p className="text-xs text-slate-400 mb-1 uppercase tracking-widest font-bold">DPDP Compliance Score</p>
                        <div className="flex items-baseline space-x-3 mt-1">
                          <h3 className={`text-4xl font-extrabold tracking-tight ${getComplianceUI(analysisResult.compliance.compliance_score).color}`}>
                            {analysisResult.compliance.compliance_score}%
                          </h3>
                          <span className={`px-2.5 py-1 text-[10px] font-bold uppercase tracking-widest border rounded ${getComplianceUI(analysisResult.compliance.compliance_score).pill} ${getComplianceUI(analysisResult.compliance.compliance_score).color}`}>
                            Status: {getComplianceUI(analysisResult.compliance.compliance_score).label}
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    <div className="w-full h-2.5 bg-slate-900 rounded-full overflow-hidden mb-6 border border-slate-700 shadow-inner">
                      <div 
                        className={`h-full rounded-full ${getComplianceUI(analysisResult.compliance.compliance_score).bg} transition-all duration-1000 relative`} 
                        style={{ width: `${analysisResult.compliance.compliance_score}%` }}
                      >
                        <div className="absolute top-0 right-0 bottom-0 left-0 bg-white/20 animate-pulse"></div>
                      </div>
                    </div>

                    {/* Explanations (The "Why" Section) */}
                    <div className="mt-5 border-t border-slate-700 pt-4">
                      <p className="text-[10px] text-slate-400 mb-3 uppercase tracking-widest font-bold flex items-center">
                        <Key className="w-3 h-3 mr-1" /> Explainability Trace
                      </p>
                      <ul className="space-y-2">
                        {analysisResult.compliance.explanations?.slice(0, 4).map((exp, i) => (
                          <li key={i} className="text-xs flex items-start text-slate-300">
                            {exp.includes("Detected") ? (
                              <CheckCircle className="w-3.5 h-3.5 mr-2 text-green-500 mt-0.5 shrink-0" />
                            ) : (
                              <AlertTriangle className="w-3.5 h-3.5 mr-2 text-amber-500 mt-0.5 shrink-0" />
                            )}
                            <span className="leading-snug">{exp}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {/* Entities Box */}
                  <div className="bg-slate-800/80 border border-slate-700 rounded-xl p-5 shadow-xl">
                    <p className="text-[10px] text-slate-400 mb-4 uppercase tracking-widest font-bold">Extracted Dynamic Entities</p>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-5">
                      <div>
                        <span className="text-xs text-slate-500 block mb-2 uppercase font-semibold">Laws</span>
                        {analysisResult.entities.laws.length > 0 ? (
                          <div className="flex flex-wrap gap-1.5">
                            {analysisResult.entities.laws.map((l, i) => <span key={i} className="text-xs bg-indigo-500/10 text-indigo-300 px-2 py-0.5 rounded border border-indigo-500/20">{l}</span>)}
                          </div>
                        ) : <span className="text-xs text-slate-600 italic">None</span>}
                      </div>
                      <div className="md:col-span-2">
                        <span className="text-xs text-slate-500 block mb-2 uppercase font-semibold">Security Footprint</span>
                        {analysisResult.entities.security_terms.length > 0 ? (
                          <div className="flex flex-wrap gap-1.5">
                            {analysisResult.entities.security_terms.map((t, i) => <span key={i} className="text-xs bg-teal-500/10 text-teal-300 px-2 py-0.5 rounded border border-teal-500/20 capitalize">{t}</span>)}
                          </div>
                        ) : <span className="text-xs text-slate-600 italic">None</span>}
                      </div>
                    </div>
                  </div>

                </div>
              )}
            </div>
          </div>
        )}

        {/* --- SEARCH TAB --- */}
        {activeTab === 'search' && (
          <div className="w-full flex flex-col items-center animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="w-full max-w-3xl mb-10 text-center">
              <h2 className="text-3xl font-bold text-white mb-3">Policy Search Network</h2>
              <p className="text-slate-400 text-sm mb-6">Instantly locate policies missing breach rules, specific laws, or keywords globally.</p>
              
              <form onSubmit={handleSearch} className="relative group">
                <input 
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Query system (e.g., 'encryption', 'GDPR', or use filters)..."
                  className="w-full h-14 pl-14 pr-32 bg-slate-800/80 border border-slate-600 rounded-xl text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-lg shadow-2xl transition-all"
                />
                <Search className="absolute left-5 top-4 text-slate-400 w-6 h-6 group-focus-within:text-blue-400 transition-colors" />
                <button 
                  type="submit"
                  disabled={isSearching}
                  className="absolute right-2 top-2 bottom-2 px-6 bg-blue-600 hover:bg-blue-500 text-white font-medium rounded-lg transition-colors shadow-md"
                >
                  {isSearching ? <Activity className="w-5 h-5 animate-spin" /> : 'Search'}
                </button>
              </form>
              
              <div className="flex justify-center gap-3 mt-4">
                <button onClick={runKillerDemo} className="text-xs px-3 py-1.5 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-md text-slate-300 transition-colors flex items-center">
                  <AlertTriangle className="w-3 h-3 mr-1.5 text-red-400" /> Non-Compliant
                </button>
                <button onClick={() => executeSearch(`${API_BASE}/policies`)} className="text-xs px-3 py-1.5 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-md text-slate-300 transition-colors flex items-center">
                  <Database className="w-3 h-3 mr-1.5 text-blue-400" /> All Policies
                </button>
              </div>
            </div>

            <div className="w-full max-w-4xl space-y-4">
              {searchResults.length === 0 && !isSearching ? (
                 <div className="text-center text-slate-500 py-12 border border-slate-800 rounded-xl bg-slate-900/50 block w-full">No results. Try searching or viewing all policies.</div>
              ) : (
                searchResults.map((result) => {
                  const ui = getComplianceUI(result.compliance?.compliance_score || 0);
                  return (
                    <div key={result.record_id} className="bg-slate-800/80 border border-slate-700 rounded-xl p-5 flex flex-col sm:flex-row items-start justify-between shadow-xl hover:border-slate-500 transition-colors group cursor-pointer" onClick={() => fetchHistory(result.policy_id)}>
                      <div className="flex-1 pr-6">
                        <div className="flex items-center space-x-3 mb-2">
                          <span className="px-2.5 py-0.5 bg-indigo-500/20 text-indigo-300 text-[10px] font-bold rounded uppercase tracking-wider border border-indigo-500/20">
                            {result.category}
                          </span>
                          <span className="text-slate-500 text-[10px] font-mono uppercase tracking-widest bg-slate-900 px-2 py-0.5 rounded border border-slate-700">v{result.version} • {result.status}</span>
                        </div>
                        <p className="text-slate-300 text-sm line-clamp-2 leading-relaxed mb-3 italic">
                          "{result.summary}"
                        </p>
                        <div className="flex flex-wrap gap-1.5 mt-auto">
                          {result.entities?.laws?.map((l, i) => (
                            <span key={i} className="text-[10px] bg-slate-900 text-blue-300 font-medium px-2 py-0.5 rounded border border-slate-700">#{l.replace(/\s+/g,'')}</span>
                          ))}
                        </div>
                      </div>
                      
                      <div className="mt-4 sm:mt-0 sm:ml-6 flex flex-col items-start sm:items-end min-w-[140px] pl-4 sm:border-l border-slate-700 h-full justify-center">
                        <div className={`text-3xl font-extrabold ${ui.color}`}>
                          {result.compliance?.compliance_score || 0}%
                        </div>
                        <span className={`text-[10px] uppercase font-bold tracking-widest mt-1 ${ui.color}`}>{ui.label}</span>
                        <div className="flex gap-1 mt-3 relative top-0.5">
                           <button className="bg-slate-700 hover:bg-slate-600 px-2 py-1 rounded text-white text-[9px] uppercase tracking-widest font-bold transition-colors flex items-center border border-slate-600">
                              <History className="w-3 h-3 mr-1" /> Lineage
                           </button>
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        )}
      </main>

      {/* TIMELINE ARCHITECTURE MODAL */}
      {showHistoryModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl max-w-2xl w-full p-8 relative max-h-[80vh] overflow-y-auto">
            <button onClick={() => setShowHistoryModal(false)} className="absolute top-4 right-4 text-slate-400 hover:text-white bg-slate-800 p-2 rounded-full transition-colors">
              <X className="w-5 h-5" />
            </button>
            <h2 className="text-2xl font-bold text-white mb-2 flex items-center"><History className="w-6 h-6 mr-2 text-indigo-400"/> Policy Evolutionary Timeline</h2>
            <p className="text-sm text-slate-400 mb-6">Tracking regulatory compliance adjustments and historical metadata across all retained iterations.</p>
            
            <div className="space-y-4 border-l-2 border-slate-700 ml-4 pl-6 relative">
            {policyHistory.map((ver, idx) => (
              <div key={ver.record_id} className="relative bg-slate-800/80 p-5 rounded-xl border border-slate-700 shadow-xl group">
                  <div className={`absolute -left-[35px] top-5 w-4 h-4 rounded-full border-4 border-slate-900 transition-colors ${idx === policyHistory.length - 1 ? 'bg-indigo-500' : 'bg-slate-600'}`}></div>
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="text-md font-bold text-white flex items-center">
                      Version {ver.version} 
                      {ver.status === 'new' && <span className="ml-2 bg-green-500/20 text-green-400 text-[10px] px-1.5 py-0.5 rounded border border-green-500/30 uppercase tracking-wider">Original Record</span>}
                      {ver.status === 'updated' && <span className="ml-2 bg-blue-500/20 text-blue-400 text-[10px] px-1.5 py-0.5 rounded border border-blue-500/30 uppercase tracking-wider">Modification Detected</span>}
                    </h4>
                    <span className={`font-bold px-2 py-1 rounded text-xs bg-slate-950 border border-slate-800 ${getComplianceUI(ver.compliance.compliance_score).color}`}>
                      Compliance: {ver.compliance.compliance_score}%
                    </span>
                  </div>
                  <p className="text-[10px] uppercase font-bold tracking-widest text-slate-400 mb-3 border-b border-slate-700 pb-2">Effective: {ver.extracted_info?.effective_date || "Unknown"}</p>
                  <p className="text-sm text-slate-300 italic border-l-2 border-indigo-500/50 pl-3 leading-relaxed">
                    "{ver.summary}"
                  </p>
                  {ver.compliance?.missing_rules?.length > 0 ? (
                    <div className="mt-4 pt-3 border-t border-slate-700/50 flex flex-wrap gap-2 text-[10px]">
                      <span className="text-red-400 flex items-center mr-1"><AlertTriangle className="w-3 h-3 mr-1"/> Liabilities: </span>
                      {ver.compliance.missing_rules.map((m, i) => <span key={i} className="text-slate-400 bg-slate-950 px-1.5 py-0.5 rounded border border-slate-800">{m.replace(/_/g, " ")}</span>)}
                    </div>
                  ) : (
                    <div className="mt-4 pt-3 border-t border-slate-700/50 flex flex-wrap gap-2 text-[10px]">
                      <span className="text-green-400 flex items-center font-bold tracking-widest uppercase"><CheckCircle className="w-3 h-3 mr-1"/> 100% Fully Compliant Model</span>
                    </div>
                  )}
              </div>
            ))}
            </div>
          </div>
        </div>
      )}

      {/* ARCHITECTURE MODAL */}
      {showArchModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl max-w-4xl w-full p-8 relative">
            <button onClick={() => setShowArchModal(false)} className="absolute top-4 right-4 text-slate-400 hover:text-white bg-slate-800 p-2 rounded-full transition-colors">
              <X className="w-5 h-5" />
            </button>
            <h2 className="text-2xl font-bold text-white mb-2">System Architecture</h2>
            <p className="text-sm text-slate-400 mb-8">End-to-end flow of the AI-powered cybersecurity policy intelligence platform.</p>
            
            <div className="flex flex-col md:flex-row items-center justify-between gap-4">
              <ArchNode icon={<Server />} title="React UI" sub="Vite + Tailwind" />
              <div className="h-8 w-1 md:h-1 md:w-8 bg-blue-500/50 mx-auto"></div>
              <ArchNode icon={<Activity />} title="FastAPI" sub="Python Backend" color="teal" />
              <div className="h-8 w-1 md:h-1 md:w-8 bg-blue-500/50 mx-auto"></div>
              <ArchNode icon={<Brain />} title="AI Pipeline" sub="spaCy + Transformers" color="indigo" />
              <div className="h-8 w-1 md:h-1 md:w-8 bg-blue-500/50 mx-auto"></div>
              <ArchNode icon={<Shield />} title="Rule Engine" sub="DPDP Evaluator" color="amber" />
              <div className="h-8 w-1 md:h-1 md:w-8 bg-blue-500/50 mx-auto"></div>
              <ArchNode icon={<Database />} title="MongoDB" sub="NoSQL Storage" color="green" />
            </div>
            
            <div className="mt-10 p-4 bg-slate-800/50 rounded-lg border border-slate-700">
              <p className="text-sm text-slate-300 italic text-center">
                "We automatically extract, analyze, classify, and evaluate policies for regulatory compliance, making them searchable through an interactive system."
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function ArchNode({ icon, title, sub, color = "blue" }) {
  const colorMap = {
    blue: "bg-blue-500/20 border-blue-500/30 text-blue-400",
    teal: "bg-teal-500/20 border-teal-500/30 text-teal-400",
    indigo: "bg-indigo-500/20 border-indigo-500/30 text-indigo-400",
    amber: "bg-amber-500/20 border-amber-500/30 text-amber-400",
    green: "bg-green-500/20 border-green-500/30 text-green-400"
  };
  
  return (
    <div className={`flex flex-col items-center justify-center p-4 rounded-xl shadow-lg border w-32 h-32 text-center transition-transform hover:scale-105 ${colorMap[color]}`}>
      <div className="mb-2">{icon}</div>
      <span className="font-bold text-sm text-white leading-tight">{title}</span>
      <span className="text-[10px] mt-1 opacity-80 font-mono tracking-tighter uppercase">{sub}</span>
    </div>
  );
}

export default App;
