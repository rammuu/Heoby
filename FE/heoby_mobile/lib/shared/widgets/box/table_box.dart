import 'package:flutter/material.dart';

class TableBox extends StatelessWidget {
  const TableBox({super.key, required this.title, required this.child, required this.header});

  final String title;
  final Widget header;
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
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: EdgeInsetsGeometry.symmetric(horizontal: 12, vertical: 18),
            child: Text(title, style: TextStyle(fontSize: 20)),
          ),
          header,
          child,
        ],
      ),
    );
  }
}
