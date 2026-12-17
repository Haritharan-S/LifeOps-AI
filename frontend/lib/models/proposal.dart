class Proposal {
  final int id;
  final String type;
  final String title;
  final String? description;
  final String? deadline;
  final String? startTime;
  final String? endTime;
  final String? amount;
  final String? currency;
  final String priority;
  final double confidence;
  final String status;
  final List<String> validationErrors;

  Proposal({
    required this.id,
    required this.type,
    required this.title,
    this.description,
    this.deadline,
    this.startTime,
    this.endTime,
    this.amount,
    this.currency,
    required this.priority,
    required this.confidence,
    required this.status,
    required this.validationErrors,
  });

  factory Proposal.fromJson(Map<String, dynamic> json) {
    final payload = json['payload'] as Map<String, dynamic>? ?? {};

    return Proposal(
      id: json['id'] as int,
      type: json['type'] as String? ?? 'task',
      title: payload['title'] as String? ?? 'Untitled action',
      description: payload['description'] as String?,
      deadline: payload['deadline'] as String?,
      startTime: payload['start_time'] as String?,
      endTime: payload['end_time'] as String?,
      amount: payload['amount']?.toString(),
      currency: payload['currency'] as String?,
      priority: payload['priority'] as String? ?? 'medium',
      confidence: (json['confidence'] as num?)?.toDouble() ?? 0.0,
      status: json['status'] as String? ?? 'pending',
      validationErrors: List<String>.from(payload['validation_errors'] ?? []),
    );
  }

  bool get needsReview => status == 'needs_review';
}
