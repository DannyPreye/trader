import { useEffect, useRef, useCallback } from 'react';
import { useTradingStore } from '../store';
import type { WSMessage, SubscribeRequest } from '../types';

const WS_URL = 'ws://127.0.0.1:8765/ws';
const RECONNECT_DELAY = 3000;

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<number | null>(null);
  const subscribedSymbolsRef = useRef<string[]>([]);
  
  const { 
    setConnected, 
    setSentiment, 
    addPattern, 
    removePattern, 
    updatePattern,
    setFibLevels,
    addIndicator,
    removeIndicator,
    addBar,
    setBars,
    selectedSymbol,
    settings 
  } = useTradingStore();

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    try {
      wsRef.current = new WebSocket(WS_URL);
      
      wsRef.current.onopen = () => {
        console.log('[WS] Connected to Python sidecar');
        setConnected(true);
        
        // Re-subscribe to previously subscribed symbols
        if (subscribedSymbolsRef.current.length > 0 && wsRef.current) {
          const subscribeMsg: SubscribeRequest = {
            action: 'subscribe',
            symbols: subscribedSymbolsRef.current,
            types: ['bars', 'patterns', 'fib', 'indicators', 'sentiment'],
          };
          wsRef.current.send(JSON.stringify(subscribeMsg));
        }
      };
      
      wsRef.current.onclose = () => {
        console.log('[WS] Disconnected from Python sidecar');
        setConnected(false);
        
        // Attempt reconnection
        reconnectTimeoutRef.current = window.setTimeout(() => {
          console.log('[WS] Attempting reconnection...');
          connect();
        }, RECONNECT_DELAY);
      };
      
      wsRef.current.onerror = (error) => {
        console.error('[WS] WebSocket error:', error);
      };
      
      wsRef.current.onmessage = (event) => {
        try {
          const message: WSMessage = JSON.parse(event.data);
          handleMessage(message);
        } catch (err) {
          console.error('[WS] Failed to parse message:', err);
        }
      };
    } catch (err) {
      console.error('[WS] Failed to connect:', err);
      setConnected(false);
    }
  }, [setConnected]);

  const handleMessage = useCallback((message: WSMessage) => {
    switch (message.type) {
      case 'bar':
        addBar(message.symbol, message.data);
        break;
        
      case 'pattern':
        if (settings.ai_patterns_enabled) {
          addPattern(message.pattern);
        }
        break;
        
      case 'pattern_removed':
        removePattern(message.patternId);
        break;
        
      case 'fib':
        if (settings.ai_patterns_enabled) {
          setFibLevels(message.data);
        }
        break;
        
      case 'fib_removed':
        setFibLevels(null);
        break;
        
      case 'indicator':
        if (settings.ai_indicators_enabled) {
          addIndicator(message.indicator);
        }
        break;
        
      case 'indicator_removed':
        removeIndicator(message.indicatorId);
        break;
        
      case 'sentiment':
        if (settings.sentiment_enabled) {
          setSentiment(message.sentiment.symbol, message.sentiment);
        }
        break;
        
      case 'history':
        setBars(message.symbol, message.bars);
        break;
        
      case 'connection_status':
        setConnected(message.connected);
        break;
        
      case 'error':
        console.error('[WS] Server error:', message.message);
        break;
        
      default:
        console.log('[WS] Unknown message type:', message);
    }
  }, [
    settings, 
    addBar, 
    addPattern, 
    removePattern, 
    updatePattern,
    setFibLevels,
    addIndicator,
    removeIndicator,
    setSentiment,
    setBars,
    setConnected
  ]);

  const subscribe = useCallback((symbols: string[]) => {
    subscribedSymbolsRef.current = symbols;
    
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      const subscribeMsg: SubscribeRequest = {
        action: 'subscribe',
        symbols,
        types: ['bars', 'patterns', 'fib', 'indicators', 'sentiment'],
      };
      wsRef.current.send(JSON.stringify(subscribeMsg));
    }
  }, []);

  const unsubscribe = useCallback((symbols: string[]) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      const unsubscribeMsg: SubscribeRequest = {
        action: 'unsubscribe',
        symbols,
        types: ['bars', 'patterns', 'fib', 'indicators', 'sentiment'],
      };
      wsRef.current.send(JSON.stringify(unsubscribeMsg));
    }
  }, []);

  const sendMessage = useCallback((message: object) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    }
  }, []);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  }, []);

  useEffect(() => {
    connect();
    
    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  // Subscribe to selected symbol changes
  useEffect(() => {
    if (selectedSymbol) {
      subscribe([selectedSymbol]);
    }
  }, [selectedSymbol, subscribe]);

  return {
    subscribe,
    unsubscribe,
    sendMessage,
    disconnect,
    reconnect: connect,
  };
}
