import 'package:flutter/material.dart';

import 'screens/app_shell.dart';

void main() {
  runApp(const LifeOpsApp());
}

class LifeOpsApp extends StatelessWidget {
  const LifeOpsApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'LifeOps AI',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.indigo),
        useMaterial3: true,
      ),
      home: const AppShell(),
    );
  }
}
