import 'dart:convert';

import 'package:http/http.dart' as http;

import '../models/proposal.dart';

class ApiService {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://127.0.0.1:8000',
  );

  static const String apiKey = String.fromEnvironment('API_KEY');

  Map<String, String> _headers({Map<String, String>? extra}) {
    final headers = <String, String>{};
    if (apiKey.isNotEmpty) {
      headers['Authorization'] = 'Bearer $apiKey';
    }
    if (extra != null) {
      headers.addAll(extra);
    }
    return headers;
  }

  // =========================================================
  // PROPOSALS
  // =========================================================

  Future<List<Proposal>> getPendingProposals() async {
    final response = await http.get(
      Uri.parse('$baseUrl/proposals/pending'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to load proposals: '
        '${response.statusCode} - ${response.body}',
      );
    }

    final List<dynamic> jsonList = jsonDecode(response.body);

    return jsonList
        .map((json) => Proposal.fromJson(json as Map<String, dynamic>))
        .toList();
  }

  Future<void> approveProposal(int proposalId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/proposals/$proposalId/approve'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to approve proposal: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  Future<void> rejectProposal(int proposalId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/proposals/$proposalId/reject'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to reject proposal: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  Future<void> updateProposal({
    required int proposalId,
    required Map<String, dynamic> updates,
  }) async {
    final response = await http.put(
      Uri.parse('$baseUrl/proposals/$proposalId'),
      headers: _headers(extra: {'Content-Type': 'application/json'}),
      body: jsonEncode(updates),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to update proposal: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  // =========================================================
  // CAPTURE
  // =========================================================

  Future<void> createTextSource(String text) async {
    final response = await http.post(
      Uri.parse('$baseUrl/sources/text'),
      headers: _headers(extra: {'Content-Type': 'application/json'}),
      body: jsonEncode({'text': text}),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to understand text: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  Future<void> uploadFile(String filePath) async {
    final request = http.MultipartRequest(
      'POST',
      Uri.parse('$baseUrl/sources/upload'),
    );

    if (apiKey.isNotEmpty) {
      request.headers['Authorization'] = 'Bearer $apiKey';
    }

    request.files.add(await http.MultipartFile.fromPath('file', filePath));

    final streamedResponse = await request.send();

    final response = await http.Response.fromStream(streamedResponse);

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to upload file: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  // =========================================================
  // TODAY
  // =========================================================

  Future<Map<String, dynamic>> getToday() async {
    final response = await http.get(
      Uri.parse('$baseUrl/today/'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to load Today: '
        '${response.statusCode} - ${response.body}',
      );
    }

    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  // =========================================================
  // TASKS
  // =========================================================

  Future<List<dynamic>> getTasks() async {
    final response = await http.get(
      Uri.parse('$baseUrl/actions/tasks'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to load tasks: '
        '${response.statusCode} - ${response.body}',
      );
    }

    return jsonDecode(response.body) as List<dynamic>;
  }

  Future<void> completeTask(int taskId) async {
    final response = await http.patch(
      Uri.parse(
        '$baseUrl/actions/tasks/'
        '$taskId/complete',
      ),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to complete task: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  Future<void> reopenTask(int taskId) async {
    final response = await http.patch(
      Uri.parse(
        '$baseUrl/actions/tasks/'
        '$taskId/reopen',
      ),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to reopen task: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  // =========================================================
  // PAYMENTS
  // =========================================================

  Future<List<dynamic>> getPayments() async {
    final response = await http.get(
      Uri.parse('$baseUrl/actions/payments'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to load payments: '
        '${response.statusCode} - ${response.body}',
      );
    }

    return jsonDecode(response.body) as List<dynamic>;
  }

  Future<void> completePayment(int paymentId) async {
    final response = await http.patch(
      Uri.parse(
        '$baseUrl/actions/payments/'
        '$paymentId/complete',
      ),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to mark payment paid: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  // =========================================================
  // EVENTS
  // =========================================================

  Future<List<dynamic>> getEvents() async {
    final response = await http.get(
      Uri.parse('$baseUrl/actions/events'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to load events: '
        '${response.statusCode} - ${response.body}',
      );
    }

    return jsonDecode(response.body) as List<dynamic>;
  }

  // =========================================================
  // REMINDERS
  // =========================================================

  Future<List<dynamic>> getReminders() async {
    final response = await http.get(
      Uri.parse('$baseUrl/actions/reminders'),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to load reminders: '
        '${response.statusCode} - ${response.body}',
      );
    }

    return jsonDecode(response.body) as List<dynamic>;
  }

  Future<void> completeReminder(int reminderId) async {
    final response = await http.patch(
      Uri.parse(
        '$baseUrl/actions/reminders/'
        '$reminderId/complete',
      ),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to complete reminder: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }

  Future<void> reopenReminder(int reminderId) async {
    final response = await http.patch(
      Uri.parse(
        '$baseUrl/actions/reminders/'
        '$reminderId/reopen',
      ),
      headers: _headers(),
    );

    if (response.statusCode != 200) {
      throw Exception(
        'Failed to reopen reminder: '
        '${response.statusCode} - ${response.body}',
      );
    }
  }
}
