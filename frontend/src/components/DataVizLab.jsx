import { useState, useMemo } from 'react';

const PLOT_TYPES = [
  { id: 'pie', label: 'Pie Chart', reqY: false, code: 'plt.pie(x)\nplt.show()' },
  { id: 'scatter', label: 'Scatter Plot', reqY: true, code: 'plt.scatter(x, y)\nplt.show()' },
  { id: 'plot', label: 'Line Plot (Basic)', reqY: true, code: 'plt.plot(x, y)\nplt.show()' },
  { id: 'plot_rx', label: 'Plot (Red X)', reqY: true, fmt: 'rx', code: "plt.plot(x, y, 'rx')\nplt.show()" },
  { id: 'plot_rs', label: 'Plot (Red Squares)', reqY: true, fmt: 'rs--', code: "plt.plot(x, y, 'rs--')\nplt.show()" },
  { id: 'plot_bo', label: 'Plot (Blue Dots)', reqY: true, fmt: 'bo', code: "plt.plot(x, y, 'bo')\nplt.show()" },
  { id: 'hist', label: 'Histogram', reqY: false, code: 'plt.hist(x)\nplt.show()' },
  { id: 'boxplot', label: 'Boxplot', reqY: false, code: 'plt.boxplot(x)\nplt.show()' },
  { id: 'subplot_demo', label: 'Subplot Demo', reqY: true, code: "plt.subplot(1, 2, 1)\nplt.plot(x, y, 'r--')\nplt.subplot(1, 2, 2)\nplt.hist(y)\nplt.show()" },
];

export default function DataVizLab() {
  const [selectedPlot, setSelectedPlot] = useState(PLOT_TYPES[1]); // Default scatter
  const [xInput, setXInput] = useState('1, 2, 3, 4, 5');
  const [yInput, setYInput] = useState('2, 4, 6, 8, 10');
  
  const [imageSrc, setImageSrc] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const parseArray = (str) => {
    try {
      return str.split(',').map(s => parseFloat(s.trim())).filter(n => !isNaN(n));
    } catch {
      return [];
    }
  };

  const handleRun = async () => {
    setError('');
    const xData = parseArray(xInput);
    const yData = selectedPlot.reqY ? parseArray(yInput) : undefined;

    if (xData.length === 0) {
      setError('Por favor ingresa datos numéricos válidos en X.');
      return;
    }
    if (selectedPlot.reqY && yData.length === 0) {
      setError('Por favor ingresa datos numéricos válidos en Y.');
      return;
    }
    if (selectedPlot.reqY && xData.length !== yData.length && !selectedPlot.id.includes('subplot')) {
      setError('X e Y deben tener la misma cantidad de elementos.');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/plot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          plot_type: selectedPlot.id.split('_')[0], // e.g. plot_rx -> plot
          x_data: xData,
          y_data: yData,
          fmt: selectedPlot.fmt
        })
      });

      const data = await response.json();
      if (data.status === 'ok') {
        setImageSrc(`data:image/png;base64,${data.image}`);
      } else {
        setError(data.message || 'Error al generar el gráfico.');
      }
    } catch (err) {
      setError('Error de conexión con el servidor.');
    } finally {
      setLoading(false);
    }
  };

  const dynamicCode = useMemo(() => {
    const lines = [];
    lines.push('import matplotlib.pyplot as plt');
    lines.push(`\nx = [${xInput}]`);
    if (selectedPlot.reqY) {
      lines.push(`y = [${yInput}]`);
    }
    lines.push(`\n${selectedPlot.code}`);
    return lines.join('\n');
  }, [xInput, yInput, selectedPlot]);

  return (
    <div className="flex w-full h-full text-text bg-app">
      {/* Left Sidebar: Options & Forms */}
      <div className="w-80 border-r border-border bg-surface flex flex-col p-4 gap-6 overflow-y-auto">
        <div>
          <h2 className="font-ui text-lg font-bold mb-3 text-txt-bright flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-accent2"></div>
            Tipo de Gráfico
          </h2>
          <div className="flex flex-col gap-2">
            {PLOT_TYPES.map(plot => (
              <button
                key={plot.id}
                onClick={() => { setSelectedPlot(plot); setError(''); setImageSrc(null); }}
                className={`text-left px-3 py-2 rounded-md font-mono text-sm transition-colors ${
                  selectedPlot.id === plot.id
                    ? 'bg-accent2/20 text-accent2 border border-accent2/50'
                    : 'bg-surface2 text-txt-dim hover:bg-border border border-transparent'
                }`}
              >
                {plot.label}
              </button>
            ))}
          </div>
        </div>

        <div>
          <h2 className="font-ui text-lg font-bold mb-3 text-txt-bright flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-accent2"></div>
            Ingreso de Datos
          </h2>
          <div className="flex flex-col gap-4">
            <div className="flex flex-col gap-1">
              <label className="text-xs font-mono text-txt-dim">Datos X (separados por coma)</label>
              <textarea
                value={xInput}
                onChange={(e) => setXInput(e.target.value)}
                className="bg-app border border-border rounded p-2 text-sm font-mono text-text focus:outline-none focus:border-accent2 resize-none h-20"
                placeholder="Ej: 1, 2, 3, 4"
              />
            </div>
            
            {selectedPlot.reqY && (
              <div className="flex flex-col gap-1">
                <label className="text-xs font-mono text-txt-dim">Datos Y (separados por coma)</label>
                <textarea
                  value={yInput}
                  onChange={(e) => setYInput(e.target.value)}
                  className="bg-app border border-border rounded p-2 text-sm font-mono text-text focus:outline-none focus:border-accent2 resize-none h-20"
                  placeholder="Ej: 10, 20, 30, 40"
                />
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Main Area: Code and Result */}
      <div className="flex-1 flex flex-col p-6 gap-6 bg-[#0a0a0a] overflow-y-auto">
        {/* Code Block area (simulating Jupyter cell) */}
        <div className="bg-[#1e1e1e] border border-[#333] rounded-md overflow-hidden shadow-lg max-w-4xl mx-auto w-full">
          {/* Cell Header */}
          <div className="bg-[#2d2d2d] px-4 py-2 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-xs font-mono text-gray-400">Python 3 (Matplotlib)</span>
            </div>
            <button
              onClick={handleRun}
              disabled={loading}
              className={`flex items-center gap-2 px-4 py-1.5 rounded text-sm font-bold font-ui transition-colors ${
                loading ? 'bg-gray-600 text-gray-400' : 'bg-green-600 hover:bg-green-500 text-white shadow-md'
              }`}
            >
              {loading ? (
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" /></svg>
              )}
              {loading ? 'Ejecutando...' : 'Ejecutar Celda'}
            </button>
          </div>
          
          {/* Code display */}
          <div className="p-4 bg-[#1e1e1e]">
            <pre className="font-mono text-sm text-[#d4d4d4] leading-relaxed">
              <code>{dynamicCode}</code>
            </pre>
          </div>
        </div>

        {/* Error message */}
        {error && (
          <div className="max-w-4xl mx-auto w-full bg-red-900/30 border border-red-500/50 text-red-200 px-4 py-3 rounded-md font-mono text-sm">
            {error}
          </div>
        )}

        {/* Output area */}
        <div className="max-w-4xl mx-auto w-full">
          {imageSrc ? (
            <div className="bg-white p-4 rounded-md shadow-lg inline-block border border-gray-200">
              <img src={imageSrc} alt="Generado por Matplotlib" className="max-w-full h-auto" />
            </div>
          ) : (
            <div className="h-64 border-2 border-dashed border-gray-700 rounded-md flex items-center justify-center text-gray-500 font-mono text-sm">
              [ Output de la celda aparecerá aquí ]
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
