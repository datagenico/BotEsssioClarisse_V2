#!/usr/bin/env python3
"""
Landing Page Server - Esssentiardo AI
Serves the Netflix-style profile selector as the main landing page.
"""

from flask import Flask, send_file, redirect
import os

app = Flask(__name__, static_folder='public')

# Get the directory where this script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.route('/')
def index():
    """Serve the profile selection page as the landing page."""
    return send_file(os.path.join(BASE_DIR, 'public', 'select-profile.html'))

@app.route('/public/<path:filename>')
def serve_public(filename):
    """Serve static files from public directory."""
    return send_file(os.path.join(BASE_DIR, 'public', filename))

@app.route('/chat')
def chat():
    """Redirect to Chainlit (will be configured with proper domain later)."""
    # This will redirect to Chainlit running on port 8003
    return redirect('http://localhost:8003')

if __name__ == '__main__':
    print("=" * 60)
    print("🌟 Esssentiardo AI - Landing Page Server")
    print("=" * 60)
    print("📍 Landing page: http://localhost:5000")
    print("🤖 Chainlit chat: http://localhost:8003")
    print("\n✨ Abre http://localhost:5000 para ver el selector de perfil")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=False)
