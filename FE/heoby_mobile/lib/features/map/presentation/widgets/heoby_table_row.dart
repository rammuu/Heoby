import 'package:flutter/material.dart';

/// 허수아비 테이블 로우 위젯
class HeobyTableRow extends StatelessWidget {
  const HeobyTableRow({
    super.key,
    required this.name,
    required this.status,
    required this.master,
    required this.date,
  });

  final String name;
  final String status;
  final String master;
  final String date;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
      child: Row(
        children: [
          Expanded(flex: 3, child: Text(name, textAlign: TextAlign.center)),
          Expanded(flex: 2, child: Text(status, textAlign: TextAlign.center)),
          Expanded(flex: 3, child: Text(master, textAlign: TextAlign.center)),
          Expanded(flex: 2, child: Text(date, textAlign: TextAlign.center)),
        ],
      ),
    );
  }
}
