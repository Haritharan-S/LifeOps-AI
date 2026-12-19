import 'package:flutter/material.dart';

import 'today_screen.dart';
import 'inbox_screen.dart';
import 'actions_screen.dart';
import 'capture_screen.dart';

class AppShell extends StatefulWidget {
  const AppShell({super.key});

  @override
  State<AppShell> createState() => _AppShellState();
}

class _AppShellState extends State<AppShell> {
  int selectedIndex = 0;

  final List<Widget> screens = const [
    TodayScreen(),
    InboxScreen(),
    ActionsScreen(),
  ];

  void openCapture() async {
    final result = await Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => const CaptureScreen()),
    );

    if (result == true) {
      setState(() {});
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: IndexedStack(index: selectedIndex, children: screens),

      floatingActionButton: FloatingActionButton.extended(
        heroTag: 'app_shell_capture_fab',
        onPressed: openCapture,
        icon: const Icon(Icons.add),
        label: const Text('Capture'),
      ),

      bottomNavigationBar: NavigationBar(
        selectedIndex: selectedIndex,
        onDestinationSelected: (index) {
          setState(() {
            selectedIndex = index;
          });
        },
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.today_outlined),
            selectedIcon: Icon(Icons.today),
            label: 'Today',
          ),
          NavigationDestination(
            icon: Icon(Icons.inbox_outlined),
            selectedIcon: Icon(Icons.inbox),
            label: 'Inbox',
          ),
          NavigationDestination(
            icon: Icon(Icons.checklist_outlined),
            selectedIcon: Icon(Icons.checklist),
            label: 'Actions',
          ),
        ],
      ),
    );
  }
}
