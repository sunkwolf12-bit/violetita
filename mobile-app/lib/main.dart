import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_webrtc/flutter_webrtc.dart';
import 'package:http/http.dart' as http;
import 'package:permission_handler/permission_handler.dart';

void main() {
  runApp(const ClaudyApp());
}

class ClaudyApp extends StatelessWidget {
  const ClaudyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Claudy Voice',
      theme: ThemeData.dark().copyWith(
        scaffoldBackgroundColor: const Color(0xFF121212),
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFFBB86FC),
          secondary: Color(0xFF03DAC6),
        ),
      ),
      home: const VoiceScreen(),
    );
  }
}

class VoiceScreen extends StatefulWidget {
  const VoiceScreen({super.key});

  @override
  State<VoiceScreen> createState() => _VoiceScreenState();
}

class _VoiceScreenState extends State<VoiceScreen> with SingleTickerProviderStateMixin {
  RTCPeerConnection? _peerConnection;
  MediaStream? _localStream;
  bool _isConnected = false;
  String _status = "Desconectado";
  late AnimationController _controller;

  // CAMBIAR ESTO POR LA IP DE TU SERVIDOR/VPS
  final String _serverUrl = 'http://TU_IP_O_DOMINIO:8000'; 

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 2),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _localStream?.dispose();
    _peerConnection?.close();
    _controller.dispose();
    super.dispose();
  }

  Future<void> _toggleConnection() async {
    if (_isConnected) {
      _disconnect();
    } else {
      _connect();
    }
  }

  Future<void> _connect() async {
    setState(() => _status = "Conectando...");
    
    // 1. Pedir permisos
    var status = await Permission.microphone.request();
    if (status != PermissionStatus.granted) {
      setState(() => _status = "Sin permiso de micrófono 🚫");
      return;
    }

    try {
      // 2. Crear Peer Connection
      final config = {
        'iceServers': [
          {'urls': 'stun:stun.l.google.com:19302'},
        ]
      };
      _peerConnection = await createPeerConnection(config);

      // 3. Obtener audio local
      final mediaConstraints = {'audio': true, 'video': false};
      _localStream = await navigator.mediaDevices.getUserMedia(mediaConstraints);
      _localStream!.getTracks().forEach((track) {
        _peerConnection!.addTrack(track, _localStream!);
      });

      // 4. Crear Oferta (SDP)
      RTCSessionDescription offer = await _peerConnection!.createOffer();
      await _peerConnection!.setLocalDescription(offer);

      // 5. Enviar al servidor (Handshake)
      final response = await http.post(
        Uri.parse('$_serverUrl/offer'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'sdp': offer.sdp,
          'type': offer.type,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        RTCSessionDescription answer = RTCSessionDescription(
          data['sdp'],
          data['type'],
        );
        await _peerConnection!.setRemoteDescription(answer);
        
        setState(() {
          _isConnected = true;
          _status = "Conectado con Claudy 💖";
        });
      } else {
        throw Exception("Error en servidor: ${response.statusCode}");
      }

    } catch (e) {
      setState(() => _status = "Error: $e");
      _disconnect();
    }
  }

  void _disconnect() {
    _localStream?.getTracks().forEach((track) => track.stop());
    _peerConnection?.close();
    setState(() {
      _isConnected = false;
      _status = "Desconectado";
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Text(
              "Claudy Direct",
              style: TextStyle(fontSize: 28, fontWeight: FontWeight.w300, letterSpacing: 2),
            ),
            const SizedBox(height: 50),
            GestureDetector(
              onTap: _toggleConnection,
              child: AnimatedBuilder(
                animation: _controller,
                builder: (context, child) {
                  return Container(
                    width: 150,
                    height: 150,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: _isConnected 
                          ? const Color(0xFFBB86FC).withOpacity(0.2)
                          : Colors.grey.withOpacity(0.1),
                      boxShadow: _isConnected ? [
                        BoxShadow(
                          color: const Color(0xFFBB86FC).withOpacity(0.6 * _controller.value),
                          blurRadius: 30 * _controller.value,
                          spreadRadius: 10 * _controller.value,
                        )
                      ] : [],
                    ),
                    child: Icon(
                      _isConnected ? Icons.mic : Icons.mic_off,
                      size: 60,
                      color: _isConnected ? Colors.white : Colors.grey,
                    ),
                  );
                },
              ),
            ),
            const SizedBox(height: 30),
            Text(
              _status,
              style: TextStyle(
                color: _isConnected ? const Color(0xFF03DAC6) : Colors.grey,
                fontSize: 16,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
