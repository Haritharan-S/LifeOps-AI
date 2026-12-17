import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';

import '../services/api_service.dart';

class FileCaptureButton extends StatefulWidget {
  final VoidCallback onSuccess;

  const FileCaptureButton({super.key, required this.onSuccess});

  @override
  State<FileCaptureButton> createState() => _FileCaptureButtonState();
}

class _FileCaptureButtonState extends State<FileCaptureButton> {
  final ApiService apiService = ApiService();

  bool uploading = false;

  Future<void> pickFile() async {
    final PlatformFile? file = await FilePicker.pickFile(
      type: FileType.custom,
      allowedExtensions: ['pdf', 'png', 'jpg', 'jpeg', 'webp'],
    );

    if (file == null || file.path == null) {
      return;
    }

    setState(() {
      uploading = true;
    });

    try {
      await apiService.uploadFile(file.path!);

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('File understood successfully.')),
      );

      widget.onSuccess();
    } catch (error) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Could not understand file: $error')),
      );
    } finally {
      if (mounted) {
        setState(() {
          uploading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return OutlinedButton.icon(
      onPressed: uploading ? null : pickFile,
      icon: uploading
          ? const SizedBox(
              width: 18,
              height: 18,
              child: CircularProgressIndicator(strokeWidth: 2),
            )
          : const Icon(Icons.upload_file),
      label: Text(uploading ? 'Understanding...' : 'Upload PDF / Image'),
    );
  }
}
