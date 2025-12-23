import React, { useState } from 'react';
import { diagnoseRequest } from '../services/api';

const DebugHeaders = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [currentTest, setCurrentTest] = useState(null);

  const testHeaders = async () => {
    setLoading(true);
    setError(null);
    setCurrentTest('debug/headers');
    const response = await diagnoseRequest('/debug/headers');
    setResult(response);
    setLoading(false);
  };

  const testSimpleEndpoint = async () => {
    setLoading(true);
    setError(null);
    setCurrentTest('test');
    const response = await diagnoseRequest('/test');
    setResult(response);
    setLoading(false);
  };

  const testInventory = async () => {
    setLoading(true);
    setError(null);
    setCurrentTest('inventory');
    try {
      const response = await diagnoseRequest('/inventory');
      setResult(response);
    } catch (err) {
      setError(err.message);
      setResult(null);
    }
    setLoading(false);
  };

  return (
    <div className="p-4 bg-yellow-100 border-2 border-yellow-400 rounded-lg mb-4">
      <h3 className="font-bold mb-3 text-lg">🔍 DIAGNÓSTICO DE HEADERS</h3>
      
      <div className="space-y-2 mb-4">
        <p className="text-sm mb-2">
          <strong>Instrucciones:</strong> Abre la consola (F12) mientras haces click en los botones y observa los logs
        </p>
        
        <button 
          onClick={testHeaders}
          disabled={loading}
          className={`text-white px-4 py-2 rounded mr-2 ${
            currentTest === 'debug/headers' 
              ? 'bg-blue-700' 
              : 'bg-blue-500 hover:bg-blue-600 disabled:bg-gray-400'
          }`}
        >
          {loading && currentTest === 'debug/headers' ? 'Probando...' : 'Test /debug/headers'}
        </button>
        
        <button 
          onClick={testSimpleEndpoint}
          disabled={loading}
          className={`text-white px-4 py-2 rounded mr-2 ${
            currentTest === 'test'
              ? 'bg-purple-700'
              : 'bg-purple-500 hover:bg-purple-600 disabled:bg-gray-400'
          }`}
        >
          {loading && currentTest === 'test' ? 'Probando...' : 'Test /test (sin auth)'}
        </button>
        
        <button 
          onClick={testInventory}
          disabled={loading}
          className={`text-white px-4 py-2 rounded ${
            currentTest === 'inventory'
              ? 'bg-green-700'
              : 'bg-green-500 hover:bg-green-600 disabled:bg-gray-400'
          }`}
        >
          {loading && currentTest === 'inventory' ? 'Probando...' : 'Test /inventory (requiere auth)'}
        </button>
      </div>

      {error && (
        <div className="mt-4 p-3 bg-red-100 border border-red-400 rounded">
          <p className="font-bold text-red-700">❌ Error:</p>
          <p className="text-red-600 text-sm">{error}</p>
        </div>
      )}

      {result && (
        <div className="mt-4 p-3 bg-white border rounded">
          <p className="font-bold mb-2">✅ Resultado ({currentTest}):</p>
          <div className="bg-gray-900 text-green-400 p-2 rounded overflow-auto text-xs font-mono max-h-64">
            <pre>{JSON.stringify(result, null, 2)}</pre>
          </div>
          
          {/* Helper para interpretar resultados */}
          {currentTest === 'debug/headers' && result.authorization && (
            <div className="mt-3 p-2 bg-blue-50 border border-blue-200 rounded text-sm">
              <p className="font-bold text-blue-900">
                {result.authorization.present ? '✅ Authorization PRESENTE' : '❌ Authorization NO PRESENTE'}
              </p>
              {!result.authorization.present && (
                <p className="text-blue-700 mt-1">
                  El Authorization header NO llegó al servidor. Revisa la guía de debugging.
                </p>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default DebugHeaders;
