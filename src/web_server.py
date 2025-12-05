import logging
import os
import sqlite3
import time
from functools import wraps
from datetime import timedelta
from flask import Flask, render_template, jsonify, request, Response, redirect
from flask_jwt_extended import JWTManager, create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from datetime import datetime
from user_manager import UserManager
from position_manager import PositionManager  # Ajouté pour connecter le dashboard
from config import config  # Ajouté pour config.INITIAL_CAPITAL

class WebServer:
    """Web dashboard for the trading bot with JWT authentication."""
   
    def __init__(self, database, arbitrage_engine, host='0.0.0.0', port=5000):
        """
        Initialize web server.
       
        Args:
            database: Database instance
            arbitrage_engine: Arbitrage engine instance
            host: Host to bind to
            port: Port to bind to
        """
        # Get absolute paths for static and template folders
        import os
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        static_folder = os.path.join(base_dir, 'web', 'static')
        template_folder = os.path.join(base_dir, 'web', 'templates')
       
        self.app = Flask(__name__,
                         static_folder=static_folder,
                         template_folder=template_folder)
       
        # JWT Configuration
        self.app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', os.urandom(32).hex())
        self.app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
        self.app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)
       
        self.jwt = JWTManager(self.app)
        self.user_manager = UserManager()
       
        # Security: Rate Limiting
        self.limiter = Limiter(
            get_remote_address,
            app=self.app,
            default_limits=["2000 per day", "500 per hour"],
            storage_uri="memory://"
        )
       
        self.host = host
        self.port = port
        self.db = database
        self.engine = arbitrage_engine
       
        # Ajouté : Instance globale du position_manager (lié à l'engine)
        self.position_manager = PositionManager(config.INITIAL_CAPITAL)  # Initialisé ici pour dashboard
       
        self._setup_routes()
       
    def _setup_routes(self):
        """Set up Flask routes with JWT authentication."""
       
        @self.app.route('/')
        def index():
            """Serve the main dashboard page."""
            return render_template('index.html')
       
        # Authentication endpoints
        @self.app.route('/api/login', methods=['POST'])
        @self.limiter.limit("5 per minute")
        def login():
            """Login endpoint - returns JWT tokens."""
            data = request.get_json()
            username = data.get('username')
            password = data.get('password')
           
            if not username or not password:
                return jsonify({'error': 'Missing credentials'}), 400
           
            # Add 1s delay to prevent brute force
            time.sleep(1)
           
            if self.user_manager.authenticate(username, password):
                access_token = create_access_token(identity=username)
                refresh_token = create_refresh_token(identity=username)
                user = self.user_manager.get_user(username)
               
                return jsonify({
                    'access_token': access_token,
                    'refresh_token': refresh_token,
                    'user': user
                }), 200
           
            return jsonify({'error': 'Invalid credentials'}), 401
       
        @self.app.route('/api/refresh', methods=['POST'])
        @jwt_required(refresh=True)
        def refresh():
            """Refresh access token using refresh token."""
            current_user = get_jwt_identity()
            access_token = create_access_token(identity=current_user)
            return jsonify({'access_token': access_token}), 200
       
        @self.app.route('/api/logout', methods=['POST'])
        @jwt_required()
        def logout():
            """Logout endpoint (client should discard tokens)."""
            return jsonify({'message': 'Logged out successfully'}), 200
       
        # Protected API endpoints
        @self.app.route('/api/status')
        @jwt_required()  # Réactivé pour sécurité
        @self.limiter.limit("100 per minute")
        def get_status():
            """Get bot status."""
            status = self.position_manager.get_status()
            status['running'] = self.engine.running
            return jsonify(status)
       
        @self.app.route('/api/trades')
        @jwt_required()  # Réactivé pour sécurité
        @self.limiter.limit("100 per minute")
        def get_trades():
            """Get recent trades."""
            limit = request.args.get('limit', 50, type=int)
            trades = self.db.get_recent_trades(limit)
            return jsonify(trades)
       
        @self.app.route('/api/positions')
        @jwt_required()  # Réactivé pour sécurité
        @self.limiter.limit("100 per minute")
        def get_positions():
            """Get open positions."""
            positions = list(self.position_manager.positions.values())
            return jsonify({
                'positions': [pos.__dict__ for pos in positions],
                'num_positions': len(positions)
            })
       
        @self.app.route('/api/performance')
        @jwt_required()  # Réactivé pour sécurité
        @self.limiter.limit("100 per minute")
        def get_performance():
            """Get performance metrics."""
            limit = request.args.get('limit', 30, type=int)
            metrics = self.db.get_recent_metrics(limit)
            return jsonify(metrics)
       
        @self.app.route('/api/funding_rates')
        @jwt_required()  # Réactivé pour sécurité
        @self.limiter.limit("100 per minute")
        def get_funding_rates():
            """Get latest funding rates with timeout protection."""
            try:
                self.db.conn.execute("PRAGMA busy_timeout = 3000")  # 3 second max
                rates = self.db.get_latest_funding_rates()
                return jsonify({"funding_rates": rates})
            except sqlite3.OperationalError as e:
                logger.error(f"Funding rates query timeout: {e}")
                return jsonify({"funding_rates": [], "error": "Query timeout"}), 503
            except Exception as e:
                logger.error(f"Funding rates query error: {e}")
                return jsonify({"funding_rates": [], "error": "Internal error"}), 500
       
        @self.app.route('/api/stream')
        @jwt_required()
        @self.limiter.limit("10 per minute")
        def stream():
            """Server-Sent Events stream for real-time updates."""
            def generate():
                while True:
                    status = {
                        'total_capital': self.position_manager.get_total_capital(),
                        'available_capital': self.position_manager.get_available_capital(),
                        'total_pnl': self.position_manager.get_total_pnl(),
                        'num_positions': len(self.position_manager.get_all_positions()),
                        'timestamp': time.time()
                    }
                    yield f"data: {json.dumps(status)}\n\n"
                    time.sleep(2)
           
            return self.app.response_class(generate(), mimetype='text/event-stream')
       
        @self.app.route('/api/health')
        def health_check():
            """Health check endpoint (no auth required)."""
            status = {
                'status': 'healthy' if self.engine.running else 'stopped',
                'engine_running': self.engine.running,
                'opportunities_found': self.engine.opportunities_found,
                'trades_executed': self.engine.trades_executed,
                'timestamp': time.time()
            }
            return jsonify(status), 200 if self.engine.running else 503
       
        @self.app.route('/api/settings', methods=['GET', 'POST'])
        @jwt_required()
        @self.limiter.limit("5 per minute")
        def handle_settings():
            """Get or update bot settings."""
            import config
           
            if request.method == 'POST':
                data = request.json
               
                if 'max_position_size' in data:
                    try:
                        new_size = float(data['max_position_size'])
                        if 10 <= new_size <= 10000:
                            config.MAX_POSITION_SIZE = new_size
                            self.engine.risk_manager.max_position_size = new_size
                    except ValueError:
                        pass
               
                return jsonify({'status': 'success', 'message': 'Settings updated'})
           
            return jsonify({
                'max_position_size': config.MAX_POSITION_SIZE,
                'max_exposure_pct': config.MAX_EXPOSURE_PCT
            })
   
    def _enforce_https(self):
        """Middleware to enforce HTTPS and add security headers."""
        @self.app.before_request
        def before_request():
            if request.path == '/api/health':
                return None
           
            environment = os.getenv('ENVIRONMENT', 'production').lower()
            if environment == 'production':
                if not request.is_secure and request.headers.get('X-Forwarded-Proto', 'http') != 'https':
                    url = request.url.replace('http://', 'https://', 1)
                    return redirect(url, code=301)
       
        @self.app.after_request
        def after_request(response):
            environment = os.getenv('ENVIRONMENT', 'production').lower()
           
            if environment == 'production':
                response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
           
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
            response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
            response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
           
            return response
   
    def _validate_ssl_certificates(self, cert_path, key_path):
        """
        Validate SSL certificates.
       
        Args:
            cert_path: Path to certificate file
            key_path: Path to private key file
           
        Returns:
            tuple: (is_valid, error_message)
        """
        import ssl
        from datetime import datetime
       
        try:
            if not os.path.exists(cert_path):
                return False, f"Certificate file not found: {cert_path}"
           
            if not os.path.exists(key_path):
                return False, f"Private key file not found: {key_path}"
           
            key_stat = os.stat(key_path)
            if key_stat.st_mode & 0o077:
                print(f"[WARNING] Private key has insecure permissions. Run: chmod 600 {key_path}")
           
            try:
                import OpenSSL.crypto
               
                with open(cert_path, 'r') as f:
                    cert_data = f.read()
               
                cert = OpenSSL.crypto.load_certificate(OpenSSL.crypto.FILETYPE_PEM, cert_data)
               
                not_after = cert.get_notAfter().decode('ascii')
                expiry_date = datetime.strptime(not_after, '%Y%m%d%H%M%SZ')
                days_until_expiry = (expiry_date - datetime.now()).days
               
                if days_until_expiry < 0:
                    return False, f"Certificate expired {abs(days_until_expiry)} days ago"
                elif days_until_expiry < 30:
                    print(f"[WARNING] Certificate expires in {days_until_expiry} days. Please renew soon.")
               
                print(f"[OK] Certificate valid for {days_until_expiry} more days")
               
            except ImportError:
                print(f"[WARNING] pyOpenSSL not installed. Skipping certificate validation.")
                print(f" Install with: pip install pyOpenSSL")
           
            return True, None
           
        except Exception as e:
            return False, f"Certificate validation error: {e}"
   
    def run(self):
        """Run the web server with HTTPS enforcement."""
        from flask import redirect
       
        environment = os.getenv('ENVIRONMENT', 'production').lower()
        cert_path = os.getenv('SSL_CERT_PATH', 'cert.pem')
        key_path = os.getenv('SSL_KEY_PATH', 'key.pem')
       
        print("\n" + "=" * 60)
        print(f"[WEB SERVER] Starting in {environment.upper()} mode")
        print("=" * 60)
       
        if environment == 'production':
            self.app.config['JWT_COOKIE_SECURE'] = True
            self.app.config['JWT_COOKIE_CSRF_PROTECT'] = True
            self.app.config['SESSION_COOKIE_SECURE'] = True
            self.app.config['SESSION_COOKIE_HTTPONLY'] = True
            self.app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'
       
        ssl_context = None
       
        if os.path.exists(cert_path) and os.path.exists(key_path):
            is_valid, error_msg = self._validate_ssl_certificates(cert_path, key_path)
           
            if not is_valid:
                print(f"[ERROR] {error_msg}")
                if environment == 'production':
                    print(f"[FATAL] Cannot start in production mode without valid SSL certificates")
                    print(f" Please generate certificates with: python generate_cert.py")
                    return
                else:
                    print(f"[WARNING] Continuing in development mode without HTTPS")
            else:
                ssl_context = (cert_path, key_path)
                print(f"[SECURITY] [OK] HTTPS Enabled")
                print(f" Certificate: {cert_path}")
                print(f" Private Key: {key_path}")
                self._enforce_https()
        else:
            print(f"[WARNING] SSL certificates not found:")
            print(f" Looking for: {cert_path} and {key_path}")
           
            if environment == 'production':
                print(f"[FATAL] Cannot start in production mode without SSL certificates")
                print(f"\nTo generate self-signed certificates for testing:")
                print(f" python generate_cert.py")
                print(f"\nFor production, use Let's Encrypt:")
                print(f" certbot certonly --standalone -d yourdomain.com")
                print(f" export SSL_CERT_PATH=/etc/letsencrypt/live/yourdomain.com/fullchain.pem")
                print(f" export SSL_KEY_PATH=/etc/letsencrypt/live/yourdomain.com/privkey.pem")
                return
            else:
                print(f"[WARNING] [!] Starting in HTTP mode (development only)")
                print(f" This is INSECURE and should NEVER be used in production!")
                print(f" Generate certificates with: python generate_cert.py")
       
        if environment == 'production':
            if self.host == '0.0.0.0':
                print(f"[WARNING] Server binding to 0.0.0.0 (all interfaces)")
                print(f" Make sure firewall is configured properly")
           
            if ssl_context is None:
                print(f"[FATAL] Production mode requires HTTPS. Exiting.")
                return
           
            print(f"[SECURITY] Production security features enabled:")
            print(f" [OK] HTTPS enforced")
            print(f" [OK] HSTS headers enabled")
            print(f" [OK] Secure cookies enabled")
            print(f" [OK] CSP headers enabled")
            print(f" [OK] Rate limiting enabled")
        else:
            print(f"[WARNING] Development mode - Security features relaxed")
            print(f" DO NOT use in production!")
       
        print("=" * 60)
        print(f"[WEB SERVER] Starting on {self.host}:{self.port}")
        if ssl_context:
            print(f"[WEB SERVER] Access at: https://{self.host if self.host != '0.0.0.0' else 'localhost'}:{self.port}")
        else:
            print(f"[WEB SERVER] Access at: http://{self.host if self.host != '0.0.0.0' else 'localhost'}:{self.port}")
        print("=" * 60 + "\n")
       
        try:
            self.app.run(
                host=self.host,
                port=self.port,
                debug=(environment == 'development'),
                ssl_context=ssl_context
            )
        except Exception as e:
            print(f"[ERROR] Failed to start web server: {e}")
            raise