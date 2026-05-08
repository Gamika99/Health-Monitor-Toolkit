#!/usr/bin/env python3
"""
Redis Monitoring Script
Monitors Redis health metrics and cache performance
"""

import redis
import time
from datetime import datetime
from tabulate import tabulate
import sys

class RedisMonitor:
    def __init__(self, host='localhost', port=6379, db=0):
        try:
            self.client = redis.Redis(host=host, port=port, db=db, decode_responses=True)
            self.client.ping()
            print("✅ Connected to Redis successfully")
        except redis.ConnectionError:
            print("❌ Failed to connect to Redis")
            sys.exit(1)
    
    def get_info(self):
        """Get Redis INFO metrics"""
        info = self.client.info()
        return info
    
    def get_memory_usage(self):
        """Get memory usage statistics"""
        info = self.get_info()
        memory_stats = {
            'used_memory': f"{info['used_memory_human']}",
            'used_memory_peak': f"{info['used_memory_peak_human']}",
            'mem_fragmentation_ratio': f"{info['mem_fragmentation_ratio']:.2f}",
            'maxmemory': info.get('maxmemory_human', 'unlimited')
        }
        return memory_stats
    
    def get_connections(self):
        """Get connection statistics"""
        info = self.get_info()
        return {
            'connected_clients': info['connected_clients'],
            'blocked_clients': info['blocked_clients'],
            'total_connections_received': info['total_connections_received']
        }
    
    def get_keys_stats(self):
        """Get key statistics"""
        info = self.get_info()
        return {
            'total_keys': info['db0']['keys'] if 'db0' in info else 0,
            'expires_keys': info['db0']['expires'] if 'db0' in info else 0,
            'evicted_keys': info['evicted_keys'],
            'expired_keys': info['expired_keys']
        }
    
    def get_hit_rate(self):
        """Calculate cache hit ratio"""
        info = self.get_info()
        hits = info['keyspace_hits']
        misses = info['keyspace_misses']
        total = hits + misses
        
        if total > 0:
            hit_rate = (hits / total) * 100
        else:
            hit_rate = 0
        
        return {
            'hits': hits,
            'misses': misses,
            'hit_rate': f"{hit_rate:.2f}%"
        }
    
    def test_cache_operations(self):
        """Test basic cache operations"""
        test_key = "test:monitor"
        test_value = "Redis monitoring test"
        
        # Set test value
        self.client.setex(test_key, 10, test_value)
        
        # Get test value
        retrieved = self.client.get(test_key)
        
        # Delete test key
        self.client.delete(test_key)
        
        return retrieved == test_value
    
    def get_slow_log(self):
        """Get slow query log"""
        slow_logs = self.client.slowlog_get(10)
        return slow_logs
    
    def run_monitor(self):
        """Run complete Redis health check"""
        print("\n" + "="*60)
        print(f"🔴 REDIS HEALTH MONITORING REPORT")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Memory Usage
        print("\n📊 MEMORY USAGE:")
        memory_stats = self.get_memory_usage()
        print(tabulate(memory_stats.items(), headers=['Metric', 'Value'], tablefmt='grid'))
        
        # Connection Stats
        print("\n🔌 CONNECTION STATISTICS:")
        conn_stats = self.get_connections()
        print(tabulate(conn_stats.items(), headers=['Metric', 'Value'], tablefmt='grid'))
        
        # Keyspace Statistics
        print("\n🔑 KEYSPACE STATISTICS:")
        keys_stats = self.get_keys_stats()
        print(tabulate(keys_stats.items(), headers=['Metric', 'Value'], tablefmt='grid'))
        
        # Cache Performance
        print("\n⚡ CACHE PERFORMANCE:")
        hit_stats = self.get_hit_rate()
        print(tabulate(hit_stats.items(), headers=['Metric', 'Value'], tablefmt='grid'))
        
        # Test cache operations
        print("\n🧪 CACHE OPERATIONS TEST:")
        if self.test_cache_operations():
            print("   ✅ Basic cache operations: WORKING")
        else:
            print("   ❌ Cache operations: FAILED")
        
        # Slow Log (if any)
        slow_logs = self.get_slow_log()
        if slow_logs:
            print(f"\n🐌 SLOW QUERY LOG (Last {len(slow_logs)}):")
            for log in slow_logs[:5]:
                print(f"   - Command: {' '.join(log[3][:2])}")
                print(f"     Duration: {log[1]} microseconds")
        
        # Recommendations
        print("\n💡 RECOMMENDATIONS:")
        hit_rate_val = float(hit_stats['hit_rate'].replace('%', ''))
        if hit_rate_val < 80:
            print("   ⚠️  Low cache hit ratio. Review caching strategy")
        if int(keys_stats['evicted_keys']) > 100:
            print("   ⚠️  High eviction rate. Increase maxmemory or review TTLs")
        if int(conn_stats['connected_clients']) > 100:
            print("   ⚠️  High client count. Consider connection pooling")
        
        print("\n" + "="*60)

if __name__ == "__main__":
    monitor = RedisMonitor()
    monitor.run_monitor()