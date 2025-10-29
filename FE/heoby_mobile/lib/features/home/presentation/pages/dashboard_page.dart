import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/shared/widgets/layout/base_layout.dart';

class DashboardPage extends ConsumerWidget {
  const DashboardPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return BaseLayout(title: '허비', children: []);

    // Scaffold(
    //   appBar: AppBar(title: const Text('Heoby Mobile')),
    //   body: Center(
    //     child: Column(
    //       mainAxisAlignment: MainAxisAlignment.center,
    //       children: [
    //         const Text('Welcome to Heoby Mobile!', style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
    //         const SizedBox(height: 16),
    //         const Text('Flutter + Riverpod + Clean Architecture', style: TextStyle(fontSize: 16, color: Colors.grey)),
    //         const SizedBox(height: 32),
    //         ElevatedButton(
    //           onPressed: () {
    //             // TODO: Add navigation or action
    //           },
    //           child: const Text('Get Started'),
    //         ),
    //       ],
    //     ),
    //   ),
    // );
  }
}
