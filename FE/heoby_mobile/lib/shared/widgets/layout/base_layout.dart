import 'package:flutter/material.dart';
import 'package:heoby_mobile/shared/widgets/bottom_nav_bar/bottom_nav_bar.dart';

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
        appBar: AppBar(
          title: Text(title, style: TextStyle(color: Colors.black)),
          backgroundColor: Colors.transparent,
        ),
        body: Padding(
          padding: const EdgeInsets.all(16.0),
          child: CustomScrollView(slivers: [...children.map((widget) => SliverToBoxAdapter(child: widget))]),
        ),
        bottomNavigationBar: BottomNavBar(),
      ),
    );
  }
}
