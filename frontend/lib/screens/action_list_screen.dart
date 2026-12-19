import 'package:flutter/material.dart';

import '../services/api_service.dart';

enum ActionCategory { tasks, payments, events, reminders }

class ActionListScreen extends StatefulWidget {
  final ActionCategory category;

  const ActionListScreen({super.key, required this.category});

  @override
  State<ActionListScreen> createState() => _ActionListScreenState();
}

class _ActionListScreenState extends State<ActionListScreen> {
  final ApiService apiService = ApiService();

  List<dynamic> items = [];

  bool loading = true;
  String? error;

  @override
  void initState() {
    super.initState();
    loadItems();
  }

  String get title {
    switch (widget.category) {
      case ActionCategory.tasks:
        return 'Tasks';

      case ActionCategory.payments:
        return 'Payments';

      case ActionCategory.events:
        return 'Events';

      case ActionCategory.reminders:
        return 'Reminders';
    }
  }

  IconData get categoryIcon {
    switch (widget.category) {
      case ActionCategory.tasks:
        return Icons.task_alt;

      case ActionCategory.payments:
        return Icons.payments_outlined;

      case ActionCategory.events:
        return Icons.event_outlined;

      case ActionCategory.reminders:
        return Icons.notifications_none;
    }
  }

  Future<void> loadItems() async {
    setState(() {
      loading = true;
      error = null;
    });

    try {
      List<dynamic> result;

      switch (widget.category) {
        case ActionCategory.tasks:
          result = await apiService.getTasks();
          break;

        case ActionCategory.payments:
          result = await apiService.getPayments();
          break;

        case ActionCategory.events:
          result = await apiService.getEvents();
          break;

        case ActionCategory.reminders:
          result = await apiService.getReminders();
          break;
      }

      if (!mounted) return;

      setState(() {
        items = result;
        loading = false;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        error = e.toString();
        loading = false;
      });
    }
  }

  Future<void> performAction(Map<String, dynamic> item) async {
    final id = item['id'] as int;

    try {
      switch (widget.category) {
        case ActionCategory.tasks:
          if (item['status'] == 'completed') {
            await apiService.reopenTask(id);
          } else {
            await apiService.completeTask(id);
          }
          break;

        case ActionCategory.payments:
          await apiService.completePayment(id);
          break;

        case ActionCategory.events:
          return;

        case ActionCategory.reminders:
          if (item['status'] == 'completed') {
            await apiService.reopenReminder(id);
          } else {
            await apiService.completeReminder(id);
          }
          break;
      }

      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(successMessage(item))));

      await loadItems();
    } catch (e) {
      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text('Failed: $e')));
    }
  }

  String successMessage(Map<String, dynamic> item) {
    switch (widget.category) {
      case ActionCategory.tasks:
        if (item['status'] == 'completed') {
          return 'Task reopened.';
        }

        return 'Task completed.';

      case ActionCategory.payments:
        return 'Payment marked as paid.';

      case ActionCategory.events:
        return '';

      case ActionCategory.reminders:
        if (item['status'] == 'completed') {
          return 'Reminder reopened.';
        }

        return 'Reminder completed.';
    }
  }

  String formatDate(dynamic value) {
    if (value == null) {
      return '';
    }

    try {
      final date = DateTime.parse(value.toString());

      const months = [
        'Jan',
        'Feb',
        'Mar',
        'Apr',
        'May',
        'Jun',
        'Jul',
        'Aug',
        'Sep',
        'Oct',
        'Nov',
        'Dec',
      ];

      var result =
          '${months[date.month - 1]} '
          '${date.day}, ${date.year}';

      if (value.toString().contains('T')) {
        final hour = date.hour > 12
            ? date.hour - 12
            : date.hour == 0
            ? 12
            : date.hour;

        final minute = date.minute.toString().padLeft(2, '0');

        final period = date.hour >= 12 ? 'PM' : 'AM';

        result += ' • $hour:$minute $period';
      }

      return result;
    } catch (_) {
      return value.toString();
    }
  }

  String detailsFor(Map<String, dynamic> item) {
    switch (widget.category) {
      case ActionCategory.tasks:
        final deadline = item['deadline'];

        final priority = item['priority'] ?? 'medium';

        if (deadline == null) {
          return 'Priority: $priority';
        }

        return '${formatDate(deadline)}'
            ' • Priority: $priority';

      case ActionCategory.payments:
        final amount = item['amount'];

        final currency = item['currency'] ?? 'INR';

        final due = item['due_date'];

        String money;

        if (currency == 'INR') {
          money = '₹$amount';
        } else {
          money = '$currency $amount';
        }

        if (due == null) {
          return money;
        }

        return '$money'
            ' • Due ${formatDate(due)}';

      case ActionCategory.events:
        final start = item['start_time'];

        final location = item['location'];

        if (start == null) {
          return location?.toString() ?? '';
        }

        if (location != null && location.toString().isNotEmpty) {
          return '${formatDate(start)}'
              ' • $location';
        }

        return formatDate(start);

      case ActionCategory.reminders:
        return formatDate(item['reminder_time']);
    }
  }

  bool isCompleted(Map<String, dynamic> item) {
    final status = item['status']?.toString();

    return status == 'completed' || status == 'paid';
  }

  Widget? actionButton(Map<String, dynamic> item) {
    switch (widget.category) {
      case ActionCategory.tasks:
        final completed = isCompleted(item);

        return TextButton.icon(
          onPressed: () => performAction(item),
          icon: Icon(completed ? Icons.refresh : Icons.check),
          label: Text(completed ? 'Reopen' : 'Complete'),
        );

      case ActionCategory.payments:
        if (isCompleted(item)) {
          return const Chip(
            avatar: Icon(Icons.check, size: 16),
            label: Text('Paid'),
          );
        }

        return FilledButton.tonalIcon(
          onPressed: () => performAction(item),
          icon: const Icon(Icons.check),
          label: const Text('Mark paid'),
        );

      case ActionCategory.events:
        return null;

      case ActionCategory.reminders:
        final completed = isCompleted(item);

        return TextButton.icon(
          onPressed: () => performAction(item),
          icon: Icon(completed ? Icons.refresh : Icons.check),
          label: Text(completed ? 'Reopen' : 'Complete'),
        );
    }
  }

  Widget buildItem(Map<String, dynamic> item) {
    final completed = isCompleted(item);

    final itemTitle = item['title']?.toString() ?? 'Untitled';

    final description = item['description']?.toString();

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            CircleAvatar(child: Icon(completed ? Icons.check : categoryIcon)),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    itemTitle,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                      decoration: completed ? TextDecoration.lineThrough : null,
                    ),
                  ),
                  if (description != null && description.isNotEmpty) ...[
                    const SizedBox(height: 4),
                    Text(
                      description,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ],
                  const SizedBox(height: 6),
                  Text(
                    detailsFor(item),
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Chip(
                        label: Text(
                          item['status']?.toString().toUpperCase() ?? 'ACTIVE',
                        ),
                      ),
                      const Spacer(),
                      if (actionButton(item) != null) actionButton(item)!,
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(title),
        actions: [
          IconButton(
            tooltip: 'Refresh',
            onPressed: loading ? null : loadItems,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : error != null
          ? Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.error_outline, size: 48),
                    const SizedBox(height: 12),
                    Text('Could not load $title'),
                    const SizedBox(height: 8),
                    Text(error!, textAlign: TextAlign.center),
                    const SizedBox(height: 16),
                    FilledButton(
                      onPressed: loadItems,
                      child: const Text('Try again'),
                    ),
                  ],
                ),
              ),
            )
          : items.isEmpty
          ? Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(categoryIcon, size: 56),
                  const SizedBox(height: 12),
                  Text(
                    'No $title yet',
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  const SizedBox(height: 6),
                  const Text('Captured actions will appear here.'),
                ],
              ),
            )
          : RefreshIndicator(
              onRefresh: loadItems,
              child: ListView.builder(
                padding: const EdgeInsets.all(16),
                itemCount: items.length,
                itemBuilder: (context, index) {
                  return buildItem(items[index] as Map<String, dynamic>);
                },
              ),
            ),
    );
  }
}
