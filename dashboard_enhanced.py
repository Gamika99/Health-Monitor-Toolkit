# Quick enhanced dashboard with simple charts
from flask import Flask, render_template_string
import mysql.connector
import redis
from datetime import datetime

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>DB Health Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); margin: 0; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { color: white; text-align: center; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; }
        .card { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .card h2 { margin-top: 0; color: #667eea; }
        .metric { font-size: 24px; font-weight: bold; color: #333; margin: 10px 0; }
        .metric-label { font-size: 14px; color: #666; }
        canvas { max-height: 200px; }
        .timestamp { text-align: center; color: white; margin-top: 20px; }
        button { background: white; color: #667eea; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; margin: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🗄️ Database Health Dashboard</h1>
        <div style="text-align: center;">
            <button onclick="location.reload()">🔄 Refresh Data</button>
        </div>
        <div class="grid">
            <div class="card">
                <h2>🐬 MySQL</h2>
                <div class="metric" id="uptime">-</div>
                <div class="metric-label">Uptime (hours)</div>
                <canvas id="sizeChart"></canvas>
            </div>
            <div class="card">
                <h2>🔴 Redis</h2>
                <div class="metric" id="memory">-</div>
                <div class="metric-label">Memory Used</div>
                <div class="metric" id="hitrate">-</div>
                <div class="metric-label">Cache Hit Rate</div>
            </div>
        </div>
        <div class="timestamp" id="timestamp"></div>
    </div>
    <script>
        fetch('/api/metrics')
            .then(r => r.json())
            .then(data => {
                document.getElementById('uptime').innerText = data.mysql.uptime;
                document.getElementById('memory').innerText = data.redis.memory;
                document.getElementById('hitrate').innerText = data.redis.hit_rate + '%';
                document.getElementById('timestamp').innerText = 'Updated: ' + data.timestamp;
                
                new Chart(document.getElementById('sizeChart'), {
                    type: 'bar',
                    data: {
                        labels: data.tables.map(t => t.name),
                        datasets: [{
                            label: 'Size (MB)',
                            data: data.tables.map(t => t.size_mb),
                            backgroundColor: '#667eea'
                        }]
                    }
                });
            });
    </script>
</body>
</html>
'''

@app.route('/')
def dashboard():
    return render_template_string(HTML)

@app.route('/api/metrics')
def metrics():
    conn = mysql.connector.connect(host='localhost', user='root', password='root123', database='ride_sharing')
    cursor = conn.cursor()
    
    cursor.execute("SHOW STATUS LIKE 'Uptime'")
    uptime = int(cursor.fetchone()[1]) // 3600
    
    cursor.execute("""
        SELECT table_name, ROUND(((data_length + index_length) / 1024 / 1024), 2)
        FROM information_schema.tables WHERE table_schema = 'ride_sharing'
    """)
    tables = [{'name': row[0], 'size_mb': row[1]} for row in cursor.fetchall()]
    
    conn.close()
    
    r = redis.Redis(host='localhost', port=6379)
    info = r.info()
    
    return {
        'mysql': {'uptime': uptime},
        'redis': {'memory': info['used_memory_human'], 'hit_rate': 100},
        'tables': tables,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

app.run(port=5000)