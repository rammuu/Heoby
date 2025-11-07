// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'webrtc_provider.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

String _$webrtcServiceHash() => r'3235348f1ff2f65f9a394d83dbe1e151e930e1fe';

/// WebRTC 서비스 Provider
///
/// Copied from [webrtcService].
@ProviderFor(webrtcService)
final webrtcServiceProvider = AutoDisposeProvider<WebRTCService>.internal(
  webrtcService,
  name: r'webrtcServiceProvider',
  debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
      ? null
      : _$webrtcServiceHash,
  dependencies: null,
  allTransitiveDependencies: null,
);

@Deprecated('Will be removed in 3.0. Use Ref instead')
// ignore: unused_element
typedef WebrtcServiceRef = AutoDisposeProviderRef<WebRTCService>;
String _$cctvStreamHash() => r'bfb5d118739140b02ef36df5fc42423faa78df35';

/// Copied from Dart SDK
class _SystemHash {
  _SystemHash._();

  static int combine(int hash, int value) {
    // ignore: parameter_assignments
    hash = 0x1fffffff & (hash + value);
    // ignore: parameter_assignments
    hash = 0x1fffffff & (hash + ((0x0007ffff & hash) << 10));
    return hash ^ (hash >> 6);
  }

  static int finish(int hash) {
    // ignore: parameter_assignments
    hash = 0x1fffffff & (hash + ((0x03ffffff & hash) << 3));
    // ignore: parameter_assignments
    hash = hash ^ (hash >> 11);
    return 0x1fffffff & (hash + ((0x00003fff & hash) << 15));
  }
}

/// CCTV 스트림 Provider
///
/// Copied from [cctvStream].
@ProviderFor(cctvStream)
const cctvStreamProvider = CctvStreamFamily();

/// CCTV 스트림 Provider
///
/// Copied from [cctvStream].
class CctvStreamFamily extends Family<AsyncValue<MediaStream>> {
  /// CCTV 스트림 Provider
  ///
  /// Copied from [cctvStream].
  const CctvStreamFamily();

  /// CCTV 스트림 Provider
  ///
  /// Copied from [cctvStream].
  CctvStreamProvider call(int cctvId) {
    return CctvStreamProvider(cctvId);
  }

  @override
  CctvStreamProvider getProviderOverride(
    covariant CctvStreamProvider provider,
  ) {
    return call(provider.cctvId);
  }

  static const Iterable<ProviderOrFamily>? _dependencies = null;

  @override
  Iterable<ProviderOrFamily>? get dependencies => _dependencies;

  static const Iterable<ProviderOrFamily>? _allTransitiveDependencies = null;

  @override
  Iterable<ProviderOrFamily>? get allTransitiveDependencies =>
      _allTransitiveDependencies;

  @override
  String? get name => r'cctvStreamProvider';
}

/// CCTV 스트림 Provider
///
/// Copied from [cctvStream].
class CctvStreamProvider extends AutoDisposeStreamProvider<MediaStream> {
  /// CCTV 스트림 Provider
  ///
  /// Copied from [cctvStream].
  CctvStreamProvider(int cctvId)
    : this._internal(
        (ref) => cctvStream(ref as CctvStreamRef, cctvId),
        from: cctvStreamProvider,
        name: r'cctvStreamProvider',
        debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
            ? null
            : _$cctvStreamHash,
        dependencies: CctvStreamFamily._dependencies,
        allTransitiveDependencies: CctvStreamFamily._allTransitiveDependencies,
        cctvId: cctvId,
      );

  CctvStreamProvider._internal(
    super._createNotifier, {
    required super.name,
    required super.dependencies,
    required super.allTransitiveDependencies,
    required super.debugGetCreateSourceHash,
    required super.from,
    required this.cctvId,
  }) : super.internal();

  final int cctvId;

  @override
  Override overrideWith(
    Stream<MediaStream>? Function(CctvStreamRef provider) create,
  ) {
    return ProviderOverride(
      origin: this,
      override: CctvStreamProvider._internal(
        (ref) => create(ref as CctvStreamRef),
        from: from,
        name: null,
        dependencies: null,
        allTransitiveDependencies: null,
        debugGetCreateSourceHash: null,
        cctvId: cctvId,
      ),
    );
  }

  @override
  AutoDisposeStreamProviderElement<MediaStream> createElement() {
    return _CctvStreamProviderElement(this);
  }

  @override
  bool operator ==(Object other) {
    return other is CctvStreamProvider && other.cctvId == cctvId;
  }

  @override
  int get hashCode {
    var hash = _SystemHash.combine(0, runtimeType.hashCode);
    hash = _SystemHash.combine(hash, cctvId.hashCode);

    return _SystemHash.finish(hash);
  }
}

@Deprecated('Will be removed in 3.0. Use Ref instead')
// ignore: unused_element
mixin CctvStreamRef on AutoDisposeStreamProviderRef<MediaStream> {
  /// The parameter `cctvId` of this provider.
  int get cctvId;
}

class _CctvStreamProviderElement
    extends AutoDisposeStreamProviderElement<MediaStream>
    with CctvStreamRef {
  _CctvStreamProviderElement(super.provider);

  @override
  int get cctvId => (origin as CctvStreamProvider).cctvId;
}

String _$webrtcConnectionHash() => r'205e75ede2b0bfe09dc75b64393b598c2502f1af';

/// WebRTC 연결 상태
///
/// Copied from [WebrtcConnection].
@ProviderFor(WebrtcConnection)
final webrtcConnectionProvider =
    AutoDisposeNotifierProvider<WebrtcConnection, RTCStatus>.internal(
      WebrtcConnection.new,
      name: r'webrtcConnectionProvider',
      debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
          ? null
          : _$webrtcConnectionHash,
      dependencies: null,
      allTransitiveDependencies: null,
    );

typedef _$WebrtcConnection = AutoDisposeNotifier<RTCStatus>;
String _$connectedCctvHash() => r'3a627f27f7c04603f5a6e252bb0b6176d7603761';

/// 현재 연결된 CCTV ID
///
/// Copied from [ConnectedCctv].
@ProviderFor(ConnectedCctv)
final connectedCctvProvider =
    AutoDisposeNotifierProvider<ConnectedCctv, int?>.internal(
      ConnectedCctv.new,
      name: r'connectedCctvProvider',
      debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
          ? null
          : _$connectedCctvHash,
      dependencies: null,
      allTransitiveDependencies: null,
    );

typedef _$ConnectedCctv = AutoDisposeNotifier<int?>;
// ignore_for_file: type=lint
// ignore_for_file: subtype_of_sealed_class, invalid_use_of_internal_member, invalid_use_of_visible_for_testing_member, deprecated_member_use_from_same_package
