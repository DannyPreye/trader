import { useEffect, useRef, useCallback } from 'react';
import { createChart, IChartApi, ISeriesApi, CandlestickData, LineData, ColorType, CrosshairMode } from 'lightweight-charts';
import { useTradingStore } from '../store';
import type { BarData, Pattern } from '../types';

interface UseChartOptions {
  container: HTMLDivElement | null;
  symbol: string;
}

export function useChart({ container, symbol }: UseChartOptions) {
  const chartRef = useRef<IChartApi | null>(null);
  const candleSeriesRef = useRef<ISeriesApi<'Candlestick'> | null>(null);
  const volumeSeriesRef = useRef<ISeriesApi<'Histogram'> | null>(null);
  const indicatorSeriesRef = useRef<Map<string, ISeriesApi<'Line'>>>(new Map());
  const patternLinesRef = useRef<Map<string, ISeriesApi<'Line'>>>(new Map());
  const fibLinesRef = useRef<ISeriesApi<'Line'>[]>([]);
  
  const { bars, patterns, fibLevels, indicators, settings } = useTradingStore();

  // Initialize chart
  useEffect(() => {
    if (!container) return;

    const chart = createChart(container, {
      layout: {
        background: { type: ColorType.Solid, color: '#1a1a2e' },
        textColor: '#d1d4dc',
        fontFamily: 'IBM Plex Sans, -apple-system, BlinkMacSystemFont, sans-serif',
      },
      grid: {
        vertLines: { color: '#2a2a3e' },
        horzLines: { color: '#2a2a3e' },
      },
      crosshair: {
        mode: CrosshairMode.Normal,
        vertLine: {
          color: '#758696',
          width: 1,
          style: 2,
          labelBackgroundColor: '#2962FF',
        },
        horzLine: {
          color: '#758696',
          width: 1,
          style: 2,
          labelBackgroundColor: '#2962FF',
        },
      },
      rightPriceScale: {
        borderColor: '#2a2a3e',
        scaleMargins: {
          top: 0.1,
          bottom: 0.2,
        },
      },
      timeScale: {
        borderColor: '#2a2a3e',
        timeVisible: true,
        secondsVisible: false,
      },
      handleScroll: {
        mouseWheel: true,
        pressedMouseMove: true,
        horzTouchDrag: true,
        vertTouchDrag: true,
      },
      handleScale: {
        mouseWheel: true,
        pinch: true,
        axisPressedMouseMove: true,
      },
    });

    // Create candlestick series
    const candleSeries = chart.addCandlestickSeries({
      upColor: '#26a69a',
      downColor: '#ef5350',
      borderUpColor: '#26a69a',
      borderDownColor: '#ef5350',
      wickUpColor: '#26a69a',
      wickDownColor: '#ef5350',
    });

    // Create volume series
    const volumeSeries = chart.addHistogramSeries({
      color: '#26a69a',
      priceFormat: {
        type: 'volume',
      },
      priceScaleId: '',
    });
    
    volumeSeries.priceScale().applyOptions({
      scaleMargins: {
        top: 0.85,
        bottom: 0,
      },
    });

    chartRef.current = chart;
    candleSeriesRef.current = candleSeries;
    volumeSeriesRef.current = volumeSeries;

    // Handle resize
    const handleResize = () => {
      if (container) {
        chart.applyOptions({
          width: container.clientWidth,
          height: container.clientHeight,
        });
      }
    };

    window.addEventListener('resize', handleResize);
    handleResize();

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
      chartRef.current = null;
      candleSeriesRef.current = null;
      volumeSeriesRef.current = null;
      indicatorSeriesRef.current.clear();
      patternLinesRef.current.clear();
      fibLinesRef.current = [];
    };
  }, [container]);

  // Update chart data when bars change
  useEffect(() => {
    const symbolBars = bars[symbol];
    if (!symbolBars || !candleSeriesRef.current || !volumeSeriesRef.current) return;

    const candleData: CandlestickData[] = symbolBars.map((bar: BarData) => ({
      time: bar.time as any,
      open: bar.open,
      high: bar.high,
      low: bar.low,
      close: bar.close,
    }));

    const volumeData = symbolBars.map((bar: BarData) => ({
      time: bar.time as any,
      value: bar.volume,
      color: bar.close >= bar.open ? 'rgba(38, 166, 154, 0.5)' : 'rgba(239, 83, 80, 0.5)',
    }));

    candleSeriesRef.current.setData(candleData);
    volumeSeriesRef.current.setData(volumeData);
  }, [bars, symbol]);

  // Draw patterns
  const drawPattern = useCallback((pattern: Pattern) => {
    if (!chartRef.current || !settings.ai_patterns_enabled) return;

    // Remove existing pattern lines
    patternLinesRef.current.forEach((series, key) => {
      if (key.startsWith(pattern.id)) {
        try {
          series.setData([]);
        } catch {}
      }
    });

    const points = pattern.points;
    if (points.length < 2) return;

    // Draw pattern lines based on type
    const colors: Record<string, string> = {
      head_and_shoulders: '#FF6B6B',
      inverse_head_and_shoulders: '#4ECDC4',
      double_top: '#FF6B6B',
      double_bottom: '#4ECDC4',
      ascending_triangle: '#FFE66D',
      descending_triangle: '#95E1D3',
      symmetric_triangle: '#DDA0DD',
      rising_wedge: '#FF6B6B',
      falling_wedge: '#4ECDC4',
      trendline: '#00D9FF',
      channel: '#00FF88',
    };

    const color = colors[pattern.type] || '#00D9FF';

    // Draw connecting lines
    if (points.length >= 2) {
      const lineSeries = chartRef.current.addLineSeries({
        color,
        lineWidth: 2,
        priceLineVisible: false,
        lastValueVisible: false,
      });

      const lineData: LineData[] = points.map((p) => ({
        time: p.time as any,
        value: p.price,
      }));

      lineSeries.setData(lineData);
      patternLinesRef.current.set(pattern.id + '_line', lineSeries);

      // Draw markers at swing points
      points.forEach((point, index) => {
        if (point.type !== 'breakout') {
          const markerSeries = chartRef.current!.addLineSeries({
            color,
            lineWidth: 1,
            pointMarkersVisible: true,
            priceLineVisible: false,
            lastValueVisible: false,
          });
          markerSeries.setData([{ time: point.time as any, value: point.price }]);
          patternLinesRef.current.set(`${pattern.id}_point_${index}`, markerSeries);
        }
      });

      // Draw breakout level if exists
      if (pattern.breakoutPrice && pattern.breakoutTime) {
        const breakoutSeries = chartRef.current!.addLineSeries({
          color: '#FF00FF',
          lineWidth: 2,
          lineStyle: 2,
          priceLineVisible: false,
          lastValueVisible: false,
        });
        breakoutSeries.setData([
          { time: pattern.breakoutTime as any, value: pattern.breakoutPrice },
          { time: points[points.length - 1].time as any, value: pattern.breakoutPrice },
        ]);
        patternLinesRef.current.set(`${pattern.id}_breakout`, breakoutSeries);
      }
    }
  }, [settings.ai_patterns_enabled]);

  // Update patterns
  useEffect(() => {
    if (!chartRef.current) return;

    // Clear old pattern lines
    patternLinesRef.current.forEach((series) => {
      try {
        series.setData([]);
      } catch {}
    });
    patternLinesRef.current.clear();

    // Draw current patterns
    patterns.forEach((pattern) => {
      if (pattern.symbol === symbol) {
        drawPattern(pattern);
      }
    });
  }, [patterns, symbol, drawPattern]);

  // Draw Fibonacci levels
  useEffect(() => {
    if (!chartRef.current || !fibLevels || !settings.ai_patterns_enabled) {
      // Clear existing fib lines
      fibLinesRef.current.forEach((series) => {
        try {
          series.setData([]);
        } catch {}
      });
      fibLinesRef.current = [];
      return;
    }

    const { start, end, levels } = fibLevels;

    // Draw trend line
    const trendSeries = chartRef.current.addLineSeries({
      color: fibLevels.trend === 'up' ? '#26a69a' : '#ef5350',
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
    });
    trendSeries.setData([
      { time: start.time as any, value: start.price },
      { time: end.time as any, value: end.price },
    ]);
    fibLinesRef.current.push(trendSeries);

    // Draw Fibonacci retracement levels
    levels.forEach((level) => {
      const fibSeries = chartRef.current!.addLineSeries({
        color: '#FFE66D',
        lineWidth: 1,
        lineStyle: 1,
        priceLineVisible: false,
        lastValueVisible: false,
      });
      fibSeries.setData([
        { time: start.time as any, value: level.price },
        { time: end.time as any, value: level.price },
      ]);
      fibLinesRef.current.push(fibSeries);
    });
  }, [fibLevels, settings.ai_patterns_enabled]);

  // Draw indicators
  useEffect(() => {
    if (!chartRef.current || !settings.ai_indicators_enabled) return;

    // Remove old indicator series
    indicatorSeriesRef.current.forEach((series, id) => {
      if (!indicators.find(i => i.id === id)) {
        try {
          series.setData([]);
        } catch {}
        indicatorSeriesRef.current.delete(id);
      }
    });

    // Add/update indicators
    indicators.forEach((indicator) => {
      if (indicator.symbol !== symbol) return;

      let series = indicatorSeriesRef.current.get(indicator.id);
      
      if (!series) {
        series = chartRef.current!.addLineSeries({
          color: indicator.color,
          lineWidth: 2,
          priceLineVisible: false,
          lastValueVisible: true,
          title: indicator.name,
        });
        indicatorSeriesRef.current.set(indicator.id, series);
      }

      const lineData: LineData[] = indicator.data.map((d) => ({
        time: d.time as any,
        value: d.value,
      }));

      series.setData(lineData);
    });
  }, [indicators, symbol, settings.ai_indicators_enabled]);

  return {
    chart: chartRef.current,
    candleSeries: candleSeriesRef.current,
    volumeSeries: volumeSeriesRef.current,
    drawPattern,
  };
}
