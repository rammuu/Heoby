import 'package:flutter/material.dart';
import 'package:heoby_mobile/shared/widgets/app_bar/base_app_bar.dart';

class BaseLayout extends StatelessWidget {
  const BaseLayout({super.key, required this.title, required this.children});

  final String title;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          colors: [Color(0xffeeedec), Color(0xfff0e6c6)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
      ),
      child: Scaffold(
        backgroundColor: Colors.transparent,
        appBar: BaseAppBar(title: title),
        body: Padding(
          padding: const EdgeInsets.symmetric(
            horizontal: 16.0,
          ),
          child: CustomScrollView(
            slivers: children.map((widget) => SliverToBoxAdapter(child: widget)).toList(),
          ),
        ),
      ),
    );
  }
}
