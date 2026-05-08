#!/usr/bin/env python3
"""
Web Dashboard for Database Health Monitoring
Access at: http://localhost:5000
"""

from flask import Flask, render_template_string, jsonify
import mysql.connector
import redis
from datetime import datetime
import json

app = Flask(__name__)

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>DB Health Toolkit - Dashboard</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .status-bar {
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .status-online { background: #4CAF50; box-shadow: 0 0 5px #4CAF50; }
        .status-offline { background: #f44336; }
        
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .card {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.3s;
        }
        .card:hover {
            transform: translateY(-5px);
        }
        .card h2 {
            color: #667eea;
            margin-bottom: 15px;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        .metric {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #eee;
        }
        .metric-label {
            font-weight: bold;
            color: #555;
        }
        .metric-value {
            font-family: monospace;
            font-size: 1.2em;
            color: #333;
        }
        .good { color: #4CAF50; }
        .warning { color: #ff9800; }
        .critical { color: #f44336; }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        th, td {
            padding: 8px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #667eea;
            color: white;
        }
        .refresh-btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            margin-bottom: 20px;
            font-size: 16px;
        }
        .refresh-btn:hover {
            background: #5a67d8;
        }
        .timestamp {
            text-align: center;
            color: white;
            margin-top: 20px;
            font-size: 0.9em;
        }
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }
        .loading {
            animation: pulse 1s infinite;
        }
    </style>
    <script>
        function refreshData() {
            fetch('/api/metrics')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('mysql-metrics').innerHTML = generateMySQLHTML(data.mysql);
                    document.getElementById('redis-metrics').innerHTML = generateRedisHTML(data.redis);
                    document.getElementById('tables').innerHTML = generateTablesHTML(data.tables);
                    document.getElementById('timestamp').innerText = 'Last updated: ' + data.timestamp;
                });
        }
        
        function generateMySQLHTML(mysql) {
            if (!mysql.connected) return '<p style="color:red;">❌ MySQL Not Connected</p>';
            return `
                <div class="metric"><span class="metric-label">📊 Uptime:</span><span class="metric-value">${mysql.uptime_hours} hours</span></div>
                <div class="metric"><span class="metric-label">🔌 Active Connections:</span><span class="metric-value">${mysql.connections}</span></div>
                <div class="metric"><span class="metric-label">🐌 Slow Queries:</span><span class="metric-value ${mysql.slow_queries > 0 ? 'warning' : 'good'}">${mysql.slow_queries}</span></div>
                <div class="metric"><span class="metric-label">💾 Database Size:</span><span class="metric-value">${mysql.db_size} MB</span></div>
            `;
        }
        
        function generateRedisHTML(redis) {
            if (!redis.connected) return '<p style="color:red;">❌ Redis Not Connected</p>';
            return `
                <div class="metric"><span class="metric-label">💾 Memory Used:</span><span class="metric-value">${redis.memory_used}</span></div>
                <div class="metric"><span class="metric-label">📊 Cache Hit Rate:</span><span class="metric-value ${redis.hit_rate < 80 ? 'warning' : 'good'}">${redis.hit_rate}%</span></div>
                <div class="metric"><span class="metric-label">🔌 Connected Clients:</span><span class="metric-value">${redis.connected_clients}</span></div>
                <div class="metric"><span class="metric-label">🔑 Total Keys:</span><span class="metric-value">${redis.total_keys}</span></div>
            `;
        }
        
        function generateTablesHTML(tables) {
            if (!tables.length) return '<p>No tables found</p>';
            let html = '<table><tr><th>Table Name</th><th>Size (MB)</th></tr>';
            tables.forEach(table => {
                html += `<tr><td>${table.name}</td><td>${table.size_mb}</td></tr>`;
            });
            html += '</table>';
            return html;
        }
        
        setInterval(refreshData, 5000);
        window.onload = refreshData;
    </script>
</head>
<body>
    <div class="container">
        <h1>🗄️ Database Health Monitoring Toolkit</h1>
        
        <div class="status-bar">
            <span class="status-indicator status-online"></span> MySQL & Redis Connected
            <button class="refresh-btn" onclick="refreshData()">🔄 Refresh Now</button>
        </div>
        
        <div class="grid">
            <div class="card">
                <h2>🐬 MySQL Health</h2>
                <div id="mysql-metrics">Loading...</div>
            </div>
            
            <div class="card">
                <h2>🔴 Redis Health</h2>
                <div id="redis-metrics">Loading...</div>
            </div>
            
            <div class="card">
                <h2>📈 Table Sizes</h2>
                <div id="tables">Loading...</div>
            </div>
        </div>
        
        <div class="timestamp" id="timestamp"></div>
    </div>
</body>
</html>
'''

def get_mysql_metrics():
    """Fetch MySQL metrics"""
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root123',
            database='ride_sharing'
        )
        cursor = conn.cursor()
        
        # Get uptime
        cursor.execute("SHOW STATUS LIKE 'Uptime'")
        uptime = int(cursor.fetchone()[1])
        
        # Get connections
        cursor.execute("SHOW STATUS LIKE 'Threads_connected'")
        connections = int(cursor.fetchone()[1])
        
        # Get slow queries
        cursor.execute("SHOW STATUS LIKE 'Slow_queries'")
        slow_queries = int(cursor.fetchone()[1])
        
        # Get database size
        cursor.execute("""
            SELECT ROUND(SUM(data_length + index_length) / 1024 / 1024, 2)
            FROM information_schema.tables
            WHERE table_schema = 'ride_sharing'
        """)
        db_size = cursor.fetchone()[0] or 0
        
        conn.close()
        
        return {
            'connected': True,
            'uptime_hours': round(uptime / 3600, 1),
            'connections': connections,
            'slow_queries': slow_queries,
            'db_size': db_size
        }
    except Exception as e:
        return {'connected': False, 'error': str(e)}

def get_redis_metrics():
    """Fetch Redis metrics"""
    try:
        r = redis.Redis(host='localhost', port=6379, decode_responses=True)
        r.ping()
        
        info = r.info()
        
        hits = info.get('keyspace_hits', 0)
        misses = info.get('keyspace_misses', 0)
        total = hits + misses
        hit_rate = round((hits / total * 100), 1) if total > 0 else 0
        
        return {
            'connected': True,
            'memory_used': info.get('used_memory_human', 'N/A'),
            'hit_rate': hit_rate,
            'connected_clients': info.get('connected_clients', 0),
            'total_keys': info.get('db0', {}).get('keys', 0)
        }
    except Exception as e:
        return {'connected': False, 'error': str(e)}

def get_table_sizes():
    """Get table sizes"""
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root123',
            database='ride_sharing'
        )
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT table_name, 
                   ROUND(((data_length + index_length) / 1024 / 1024), 2) as size_mb
            FROM information_schema.tables
            WHERE table_schema = 'ride_sharing'
            ORDER BY size_mb DESC
        """)
        
        tables = [{'name': row[0], 'size_mb': row[1]} for row in cursor.fetchall()]
        conn.close()
        return tables
    except:
        return []

@app.route('/')
def dashboard():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/metrics')
def api_metrics():
    return jsonify({
        'mysql': get_mysql_metrics(),
        'redis': get_redis_metrics(),
        'tables': get_table_sizes(),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

if __name__ == '__main__':
    print("=" * 50)
    print("🌐 Web Dashboard Starting...")
    print("=" * 50)
    print("📊 Open your browser and go to: http://localhost:5000")
    print("🔄 Dashboard auto-refreshes every 5 seconds")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)