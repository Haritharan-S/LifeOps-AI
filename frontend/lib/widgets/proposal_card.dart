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
                Expanded(
                  child: Text(
                    proposal.title,
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                ),

                if (needsReview) const Icon(Icons.warning_amber_rounded),
              ],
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
}
