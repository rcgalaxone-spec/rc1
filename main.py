#import 'package:flutter/material.dart';
import 'dart:async';
import 'dart:math';

// --- CONFIGURACIÓN DEL EA (Traducción exacta de tus inputs MQL5) ---
class EAConfiguration {
  static const double lotSize = 0.01;
  static const int rsiPeriod = 7;
  static const double buyLevel = 35.0;
  static const double sellLevel = 65.0;
  static const int stopLossPoints = 50;
  static const int takeProfitPoints = 75;
  static const int maxOpenPositions = 3;
  static const int minEntryDistancePoints = 30;
  static const double profitTargetMoney = 5.0;
  static const bool useGlobalStopLoss = true;
  static const double globalStopLossPercent = 5.0;
  
  // Filtro de tendencia (simplificado para demo, se puede añadir EMA)
  static const bool useTrendFilter = false; 
}

void main() {
  runApp(const DerivScalperApp());
}

class DerivScalperApp extends StatelessWidget {
  const DerivScalperApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'RSI Scalping EA',
      theme: ThemeData.dark().copyWith(
        primaryColor: Colors.blueGrey[900],
        scaffoldBackgroundColor: Colors.black,
      ),
      home: const ScalpingDashboard(),
    );
  }
}

class ScalpingDashboard extends StatefulWidget {
  const ScalpingDashboard({super.key});

  @override
  State<ScalpingDashboard> createState() => _ScalpingDashboardState();
}

class _ScalpingDashboardState extends State<ScalpingDashboard> {
  String _status = "Iniciando...";
  String _lastSignal = "--";
  double _currentRSI = 0.0;
  double _balance = 1000.0; // Simulado
  List<String> _logs = [];
  Timer? _timer;
  int _tickCount = 0;

  // Simulador de mercado (en producción, esto vendría de MetaTrader via plugin)
  final Random _random = Random();
  double _currentPrice = 1.1000; 

  @override
  void initState() {
    super.initState();
    _startEngine();
  }

  void _startEngine() {
    _addLog("EA Iniciado en M1");
    _timer = Timer.periodic(Duration(seconds: 2), (timer) {
      _processTick();
    });
  }

  void _processTick() {
    // 1. Simular nuevo precio (Tick)
    _currentPrice += (_random.nextDouble() - 0.5) * 0.0005;
    
    // 2. Calcular RSI (Lógica simplificada basada en ticks recientes)
    // En una app real, leeríamos el historial de precios reales de MT5
    _tickCount++;
    // Simulación de oscilación del RSI para demostración
    double simulatedRSI = sin(_tickCount / 10.0) * 30 + 50; 
    
    setState(() {
      _currentRSI = simulatedRSI;
      
      // 3. Lógica de Entrada (Igual que tu EA)
      if (_currentRSI < EAConfiguration.buyLevel) {
        _handleSignal("BUY", _currentRSI);
      } else if (_currentRSI > EAConfiguration.sellLevel) {
        _handleSignal("SELL", _currentRSI);
      } else {
        _lastSignal = "NEUTRO";
      }
      
      _status = "M1 Activo | Precio: ${_currentPrice.toStringAsFixed(5)}";
    });
  }

  void _handleSignal(String type, double rsiVal) {
    _lastSignal = "$type @ ${rsiVal.toStringAsFixed(1)}";
    _addLog("Señal detectada: $type (RSI: ${rsiVal.toStringAsFixed(1)})");
    
    // Aquí iría la conexión real con MT5:
    // metaTrader.placeOrder(type, EAConfiguration.lotSize, ...);
    
    // Simulación visual de ejecución
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Órden enviada: $type'), backgroundColor: type == 'BUY' ? Colors.green : Colors.red)
    );
  }

  void _addLog(String msg) {
    if (mounted) {
      setState(() {
        _logs.add("${DateTime.now().toString().substring(11, 19)}: $msg");
        if (_logs.length > 20) _logs.removeAt(0);
      });
    }
}

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Deriv M1 Scalper v4.0')),
      body: Padding(
        padding: const EdgeInsets.all(8.0),
        child: Column(
          children: [
            // Panel de Estado
            Card(
              color: Colors.grey[900],
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text("Estado: $_status", style: TextStyle(color: Colors.white)),
                    SizedBox(height: 10),
                    Text("Última Señal: $_lastSignal", 
                         style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: _lastSignal.contains("BUY") ? Colors.green : (_lastSignal.contains("SELL") ? Colors.red : Colors.yellow))),
                    SizedBox(height: 10),
                    LinearProgressIndicator(value: _currentRSI / 100, backgroundColor: Colors.grey, valueColor: AlwaysStoppedAnimation<Color>(_currentRSI < 35 ? Colors.green : (_currentRSI > 65 ? Colors.red : Colors.yellow))),
                    Text("RSI Actual: ${_currentRSI.toStringAsFixed(2)}", style: TextStyle(color: Colors.white)),
                  ],
                ),
              ),
            ),
            
            SizedBox(height: 10),
            
            // Logs del EA
            Expanded(
              child: ListView.builder(
                itemCount: _logs.length,
                itemBuilder: (context, index) {
                  return ListTile(
                    title: Text(_logs[_logs.length - 1 - index], style: TextStyle(fontSize: 12, fontFamily: 'monospace')),
                  );
                },
              ),
            ),
            
            // Botón de Control
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                ElevatedButton(onPressed: () => _addLog("Pausado"), child: Text("Pausar")),
                ElevatedButton(onPressed: () => _addLog("Reanudado"), child: Text("Reanudar")),
                ElevatedButton(onPressed: () { 
                   setState(() { _logs.clear(); });
                }, child: Text("Limpiar"))
              ],
            )
          ],
        ),
      ),
    );
  }
  
  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }
}