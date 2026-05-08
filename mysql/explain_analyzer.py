#!/usr/bin/env python3
"""
SQL EXPLAIN Analyzer
Analyzes query performance and recommends indexes
"""

import mysql.connector
from tabulate import tabulate
import re

class ExplainAnalyzer:
    def __init__(self):
        self.connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root123',
            database='ride_sharing'
        )
        self.cursor = self.connection.cursor()
    
    def analyze_query(self, query):
        """Run EXPLAIN on a query and analyze results"""
        print(f"\n📊 Analyzing query:\n{query}\n")
        
        explain_query = f"EXPLAIN {query}"
        self.cursor.execute(explain_query)
        results = self.cursor.fetchall()
        
        # Get column names
        columns = [desc[0] for desc in self.cursor.description]
        
        print("EXPLAIN Output:")
        print(tabulate(results, headers=columns, tablefmt='grid'))
        
        # Analyze performance issues
        issues = []
        recommendations = []
        
        for row in results:
            row_dict = dict(zip(columns, row))
            
            # Check for full table scan
            if row_dict.get('type') == 'ALL':
                issues.append(f"❌ Full table scan on: {row_dict.get('table')}")
                recommendations.append(f"📌 Add index on columns in WHERE clause for {row_dict.get('table')}")
            
            # Check for missing keys
            if row_dict.get('key') is None and row_dict.get('Extra') != 'No tables used':
                issues.append(f"⚠️  No index used for table: {row_dict.get('table')}")
                recommendations.append(f"📌 Create index on {row_dict.get('table')}")
            
            # Check for filesort
            if 'Using filesort' in str(row_dict.get('Extra', '')):
                issues.append(f"🔄 Filesort detected on {row_dict.get('table')}")
                recommendations.append(f"📌 Add index on ORDER BY columns")
            
            # Check for temporary table
            if 'Using temporary' in str(row_dict.get('Extra', '')):
                issues.append(f"📋 Temporary table used for {row_dict.get('table')}")
                recommendations.append(f"📌 Optimize GROUP BY or DISTINCT with indexes")
        
        return issues, recommendations
    
    def recommend_indexes(self):
        """Recommend missing indexes based on common queries"""
        test_queries = [
            "SELECT * FROM rides WHERE user_id = 1",
            "SELECT * FROM rides WHERE status = 'completed'",
            "SELECT * FROM payments WHERE payment_status = 'pending'",
            "SELECT user_id, COUNT(*) FROM rides GROUP BY user_id",
            "SELECT * FROM rides ORDER BY created_at DESC LIMIT 10"
        ]
        
        all_recommendations = set()
        
        for query in test_queries:
            _, recs = self.analyze_query(query)
            all_recommendations.update(recs)
        
        print("\n" + "="*60)
        print("📈 INDEX RECOMMENDATIONS")
        print("="*60)
        for rec in all_recommendations:
            print(f"• {rec}")
        
        # Specific index creation statements
        print("\n🔧 Suggested Index Creation Statements:")
        print("""
CREATE INDEX idx_user_id ON rides(user_id);
CREATE INDEX idx_status ON rides(status);
CREATE INDEX idx_payment_status ON payments(payment_status);
CREATE INDEX idx_created_at ON rides(created_at);
CREATE INDEX idx_composite ON rides(user_id, status);
        """)
    
    def close(self):
        self.cursor.close()
        self.connection.close()

if __name__ == "__main__":
    analyzer = ExplainAnalyzer()
    
    # Analyze a problematic query
    problematic_query = """
    SELECT u.username, COUNT(r.ride_id), SUM(p.amount)
    FROM users u
    LEFT JOIN rides r ON u.user_id = r.user_id
    LEFT JOIN payments p ON r.ride_id = p.ride_id
    WHERE r.status = 'completed'
    GROUP BY u.user_id
    ORDER BY SUM(p.amount) DESC
    """
    
    issues, recommendations = analyzer.analyze_query(problematic_query)
    
    if issues:
        print("\n⚠️  ISSUES DETECTED:")
        for issue in issues:
            print(f"  {issue}")
    
    if recommendations:
        print("\n💡 RECOMMENDATIONS:")
        for rec in recommendations:
            print(f"  {rec}")
    
    analyzer.recommend_indexes()
    analyzer.close()