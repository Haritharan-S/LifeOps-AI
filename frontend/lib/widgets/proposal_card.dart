import 'package:flutter/material.dart';

import '../models/proposal.dart';

class ProposalCard extends StatelessWidget {
  final Proposal proposal;
  final Future<void> Function() onApprove;
  final Future<void> Function() onReject;
  final VoidCallback? onReview;

  const ProposalCard({
    super.key,
    required this.proposal,
    required this.onApprove,
    required this.onReject,
    this.onReview,
  });

  @override
  Widget build(BuildContext context) {
    final needsReview = proposal.needsReview;

    return Card(
      margin: const EdgeInsets.only(bottom: 16),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Chip(
                  avatar: Icon(_typeIcon(proposal.type), size: 16),
                  label: Text(proposal.type.toUpperCase()),
                  visualDensity: VisualDensity.compact,
                ),

                const Spacer(),

                if (needsReview) const Icon(Icons.warning_amber_rounded),
              ],
            ),

            const SizedBox(height: 8),

            Text(
              proposal.title,
              style: Theme.of(context).textTheme.titleLarge,
            ),

            const SizedBox(height: 8),

            if (proposal.description != null) Text(proposal.description!),

            const SizedBox(height: 12),

            if (proposal.amount != null)
              Text(
                '${proposal.currency ?? 'INR'} ${proposal.amount}',
                style: Theme.of(context).textTheme.titleMedium,
              ),

            if (proposal.deadline != null) Text('Due: ${proposal.deadline}'),

            if (proposal.startTime != null && proposal.startTime!.isNotEmpty)
              Text('Time: ${_formatStartTime(proposal.startTime!)}'),

            if (needsReview) ...[
              const SizedBox(height: 12),

              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(12),
                  color: Theme.of(context).colorScheme.surfaceContainerHighest,
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Needs review',
                      style: Theme.of(context).textTheme.titleSmall,
                    ),

                    const SizedBox(height: 6),

                    for (final error in proposal.validationErrors)
                      Text('• $error'),
                  ],
                ),
              ),
            ],

            const SizedBox(height: 16),

            Row(
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                if (needsReview)
                  FilledButton.tonal(
                    onPressed: onReview,
                    child: const Text('Review'),
                  )
                else ...[
                  OutlinedButton(
                    onPressed: onReject,
                    child: const Text('Reject'),
                  ),

                  const SizedBox(width: 8),

                  FilledButton(
                    onPressed: onApprove,
                    child: const Text('Approve'),
                  ),
                ],
              ],
            ),
          ],
        ),
      ),
    );
  }

  IconData _typeIcon(String type) {
    switch (type) {
      case 'task':
        return Icons.task_alt;
      case 'payment':
        return Icons.payments_outlined;
      case 'event':
        return Icons.event_outlined;
      case 'reminder':
        return Icons.notifications_none;
      default:
        return Icons.check_circle_outline;
    }
  }

  String _formatStartTime(String value) {
    final parsed = DateTime.tryParse(value);
    if (parsed == null) {
      return value;
    }

    final date =
        '${parsed.day.toString().padLeft(2, '0')}/'
        '${parsed.month.toString().padLeft(2, '0')}/'
        '${parsed.year}';

    final hour = parsed.hour % 12 == 0 ? 12 : parsed.hour % 12;
    final minute = parsed.minute.toString().padLeft(2, '0');
    final period = parsed.hour >= 12 ? 'PM' : 'AM';

    return '$date • $hour:$minute $period';
  }
}
