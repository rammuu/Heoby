import 'package:flutter/material.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';

class BottomNavBar extends StatelessWidget {
  const BottomNavBar({super.key});

  @override
  Widget build(BuildContext context) {
    return BottomNavigationBar(
      type: BottomNavigationBarType.fixed,
      backgroundColor: const Color(0xff333333), // 단색 적용
      elevation: 0,
      selectedItemColor: Colors.white,
      unselectedItemColor: Colors.white70,
      items: const [
        BottomNavigationBarItem(icon: Icon(LucideIcons.house), label: '홈'),
        BottomNavigationBarItem(icon: Icon(LucideIcons.mapPin), label: '지도'),
        BottomNavigationBarItem(icon: Icon(LucideIcons.camera), label: '카메라'), // ← 아이콘 수정
        BottomNavigationBarItem(icon: Icon(LucideIcons.user), label: '프로필'),
      ],
    );
  }
}
