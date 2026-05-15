import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:fl_chart/fl_chart.dart';
import '../services/api_service.dart';
import '../services/websocket_service.dart';

final aggregatedDataProvider = StateNotifierProvider<AggregatedDataNotifier, List<Map<String, dynamic>>>(
  (ref) => AggregatedDataNotifier(),
);

class AggregatedDataNotifier extends StateNotifier<List<Map<String, dynamic>>> {
  AggregatedDataNotifier() : super([]) {
    // Initialize with empty list
    state = [];
  }

  void addAggregation(Map<String, dynamic> aggregation) {
    state = [aggregation, ...state].take(100).toList();
  }

  void clear() {
    state = [];
  }
}

final websocketServiceProvider = Provider<WebsocketService>((ref) {
  return WebsocketService();
});

class HomeScreen extends ConsumerStatefulWidget {
  const HomeScreen({super.key});

  @override
  ConsumerState<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends ConsumerState<HomeScreen> {
  @override
  void initState() {
    super.initState();
    // Connect to WebSocket after first frame
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final wsService = ref.read(websocketServiceProvider);
      wsService.connect();
      wsService.stream.listen((data) {
        ref.read(aggregatedDataProvider.notifier).addAggregation(data);
      });
    });
  }

  @override
  void dispose() {
    ref.read(websocketServiceProvider).disconnect();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final aggregatedData = ref.watch(aggregatedDataProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Live Metrics'),
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
        actions: [
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: () => Navigator.pushNamed(context, '/settings'),
          ),
        ],
      ),
      body: aggregatedData.isEmpty
          ? const Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  CircularProgressIndicator(),
                  SizedBox(height: 16),
                  Text('Waiting for data...'),
                ],
              ),
            )
          : Padding(
              padding: const EdgeInsets.all(16.0),
              child: LineChart(
                LineChartData(
                  gridData: FlGridData(show: true),
                  titlesData: FlTitlesData(
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        getTitlesWidget: (value, meta) {
                          final index = value.toInt();
                          if (index >= 0 && index < aggregatedData.length) {
                            final time = aggregatedData[index]['window_start'] as String;
                            final timeStr = time.substring(11, 19); // HH:MM:SS
                            return Text(timeStr, style: const TextStyle(fontSize: 10));
                          }
                          return const Text('');
                        },
                      ),
                    ),
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(showTitles: true),
                    ),
                    topTitles: AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    rightTitles: AxisTitles(sideTitles: SideTitles(showTitles: false)),
                  ),
                  borderData: FlBorderData(show: true),
                  lineBarsData: [
                    LineChartBarData(
                      spots: aggregatedData
                          .asMap()
                          .entries
                          .map((entry) => FlSpot(entry.key.toDouble(), entry.value['avg_value'].toDouble()))
                          .toList(),
                      isCurved: true,
                      color: Colors.blue,
                      barWidth: 3,
                      belowBarData: BarAreaData(show: false),
                      dotData: FlDotData(show: true),
                    ),
                  ],
                  minX: 0,
                  maxX: (aggregatedData.length - 1).toDouble(),
                  minY: aggregatedData.map((e) => e['avg_value'] as double).reduce((a, b) => a < b ? a : b) - 1,
                  maxY: aggregatedData.map((e) => e['avg_value'] as double).reduce((a, b) => a > b ? a : b) + 1,
                ),
              ),
            ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => Navigator.pushNamed(context, '/detail'),
        child: const Icon(Icons.bar_chart),
      ),
    );
  }
}
