import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../models/market_mover.dart';
import '../models/market_price.dart';
import '../repositories/market_repository.dart';
import 'dependency_providers.dart';
import 'location_provider.dart';
import 'profile_provider.dart';

class MarketState {
  const MarketState({
    required this.crop,
    required this.district,
    this.commodities = const <String>[
      'Wheat',
      'Rice Basmati Super (New)',
      'Rice (IRRI)',
      'Maize',
      'Potato Fresh',
      'Potato Store',
      'Onion',
      'Tomato',
      'Seed Cotton(Phutti)',
      'Sugarcane',
      'Gram Black Bareek',
      'Moong',
    ],
    this.price,
    this.movers = const <MarketMover>[],
    this.history = const <Map<String, dynamic>>[],
  });

  final String crop;
  final String district;
  final List<String> commodities;
  final MarketPrice? price;
  final List<MarketMover> movers;
  final List<Map<String, dynamic>> history;
}

class MarketNotifier extends AsyncNotifier<MarketState> {
  MarketRepository get _repository => ref.read(marketRepositoryProvider);

  @override
  Future<MarketState> build() async {
    String district = 'Lahore';
    String selectedCrop = 'Wheat';

    try {
      final locDistrict = ref.watch(locationProvider.select((s) => s.location.district));
      if (locDistrict.isNotEmpty) district = locDistrict;
    } catch (_) {}

    try {
      final prof = ref.read(profileProvider).value;
      if (prof?.district != null && prof!.district!.isNotEmpty) {
        district = prof.district!;
      }
      if (prof?.crop != null && prof!.crop!.isNotEmpty) {
        selectedCrop = prof.crop!;
      }
    } catch (_) {}

    final commodities = await _repository.getCommodities();
    if (commodities.isNotEmpty && !commodities.contains(selectedCrop)) {
      final match = commodities.where((c) => c.toLowerCase().contains(selectedCrop.toLowerCase())).firstOrNull;
      selectedCrop = match ?? commodities.first;
    }

    final price = await _repository.getSummary(crop: selectedCrop, district: district);
    final movers = await _repository.getMovers();
    final history = await _repository.getHistory(crop: selectedCrop, district: district);

    return MarketState(
      crop: selectedCrop,
      district: district,
      commodities: commodities.isNotEmpty ? commodities : const <String>[
        'Wheat',
        'Rice Basmati Super (New)',
        'Rice (IRRI)',
        'Maize',
        'Potato Fresh',
        'Potato Store',
        'Onion',
        'Tomato',
        'Seed Cotton(Phutti)',
        'Sugarcane',
        'Gram Black Bareek',
        'Moong',
      ],
      price: price,
      movers: movers,
      history: history,
    );
  }

  Future<void> selectCommodity(String crop, {String district = 'Lahore'}) async {
    state = const AsyncLoading<MarketState>();
    state = await AsyncValue.guard<MarketState>(() async {
      final commodities = state.value?.commodities ?? await _repository.getCommodities();
      final price = await _repository.getLatest(commodity: crop, market: district);
      final movers = state.value?.movers ?? await _repository.getMovers();
      final history = await _repository.getHistory(crop: crop, district: district);
      return MarketState(
        crop: crop,
        district: district,
        commodities: commodities,
        price: price,
        movers: movers,
        history: history,
      );
    });
  }

  Future<void> load({required String crop, required String district}) async {
    state = const AsyncLoading<MarketState>();
    state = await AsyncValue.guard<MarketState>(() async {
      final commodities = state.value?.commodities ?? await _repository.getCommodities();
      final price = await _repository.getSummary(crop: crop, district: district);
      final movers = await _repository.getMovers();
      final history = await _repository.getHistory(crop: crop, district: district);
      return MarketState(
        crop: crop,
        district: district,
        commodities: commodities,
        price: price,
        movers: movers,
        history: history,
      );
    });
  }

  Future<void> refresh() async {
    final current = state.value;
    if (current == null) return;
    await selectCommodity(current.crop, district: current.district);
  }
}

final marketProvider = AsyncNotifierProvider<MarketNotifier, MarketState>(
  MarketNotifier.new,
);
