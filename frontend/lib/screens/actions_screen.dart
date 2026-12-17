import 'package:flutter/material.dart';

import 'action_list_screen.dart';

class ActionsScreen extends StatelessWidget {
  const ActionsScreen({super.key});

  void openCategory(BuildContext context, ActionCategory category) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => ActionListScreen(category: category),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Actions')),

      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(
            'Your action center',
            style: Theme.of(context).textTheme.headlineSmall,
          ),

          const SizedBox(height: 8),

          Text(
            'Everything LifeOps has turned into an actionable item.',
            style: Theme.of(context).textTheme.bodyLarge,
          ),

          const SizedBox(height: 24),

          _CategoryCard(
            icon: Icons.check_circle_outline,
            title: 'Tasks',
            subtitle: 'Things you need to complete',
            onTap: () => openCategory(context, ActionCategory.tasks),
          ),

          _CategoryCard(
            icon: Icons.currency_rupee,
            title: 'Payments',
            subtitle: 'Bills and payments to track',
            onTap: () => openCategory(context, ActionCategory.payments),
          ),

          _CategoryCard(
            icon: Icons.event,
            title: 'Events',
            subtitle: 'Meetings and appointments',
            onTap: () => openCategory(context, ActionCategory.events),
          ),

          _CategoryCard(
            icon: Icons.notifications_none,
            title: 'Reminders',
            subtitle: 'Things LifeOps should remind you about',
            onTap: () => openCategory(context, ActionCategory.reminders),
          ),
        ],
      ),
    );
  }
}

class _CategoryCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  const _CategoryCard({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: ListTile(
        contentPadding: const EdgeInsets.all(16),
        leading: CircleAvatar(child: Icon(icon)),
        title: Text(title, style: Theme.of(context).textTheme.titleLarge),
        subtitle: Padding(
          padding: const EdgeInsets.only(top: 4),
          child: Text(subtitle),
        ),
        trailing: const Icon(Icons.chevron_right),
        onTap: onTap,
      ),
    );
  }
}
