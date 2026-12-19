import 'package:flutter/material.dart';

import '../models/proposal.dart';
import '../services/api_service.dart';

class ReviewProposalScreen extends StatefulWidget {
  final Proposal proposal;

  const ReviewProposalScreen({super.key, required this.proposal});

  @override
  State<ReviewProposalScreen> createState() => _ReviewProposalScreenState();
}

class _ReviewProposalScreenState extends State<ReviewProposalScreen> {
  final ApiService apiService = ApiService();

  late final TextEditingController titleController;
  late final TextEditingController descriptionController;
  late final TextEditingController amountController;

  DateTime? selectedDateTime;

  bool isSaving = false;

  @override
  void initState() {
    super.initState();

    titleController = TextEditingController(text: widget.proposal.title);

    descriptionController = TextEditingController(
      text: widget.proposal.description ?? '',
    );

    amountController = TextEditingController(
      text: widget.proposal.amount ?? '',
    );

    if (widget.proposal.startTime != null) {
      selectedDateTime = DateTime.tryParse(widget.proposal.startTime!);
    }
  }

  @override
  void dispose() {
    titleController.dispose();
    descriptionController.dispose();
    amountController.dispose();
    super.dispose();
  }

  Future<void> selectDateTime() async {
    final now = DateTime.now();

    final date = await showDatePicker(
      context: context,
      firstDate: now,
      lastDate: DateTime(now.year + 5),
      initialDate: selectedDateTime ?? now,
    );

    if (date == null || !mounted) {
      return;
    }

    final time = await showTimePicker(
      context: context,
      initialTime: selectedDateTime != null
          ? TimeOfDay.fromDateTime(selectedDateTime!)
          : TimeOfDay.now(),
    );

    if (time == null || !mounted) {
      return;
    }

    setState(() {
      selectedDateTime = DateTime(
        date.year,
        date.month,
        date.day,
        time.hour,
        time.minute,
      );
    });
  }

  Future<void> saveAndApprove() async {
    final title = titleController.text.trim();

    if (title.isEmpty) {
      _showMessage('Title cannot be empty');
      return;
    }

    if (widget.proposal.type == 'reminder' && selectedDateTime == null) {
      _showMessage('Please select a reminder date and time');
      return;
    }

    if (widget.proposal.type == 'event' && selectedDateTime == null) {
      _showMessage('Please select an event date and time');
      return;
    }

    String? normalizedAmount;
    if (widget.proposal.type == 'payment') {
      final rawAmount = amountController.text.trim().replaceAll(',', '');
      final parsedAmount = double.tryParse(rawAmount);

      if (rawAmount.isEmpty ||
          parsedAmount == null ||
          !parsedAmount.isFinite ||
          parsedAmount <= 0) {
        _showMessage('Please enter a valid amount greater than zero');
        return;
      }

      normalizedAmount = rawAmount;
    }

    setState(() {
      isSaving = true;
    });

    try {
      final updates = <String, dynamic>{
        'title': title,
        'description': descriptionController.text.trim(),
      };

      if (selectedDateTime != null) {
        updates['start_time'] = selectedDateTime!.toIso8601String();
      }

      if (normalizedAmount != null) {
        updates['amount'] = normalizedAmount;
        updates['currency'] = widget.proposal.currency ?? 'INR';
      }

      await apiService.updateProposal(
        proposalId: widget.proposal.id,
        updates: updates,
      );

      await apiService.approveProposal(widget.proposal.id);

      if (!mounted) return;

      Navigator.pop(context, true);
    } catch (error) {
      if (!mounted) return;

      _showMessage('Could not approve: $error');
    } finally {
      if (mounted) {
        setState(() {
          isSaving = false;
        });
      }
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    final needsDateTime =
        widget.proposal.type == 'reminder' || widget.proposal.type == 'event';
    final isPayment = widget.proposal.type == 'payment';

    return Scaffold(
      appBar: AppBar(title: const Text('Review Proposal')),

      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  const Icon(Icons.auto_awesome),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      'LifeOps needs a little more information before this can be approved.',
                      style: Theme.of(context).textTheme.bodyLarge,
                    ),
                  ),
                ],
              ),
            ),
          ),

          const SizedBox(height: 24),

          Text('Action type', style: Theme.of(context).textTheme.labelLarge),

          const SizedBox(height: 4),

          Text(
            widget.proposal.type.toUpperCase(),
            style: Theme.of(context).textTheme.titleMedium,
          ),

          const SizedBox(height: 20),

          TextField(
            controller: titleController,
            decoration: const InputDecoration(
              labelText: 'Title',
              border: OutlineInputBorder(),
            ),
          ),

          const SizedBox(height: 16),

          TextField(
            controller: descriptionController,
            maxLines: 4,
            decoration: const InputDecoration(
              labelText: 'Description',
              border: OutlineInputBorder(),
            ),
          ),

          if (isPayment) ...[
            const SizedBox(height: 20),

            TextField(
              controller: amountController,
              keyboardType: const TextInputType.numberWithOptions(
                decimal: true,
              ),
              decoration: InputDecoration(
                labelText: 'Amount (${widget.proposal.currency ?? 'INR'})',
                border: const OutlineInputBorder(),
              ),
            ),
          ],

          if (needsDateTime) ...[
            const SizedBox(height: 20),

            Text(
              widget.proposal.type == 'event'
                  ? 'Event date & time'
                  : 'Reminder date & time',
              style: Theme.of(context).textTheme.labelLarge,
            ),

            const SizedBox(height: 8),

            OutlinedButton.icon(
              onPressed: isSaving ? null : selectDateTime,
              icon: const Icon(Icons.calendar_month),
              label: Text(
                selectedDateTime == null
                    ? 'Select date & time'
                    : _formatDateTime(selectedDateTime!),
              ),
            ),
          ],

          const SizedBox(height: 32),

          FilledButton.icon(
            onPressed: isSaving ? null : saveAndApprove,
            icon: isSaving
                ? const SizedBox(
                    width: 18,
                    height: 18,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Icon(Icons.check),
            label: Text(isSaving ? 'Saving...' : 'Save & Approve'),
          ),
        ],
      ),
    );
  }

  String _formatDateTime(DateTime value) {
    final date =
        '${value.day.toString().padLeft(2, '0')}/'
        '${value.month.toString().padLeft(2, '0')}/'
        '${value.year}';

    final hour = value.hour % 12 == 0 ? 12 : value.hour % 12;

    final minute = value.minute.toString().padLeft(2, '0');

    final period = value.hour >= 12 ? 'PM' : 'AM';

    return '$date • $hour:$minute $period';
  }
}
