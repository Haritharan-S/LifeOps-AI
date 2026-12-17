import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/main.dart';

void main() {
  testWidgets('LifeOps app loads', (WidgetTester tester) async {
    await tester.pumpWidget(const LifeOpsApp());

    expect(find.text('LifeOps'), findsOneWidget);
  });
}
