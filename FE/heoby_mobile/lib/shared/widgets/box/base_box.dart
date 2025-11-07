import 'package:flutter/material.dart';
import 'package:heoby_mobile/core/theme/theme.dart';

class BaseBox extends StatelessWidget {
  const BaseBox({super.key, required this.title, required this.child});

  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(24.0),
        color: Colors.white,
        boxShadow: const [
          BoxShadow(color: Color.fromRGBO(0, 0, 0, 0.10), offset: Offset(0, 4), blurRadius: 6, spreadRadius: -1),
          BoxShadow(color: Color.fromRGBO(0, 0, 0, 0.10), offset: Offset(0, 2), blurRadius: 4, spreadRadius: -2),
        ],
      ),
      child: Column(
        children: [
          Container(
            width: double.infinity,
            margin: EdgeInsets.only(top: 24),
            decoration: BoxDecoration(color: Color(0xffF7F4ED)),
            child: Padding(
              padding: EdgeInsetsGeometry.all(12),
              child: Text(title, style: context.textTheme.headlineMedium),
            ),
          ),
          child,
        ],
      ),
    );
  }
}
