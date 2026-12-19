import 'package:flutter/material.dart';

import '../services/api_service.dart';

class TodayScreen extends StatefulWidget {
  const TodayScreen({super.key});

  @override
  State<TodayScreen> createState() => _TodayScreenState();
}

class _TodayScreenState extends State<TodayScreen> {
  final ApiService apiService = ApiService();

  Map<String, dynamic>? data;
  bool loading = true;
  String? error;

  @override
  void initState() {
    super.initState();
    loadToday();
  }

  Future<void> loadToday() async {
    setState(() {
      loading = true;
      error = null;
    });

    try {
      final result = await apiService.getToday();

      if (!mounted) return;

      setState(() {
        data = result;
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

  String getGreeting() {
    final hour = DateTime.now().hour;

    if (hour < 12) {
      return 'Good morning 👋';
    }

    if (hour < 17) {
      return 'Good afternoon 👋';
    }

    return 'Good evening 👋';
  }

  String formatDate(String? value) {
    if (value == null || value.isEmpty) {
      return '';
    }

    try {
      final date = DateTime.parse(value);

      const months = [
        'January',
        'February',
        'March',
        'April',
        'May',
        'June',
        'July',
        'August',
        'September',
        'October',
        'November',
        'December',
      ];

      return '${months[date.month - 1]} ${date.day}, ${date.year}';
    } catch (_) {
      return value;
    }
  }

  String formatDateTime(String? value) {
    if (value == null || value.isEmpty) {
      return '';
    }

    final formattedDate = formatDate(value);

    if (!value.contains('T')) {
      return formattedDate;
    }

    try {
      final dateTime = DateTime.parse(value);
      final hour = dateTime.hour % 12 == 0 ? 12 : dateTime.hour % 12;
      final minute = dateTime.minute.toString().padLeft(2, '0');
      final period = dateTime.hour >= 12 ? 'PM' : 'AM';

      return '$formattedDate • $hour:$minute $period';
    } catch (_) {
      return formattedDate;
    }
  }

  String formatAmount(dynamic amount, dynamic currency) {
    if (amount == null) {
      return '';
    }

    final currencyText = currency?.toString() == 'INR'
        ? '₹'
        : '${currency ?? ''} ';

    return '$currencyText$amount';
  }

  IconData getIcon(String type) {
    switch (type) {
      case 'payment':
        return Icons.payments_outlined;
      case 'task':
        return Icons.task_alt;
      case 'event':
        return Icons.event_outlined;
      case 'reminder':
        return Icons.notifications_none;
      default:
        return Icons.check_circle_outline;
    }
  }

  Color getPriorityColor(BuildContext context, int score) {
    if (score >= 90) {
      return Theme.of(context).colorScheme.error;
    }

    if (score >= 70) {
      return Colors.orange;
    }

    return Theme.of(context).colorScheme.primary;
  }

  String getPriorityLabel(int score) {
    if (score >= 90) {
      return 'URGENT';
    }

    if (score >= 70) {
      return 'HIGH';
    }

    if (score >= 50) {
      return 'MEDIUM';
    }

    return 'LOW';
  }

  Widget buildSummaryCard(
    BuildContext context,
    Map<String, dynamic> intelligence,
  ) {
    final summary = intelligence['summary']?.toString() ?? 'You are on track.';

    final overdue = intelligence['overdue_count'] ?? 0;

    final today = intelligence['today_count'] ?? 0;

    final thisWeek = intelligence['this_week_count'] ?? 0;

    final upcoming = intelligence['upcoming_count'] ?? 0;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                CircleAvatar(
                  backgroundColor: Theme.of(context)
                      .colorScheme
                      .primaryContainer,
                  child: Icon(
                    Icons.auto_awesome,
                    color: Theme.of(context).colorScheme.onPrimaryContainer,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    'LifeOps Intelligence',
                    style: Theme.of(context).textTheme.titleLarge
                        ?.copyWith(fontWeight: FontWeight.bold),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Text(summary, style: Theme.of(context).textTheme.bodyLarge),
            const SizedBox(height: 20),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                _StatChip(
                  label: 'Overdue',
                  value: overdue,
                  icon: Icons.warning_amber,
                ),
                _StatChip(label: 'Today', value: today, icon: Icons.today),
                _StatChip(
                  label: 'This week',
                  value: thisWeek,
                  icon: Icons.date_range,
                ),
                _StatChip(
                  label: 'Upcoming',
                  value: upcoming,
                  icon: Icons.upcoming,
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget buildActionCard(BuildContext context, Map<String, dynamic> action) {
    final type = action['type']?.toString() ?? '';

    final title = action['title']?.toString() ?? 'Untitled action';

    final description = action['description']?.toString();

    final score = (action['priority_score'] as num?)?.toInt() ?? 0;

    final classification = action['classification']?.toString() ?? '';

    final amount = action['amount'];
    final currency = action['currency'];

    final deadline = action['deadline']?.toString();

    final startTime = action['start_time']?.toString();

    final reminderTime = action['reminder_time']?.toString();

    final color = getPriorityColor(context, score);

    final priority = getPriorityLabel(score);

    String secondary = '';

    if (type == 'payment') {
      final amountText = amount != null ? formatAmount(amount, currency) : '';
      final dueText = deadline != null && deadline.isNotEmpty
          ? 'Due ${formatDate(deadline)}'
          : '';

      if (amountText.isNotEmpty && dueText.isNotEmpty) {
        secondary = '$amountText • $dueText';
      } else {
        secondary = amountText.isNotEmpty ? amountText : dueText;
      }
    } else if (type == 'event' && startTime != null) {
      secondary = formatDateTime(startTime);
    } else if (type == 'reminder' && reminderTime != null) {
      secondary = formatDateTime(reminderTime);
    } else if (deadline != null) {
      secondary = formatDate(deadline);
    }

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              width: 44,
              height: 44,
              decoration: BoxDecoration(
                color: color.withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Icon(getIcon(type), color: color),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          title,
                          style: Theme.of(context).textTheme.titleMedium
                              ?.copyWith(fontWeight: FontWeight.w600),
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 8,
                          vertical: 4,
                        ),
                        decoration: BoxDecoration(
                          color: color.withValues(alpha: 0.12),
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: Text(
                          priority,
                          style: TextStyle(
                            color: color,
                            fontSize: 11,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                    ],
                  ),
                  if (description != null && description.isNotEmpty) ...[
                    const SizedBox(height: 6),
                    Text(
                      description,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.bodyMedium,
                    ),
                  ],
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 6,
                    children: [
                      if (secondary.isNotEmpty)
                        _InfoChip(
                          icon: type == 'payment'
                              ? Icons.currency_rupee
                              : Icons.schedule,
                          text: secondary,
                        ),
                      if (classification.isNotEmpty)
                        _InfoChip(
                          icon: Icons.flag_outlined,
                          text: classification.replaceAll('_', ' '),
                        ),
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

  Widget buildTopActions(
    BuildContext context,
    Map<String, dynamic> intelligence,
  ) {
    final actions =
        (intelligence['top_actions'] as List?)?.cast<Map<String, dynamic>>() ??
        [];

    if (actions.isEmpty) {
      return Card(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            children: [
              Icon(
                Icons.check_circle_outline,
                size: 48,
                color: Theme.of(context).colorScheme.primary,
              ),
              const SizedBox(height: 12),
              Text(
                'You are all caught up!',
                style: Theme.of(context).textTheme.titleMedium
                    ?.copyWith(fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 4),
              const Text(
                'No important actions need your attention.',
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'What should I do?',
          style: Theme.of(context).textTheme.titleLarge
              ?.copyWith(fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 4),
        Text(
          'LifeOps ranked these actions by urgency.',
          style: Theme.of(context).textTheme.bodyMedium,
        ),
        const SizedBox(height: 16),
        ...actions.map((action) => buildActionCard(context, action)),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Today'),
        actions: [
          IconButton(
            tooltip: 'Refresh',
            onPressed: loading ? null : loadToday,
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
                    Text(
                      'Could not load Today',
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                    const SizedBox(height: 8),
                    Text(error!, textAlign: TextAlign.center),
                    const SizedBox(height: 16),
                    FilledButton(
                      onPressed: loadToday,
                      child: const Text('Try again'),
                    ),
                  ],
                ),
              ),
            )
          : RefreshIndicator(
              onRefresh: loadToday,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  Text(
                    getGreeting(),
                    style: Theme.of(context).textTheme.headlineMedium
                        ?.copyWith(fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    formatDate(data?['date']?.toString()),
                    style: Theme.of(context).textTheme.bodyLarge,
                  ),
                  const SizedBox(height: 20),
                  if (data?['intelligence'] is Map<String, dynamic>)
                    buildSummaryCard(
                      context,
                      data!['intelligence'] as Map<String, dynamic>,
                    ),
                  const SizedBox(height: 24),
                  if (data?['intelligence'] is Map<String, dynamic>)
                    buildTopActions(
                      context,
                      data!['intelligence'] as Map<String, dynamic>,
                    ),
                  const SizedBox(height: 24),
                ],
              ),
            ),
    );
  }
}

class _StatChip extends StatelessWidget {
  final String label;
  final int value;
  final IconData icon;

  const _StatChip({
    required this.label,
    required this.value,
    required this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 16),
          const SizedBox(width: 6),
          Text(
            '$value $label',
            style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 12),
          ),
        ],
      ),
    );
  }
}

class _InfoChip extends StatelessWidget {
  final IconData icon;
  final String text;

  const _InfoChip({required this.icon, required this.text});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 5),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14),
          const SizedBox(width: 4),
          Text(text, style: const TextStyle(fontSize: 11)),
        ],
      ),
    );
  }
}
