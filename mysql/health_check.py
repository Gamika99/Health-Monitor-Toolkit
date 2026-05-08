#!/usr/bin/env python3
"""
MySQL Health Check Script
Monitors database health metrics and outputs status
"""

import mysql.connector
from mysql.connector import Error
import sys
from datetime import datetime
from tabulate import tabulate
import time

class MySQLHealthChecker:
    def __init__(self, host='localhost', user='root', password='root123', database='ride_sharing'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return True
        except Error as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    def check_connection(self):
        """Test basic connectivity"""
        if self.connect():
            print("✅ Database connection: SUCCESS")
            self.connection.close()
            return True
        return False
    
    def get_table_sizes(self):
        """Get size of each table in MB"""
        query = """
        SELECT 
            table_name,
            ROUND(((data_length + index_length) / 1024 / 1024), 2) AS size_mb
        FROM information_schema.tables
        WHERE table_schema = %s
        ORDER BY size_mb DESC;
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (self.database,))
        results = cursor.fetchall()
        cursor.close()
        
        return results
    
    def get_connection_count(self):
        """Get number of active connections"""
        query = "SHOW STATUS LIKE 'Threads_connected';"
        cursor = self.connection.cursor()
        cursor.execute(query)
        result = cursor.fetchone()
        cursor.close()
        return int(result[1]) if result else 0
    
    def get_uptime(self):
        """Get database uptime in seconds"""
        query = "SHOW STATUS LIKE 'Uptime';"
        cursor = self.connection.cursor()
        cursor.execute(query)
        result = cursor.fetchone()
        cursor.close()
        return int(result[1]) if result else 0
    
    def get_slow_queries_count(self):
        """Get count of slow queries"""
        query = "SHOW STATUS LIKE 'Slow_queries';"
        cursor = self.connection.cursor()
        cursor.execute(query)
        result = cursor.fetchone()
        cursor.close()
        return int(result[1]) if result else 0
    
    def check_table_status(self):
        """Check table status for corruption"""
        query = "CHECK TABLE users, rides, payments;"
        cursor = self.connection.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        return results
    
    def run_health_check(self):
        """Run complete health check"""
        if not self.connect():
            return False
        
        print("\n" + "="*60)
        print(f"🔍 MYSQL HEALTH CHECK REPORT")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Connection check
        uptime_seconds = self.get_uptime()
        uptime_hours = uptime_seconds / 3600
        print(f"\n📊 GENERAL STATISTICS:")
        print(f"   Uptime: {uptime_hours:.1f} hours ({uptime_seconds} seconds)")
        print(f"   Active connections: {self.get_connection_count()}")
        print(f"   Slow queries (since start): {self.get_slow_queries_count()}")
        
        # Table sizes
        print(f"\n📈 TABLE SIZES:")
        table_sizes = self.get_table_sizes()
        print(tabulate(table_sizes, headers=['Table Name', 'Size (MB)'], tablefmt='grid'))
        
        # Table status check
        print(f"\n🔧 TABLE INTEGRITY CHECK:")
        status_results = self.check_table_status()
        for result in status_results:
            status_emoji = "✅" if result[3] == 'OK' else "❌"
            print(f"   {status_emoji} {result[0]}.{result[1]}: {result[3]}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        if self.get_slow_queries_count() > 0:
            print("   ⚠️  Slow queries detected - Consider adding indexes")
        if self.get_connection_count() > 10:
            print("   ⚠️  High connection count - Consider connection pooling")
        
        self.connection.close()
        return True

if __name__ == "__main__":
    checker = MySQLHealthChecker()
    checker.run_health_check()
EOF