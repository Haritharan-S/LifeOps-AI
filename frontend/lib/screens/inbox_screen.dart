import 'package:flutter/material.dart';

import 'review_proposal_screen.dart';
import '../models/proposal.dart';
import '../services/api_service.dart';
import '../widgets/proposal_card.dart';
import 'capture_screen.dart';

class InboxScreen extends StatefulWidget {
  const InboxScreen({super.key});

  @override
  State<InboxScreen> createState() => _InboxScreenState();
}

class _InboxScreenState extends State<InboxScreen> {
  final ApiService apiService = ApiService();

  late Future<List<Proposal>> proposals;

  @override
  void initState() {
    super.initState();

    proposals = apiService.getPendingProposals();
  }

  Future<void> refreshProposals() async {
    setState(() {
      proposals = apiService.getPendingProposals();
    });
  }

  Future<void> openCapture() async {
    final result = await Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => const CaptureScreen()),
    );

    if (result == true) {
      await refreshProposals();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('LifeOps')),

      floatingActionButton: FloatingActionButton.extended(
        heroTag: 'inbox_capture_fab',
        onPressed: openCapture,
        icon: const Icon(Icons.add),
        label: const Text('Capture'),
      ),

      body: FutureBuilder<List<Proposal>>(
        future: proposals,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }

          if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          }

          final pendingProposals = snapshot.data ?? [];

          if (pendingProposals.isEmpty) {
            return const Center(child: Text('No pending actions 🎉'));
          }

          return ListView.builder(
            padding: const EdgeInsets.all(16),
            itemCount: pendingProposals.length,
            itemBuilder: (context, index) {
              final proposal = pendingProposals[index];

              return ProposalCard(
                proposal: proposal,

                onApprove: () async {
                  try {
                    await apiService.approveProposal(proposal.id);
                    await refreshProposals();
                  } catch (error) {
                    if (!context.mounted) return;

                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(content: Text('Could not approve: $error')),
                    );
                  }
                },

                onReject: () async {
                  try {
                    await apiService.rejectProposal(proposal.id);
                    await refreshProposals();
                  } catch (error) {
                    if (!context.mounted) return;

                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(content: Text('Could not reject: $error')),
                    );
                  }
                },

                onReview: proposal.needsReview
                    ? () async {
                        final result = await Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (context) =>
                                ReviewProposalScreen(proposal: proposal),
                          ),
                        );

                        if (result == true) {
                          await refreshProposals();
                        }
                      }
                    : null,
              );
            },
          );
        },
      ),
    );
  }
}
