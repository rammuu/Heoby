import 'package:flutter/material.dart';

enum StatColor { red, yellow, green, blue, gray }

class StatItem {
  final IconData icon;
  final String label;
  final int value;
  final StatColor color;

  const StatItem({
    required this.icon,
    required this.label,
    required this.value,
    required this.color,
  });
}

class StatsBar extends StatelessWidget {
  const StatsBar({super.key, required this.items});

  final List<StatItem> items;

  Color _getIconBgColor(StatColor color) {
    switch (color) {
      case StatColor.red:
        return Colors.red.shade100;
      case StatColor.yellow:
        return Colors.yellow.shade100;
      case StatColor.green:
        return Colors.green.shade100;
      case StatColor.blue:
        return Colors.blue.shade100;
      case StatColor.gray:
        return Colors.grey.shade100;
    }
  }

  Color _getIconColor(StatColor color) {
    switch (color) {
      case StatColor.red:
        return Colors.red.shade600;
      case StatColor.yellow:
        return Colors.yellow.shade700;
      case StatColor.green:
        return Colors.green.shade600;
      case StatColor.blue:
        return Colors.blue.shade600;
      case StatColor.gray:
        return Colors.grey.shade600;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.shade100),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 4,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: LayoutBuilder(
        builder: (context, constraints) {
          // 화면 크기에 따라 열 개수 조정
          final isSmall = constraints.maxWidth < 600;
          return GridView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
              crossAxisCount: isSmall ? 2 : 4,
              childAspectRatio: isSmall ? 1.5 : 2.5,
              crossAxisSpacing: 1,
              mainAxisSpacing: 1,
            ),
            itemCount: items.length,
            itemBuilder: (context, index) {
              final item = items[index];
              return Container(
                decoration: BoxDecoration(
                  border: Border(
                    right: index % (isSmall ? 2 : 4) != (isSmall ? 1 : 3)
                        ? BorderSide(color: Colors.grey.shade100)
                        : BorderSide.none,
                    bottom: index < items.length - (isSmall ? 2 : 4)
                        ? BorderSide(color: Colors.grey.shade100)
                        : BorderSide.none,
                  ),
                ),
                padding: const EdgeInsets.all(16),
                child: Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: _getIconBgColor(item.color),
                        borderRadius: BorderRadius.circular(16),
                      ),
                      child: Icon(
                        item.icon,
                        size: 28,
                        color: _getIconColor(item.color),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            item.label.toUpperCase(),
                            style: TextStyle(
                              fontSize: 10,
                              color: Colors.grey.shade600,
                              fontWeight: FontWeight.w600,
                              letterSpacing: 0.5,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '${item.value}',
                            style: const TextStyle(
                              fontSize: 24,
                              fontWeight: FontWeight.bold,
                              color: Colors.black87,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              );
            },
          );
        },
      ),
    );
  }
}
