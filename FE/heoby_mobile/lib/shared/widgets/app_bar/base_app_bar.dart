import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:heoby_mobile/core/constants/app_constants.dart';
import 'package:heoby_mobile/core/theme/theme.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';

class BaseAppBar extends StatelessWidget implements PreferredSizeWidget {
  const BaseAppBar({super.key, required this.title});

  final String title;

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    return AppBar(
      title: Text(
        title,
        style: context.textTheme.displaySmall,
      ),

      // const TextStyle(color: Colors.black)),
      backgroundColor: Colors.transparent,
      centerTitle: false,
      elevation: 2,
      surfaceTintColor: Colors.transparent,
      actions: [
        IconButton(
          icon: const Icon(LucideIcons.bell, color: Colors.black),
          onPressed: () {
            context.push(AppConstants.notificationPath.path);
          },
        ),
      ],
    );
  }
}
