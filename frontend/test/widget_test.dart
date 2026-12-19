import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/main.dart';
import 'package:frontend/screens/app_shell.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

void main() {
  testWidgets('AppShell loads with mocked HTTP responses', (
    WidgetTester tester,
  ) async {
    final mockClient = MockClient((request) async {
      if (request.url.path == '/today/') {
        return http.Response(
          jsonEncode({
            'date': '2026-12-19',
            'tasks': [],
            'payments': [],
            'events': [],
            'reminders': [],
            'intelligence': {
              'summary': 'You are on track.',
              'total_actions': 0,
              'overdue_count': 0,
              'today_count': 0,
              'tomorrow_count': 0,
              'this_week_count': 0,
              'upcoming_count': 0,
              'top_actions': [],
            },
          }),
          200,
        );
      }

      if (request.url.path == '/proposals/pending') {
        return http.Response(jsonEncode([]), 200);
      }

      return http.Response('Not found', 404);
    });

    await http.runWithClient(() async {
      await tester.pumpWidget(const LifeOpsApp());
      await tester.pumpAndSettle();
    }, () => mockClient);

    expect(find.byType(AppShell), findsOneWidget);
    expect(find.text('Today'), findsWidgets);
    expect(find.text('Inbox'), findsOneWidget);
    expect(find.text('Actions'), findsOneWidget);
    expect(find.text('LifeOps Intelligence'), findsOneWidget);
    expect(find.text('You are on track.'), findsOneWidget);
  });
}
