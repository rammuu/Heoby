import 'package:flutter/material.dart';
import 'package:heoby_mobile/core/theme/app_theme.dart';

class TableBox extends StatelessWidget {
  const TableBox({super.key, required this.title, required this.child, required this.header});

  final String title;
  final List<String> header;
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
            child: Text(title, style: context.textTheme.headlineMedium),
          ),
          if (header.isNotEmpty)
            Container(
              width: double.infinity,
              decoration: BoxDecoration(color: Color(0xffF7F4ED)),
              padding: EdgeInsets.symmetric(vertical: 12, horizontal: 16),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children: header
                    .map(
                      (h) => Expanded(
                        child: Text(h, textAlign: TextAlign.center),
                      ),
                    )
                    .toList(),
              ),
            ),
          // header,
          child,
        ],
      ),
    );
  }
}
