from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import json
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Database initialization
def init_db():
    conn = sqlite3.connect('nextrade.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Assets table
    c.execute('''CREATE TABLE IF NOT EXISTS assets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  symbol TEXT NOT NULL,
                  price REAL NOT NULL,
                  change_24h REAL,
                  type TEXT NOT NULL)''')
    
    # User assets table
    c.execute('''CREATE TABLE IF NOT EXISTS user_assets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  asset_id INTEGER NOT NULL,
                  quantity REAL NOT NULL,
                  FOREIGN KEY (user_id) REFERENCES users (id),
                  FOREIGN KEY (asset_id) REFERENCES assets (id))''')
    
    # Transactions table
    c.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  asset_id INTEGER NOT NULL,
                  type TEXT NOT NULL,
                  quantity REAL NOT NULL,
                  price REAL NOT NULL,
                  total REAL NOT NULL,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users (id),
                  FOREIGN KEY (asset_id) REFERENCES assets (id))''')
    
    # Insert sample data
    sample_assets = [
        ('Bitcoin', 'BTC', 45000.50, 2.5, 'crypto'),
        ('Ethereum', 'ETH', 3200.75, 1.8, 'crypto'),
        ('Bonga Points', 'BONGA', 0.05, 0.0, 'points'),
        ('Digital Art #1', 'ART001', 150.00, 15.0, 'nft'),
        ('Litecoin', 'LTC', 120.25, -0.5, 'crypto'),
        ('Premium NFT', 'PNFT001', 450.00, 25.0, 'nft'),
        ('AirTime Credit', 'AIRTIME', 0.95, 0.0, 'points')
    ]
    
    c.executemany('INSERT OR IGNORE INTO assets (name, symbol, price, change_24h, type) VALUES (?, ?, ?, ?, ?)', sample_assets)
    
    conn.commit()
    conn.close()

init_db()

# Database helper functions
def get_db_connection():
    conn = sqlite3.connect('nextrade.db')
    conn.row_factory = sqlite3.Row
    return conn

# Authentication decorator
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/explore')
def explore():
    conn = get_db_connection()
    assets = conn.execute('SELECT * FROM assets').fetchall()
    conn.close()
    return render_template('explore.html', assets=assets)

@app.route('/how-it-works')
def how_it_works():
    return render_template('how_it_works.html')

@app.route('/portfolio')
@login_required
def portfolio():
    return render_template('portfolio.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')
        
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                        (username, email, hashed_password))
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists.', 'error')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/buy-crypto')
@login_required
def buy_crypto():
    conn = get_db_connection()
    crypto_assets = conn.execute('SELECT * FROM assets WHERE type = "crypto"').fetchall()
    user_assets = conn.execute('''
        SELECT a.name, a.symbol, ua.quantity 
        FROM user_assets ua 
        JOIN assets a ON ua.asset_id = a.id 
        WHERE ua.user_id = ? AND a.type = "crypto"
    ''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('buy_crypto.html', assets=crypto_assets, user_assets=user_assets)

@app.route('/sell-points')
@login_required
def sell_points():
    conn = get_db_connection()
    point_assets = conn.execute('SELECT * FROM assets WHERE type = "points"').fetchall()
    user_points = conn.execute('''
        SELECT a.name, a.symbol, ua.quantity 
        FROM user_assets ua 
        JOIN assets a ON ua.asset_id = a.id 
        WHERE ua.user_id = ? AND a.type = "points"
    ''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('sell_points.html', assets=point_assets, user_points=user_points)

@app.route('/nft-marketplace')
@login_required
def nft_marketplace():
    conn = get_db_connection()
    nft_assets = conn.execute('SELECT * FROM assets WHERE type = "nft"').fetchall()
    user_nfts = conn.execute('''
        SELECT a.name, a.symbol, ua.quantity 
        FROM user_assets ua 
        JOIN assets a ON ua.asset_id = a.id 
        WHERE ua.user_id = ? AND a.type = "nft"
    ''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('nft_marketplace.html', assets=nft_assets, user_nfts=user_nfts)

@app.route('/api/buy-asset', methods=['POST'])
@login_required
def buy_asset():
    data = request.get_json()
    asset_id = data.get('asset_id')
    quantity = float(data.get('quantity'))
    
    conn = get_db_connection()
    asset = conn.execute('SELECT * FROM assets WHERE id = ?', (asset_id,)).fetchone()
    
    if not asset:
        return jsonify({'success': False, 'message': 'Asset not found'})
    
    total_cost = asset['price'] * quantity
    
    # Check if user already has this asset
    user_asset = conn.execute('SELECT * FROM user_assets WHERE user_id = ? AND asset_id = ?', 
                             (session['user_id'], asset_id)).fetchone()
    
    if user_asset:
        # Update existing asset
        conn.execute('UPDATE user_assets SET quantity = quantity + ? WHERE user_id = ? AND asset_id = ?',
                    (quantity, session['user_id'], asset_id))
    else:
        # Create new user asset
        conn.execute('INSERT INTO user_assets (user_id, asset_id, quantity) VALUES (?, ?, ?)',
                    (session['user_id'], asset_id, quantity))
    
    # Record transaction
    conn.execute('''INSERT INTO transactions (user_id, asset_id, type, quantity, price, total) 
                    VALUES (?, ?, "buy", ?, ?, ?)''',
                (session['user_id'], asset_id, quantity, asset['price'], total_cost))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True, 
        'message': f'Successfully purchased {quantity} {asset["symbol"]} for ${total_cost:.2f}'
    })

@app.route('/api/sell-asset', methods=['POST'])
@login_required
def sell_asset():
    data = request.get_json()
    asset_id = data.get('asset_id')
    quantity = float(data.get('quantity'))
    
    conn = get_db_connection()
    
    # Check if user has enough of this asset
    user_asset = conn.execute('SELECT * FROM user_assets WHERE user_id = ? AND asset_id = ?', 
                             (session['user_id'], asset_id)).fetchone()
    
    if not user_asset or user_asset['quantity'] < quantity:
        return jsonify({'success': False, 'message': 'Insufficient balance'})
    
    asset = conn.execute('SELECT * FROM assets WHERE id = ?', (asset_id,)).fetchone()
    total_value = asset['price'] * quantity
    
    # Update user asset
    if user_asset['quantity'] == quantity:
        # Remove asset if selling all
        conn.execute('DELETE FROM user_assets WHERE user_id = ? AND asset_id = ?', 
                    (session['user_id'], asset_id))
    else:
        # Update quantity
        conn.execute('UPDATE user_assets SET quantity = quantity - ? WHERE user_id = ? AND asset_id = ?',
                    (quantity, session['user_id'], asset_id))
    
    # Record transaction
    conn.execute('''INSERT INTO transactions (user_id, asset_id, type, quantity, price, total) 
                    VALUES (?, ?, "sell", ?, ?, ?)''',
                (session['user_id'], asset_id, quantity, asset['price'], total_value))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True, 
        'message': f'Successfully sold {quantity} {asset["symbol"]} for ${total_value:.2f}'
    })

@app.route('/api/user-assets')
@login_required
def get_user_assets():
    conn = get_db_connection()
    assets = conn.execute('''
        SELECT a.name, a.symbol, a.price, ua.quantity, (a.price * ua.quantity) as total_value
        FROM user_assets ua 
        JOIN assets a ON ua.asset_id = a.id 
        WHERE ua.user_id = ?
    ''', (session['user_id'],)).fetchall()
    
    assets_list = []
    for asset in assets:
        assets_list.append({
            'name': asset['name'],
            'symbol': asset['symbol'],
            'price': asset['price'],
            'quantity': asset['quantity'],
            'total_value': asset['total_value']
        })
    
    conn.close()
    return jsonify(assets_list)

if __name__ == '__main__':
    init_db()  # Initialize database on startup
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)