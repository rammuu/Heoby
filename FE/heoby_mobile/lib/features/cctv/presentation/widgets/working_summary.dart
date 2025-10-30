import 'package:flutter/material.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';

class WorkingSummary extends StatelessWidget {
  const WorkingSummary({super.key, required this.value});

  final int value;

  @override
  Widget build(BuildContext context) {
    return BaseBox(
      title: '작업 중',
      child: _WorkingSummaryValue(value: value),
    );
  }
}

Widget _WorkingSummaryValue({required int value}) {
  return Text('${value.toString()} 명', style: TextStyle(fontSize: 36));
}
