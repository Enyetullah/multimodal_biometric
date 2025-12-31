"""
Face Verification Audit Analyzer
Provides comprehensive analysis and visualization of audit logs.

Usage:
    python analyze_audit.py
    python analyze_audit.py --user-id 1
    python analyze_audit.py --export-report report.html
"""

import argparse
import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime
import sys

class AuditAnalyzer:
    def __init__(self, csv_path='data/face_verification_audit.csv'):
        self.csv_path = Path(csv_path)
        if not self.csv_path.exists():
            print(f"❌ Error: Audit log not found at {csv_path}")
            sys.exit(1)
        
        self.df = pd.read_csv(self.csv_path)
        print(f"✓ Loaded {len(self.df)} verification attempts")
    
    def summary_stats(self, user_id=None):
        """Display summary statistics."""
        df = self.df
        if user_id:
            df = df[df['user_id'] == user_id]
            print(f"\n{'='*60}")
            print(f"SUMMARY STATISTICS - User {user_id}")
            print(f"{'='*60}")
        else:
            print(f"\n{'='*60}")
            print(f"SUMMARY STATISTICS - All Users")
            print(f"{'='*60}")
        
        total = len(df)
        verified = len(df[df['is_match'] == True])
        rejected = total - verified
        
        liveness_passed = len(df[df['liveness_passed'] == True])
        liveness_failed = len(df[df['liveness_passed'] == False])
        
        baseline_count = len(df[df['has_baseline'] == True])
        fallback_count = len(df[df['has_baseline'] == False])
        
        avg_time = df['processing_time_ms'].mean()
        
        print(f"\n📊 Overall Metrics:")
        print(f"   Total Attempts: {total}")
        print(f"   ✓ Verified: {verified} ({verified/total*100:.1f}%)")
        print(f"   ✗ Rejected: {rejected} ({rejected/total*100:.1f}%)")
        
        print(f"\n🎭 Liveness Detection:")
        print(f"   ✓ Passed: {liveness_passed} ({liveness_passed/total*100:.1f}%)")
        print(f"   ✗ Failed: {liveness_failed} ({liveness_failed/total*100:.1f}%)")
        print(f"   Baseline Mode: {baseline_count} ({baseline_count/total*100:.1f}%)")
        print(f"   Fallback Mode: {fallback_count} ({fallback_count/total*100:.1f}%)")
        
        print(f"\n⚡ Performance:")
        print(f"   Avg Processing Time: {avg_time:.1f}ms")
        print(f"   Min: {df['processing_time_ms'].min():.1f}ms")
        print(f"   Max: {df['processing_time_ms'].max():.1f}ms")
        
        # Metric statistics
        print(f"\n📈 Score Distributions:")
        print(f"   Liveness Confidence: {df['liveness_confidence'].mean():.3f} ± {df['liveness_confidence'].std():.3f}")
        print(f"   Face Score: {df['face_score_raw'].mean():.3f} ± {df['face_score_raw'].std():.3f}")
        print(f"   Combined Score: {df['combined_score'].mean():.3f} ± {df['combined_score'].std():.3f}")
        print(f"   Min Distance: {df['min_distance'].mean():.4f} ± {df['min_distance'].std():.4f}")
        
        if not user_id:
            print(f"\n👥 Users:")
            unique_users = df['user_id'].nunique()
            print(f"   Unique Users: {unique_users}")
            for uid in df['user_id'].unique():
                user_attempts = len(df[df['user_id'] == uid])
                print(f"   User {uid}: {user_attempts} attempts")
    
    def liveness_analysis(self, user_id=None):
        """Analyze liveness detection metrics."""
        df = self.df
        if user_id:
            df = df[df['user_id'] == user_id]
        
        print(f"\n{'='*60}")
        print(f"LIVENESS METRIC ANALYSIS")
        print(f"{'='*60}")
        
        critical_metrics = [
            'texture_variance',
            'gradient_mean',
            'gradient_std',
            'saturation_std',
            'high_freq_ratio',
            'local_variance_mean'
        ]
        
        passed = df[df['liveness_passed'] == True]
        failed = df[df['liveness_passed'] == False]
        
        print(f"\n📊 Metric Comparison (Passed vs Failed):")
        print(f"{'Metric':<25} {'Passed Mean':<15} {'Failed Mean':<15} {'Δ':<10}")
        print("-" * 70)
        
        for metric in critical_metrics:
            if metric in df.columns:
                passed_mean = passed[metric].mean()
                failed_mean = failed[metric].mean() if len(failed) > 0 else 0
                delta = passed_mean - failed_mean
                print(f"{metric:<25} {passed_mean:<15.2f} {failed_mean:<15.2f} {delta:>10.2f}")
        
        # Analyze failure reasons
        print(f"\n❌ Metric Failure Rates (score = 0):")
        for metric in critical_metrics:
            score_col = f"{metric}_score"
            if score_col in df.columns:
                failures = len(df[df[score_col] == 0.0])
                rate = failures / len(df) * 100
                print(f"   {metric}: {failures}/{len(df)} ({rate:.1f}%)")
        
        # Z-score analysis
        print(f"\n📉 Z-Score Statistics:")
        print(f"{'Metric':<25} {'Mean Z-Score':<15} {'Max Z-Score':<15}")
        print("-" * 55)
        for metric in critical_metrics:
            zscore_col = f"{metric}_zscore"
            if zscore_col in df.columns:
                mean_z = df[zscore_col].mean()
                max_z = df[zscore_col].max()
                print(f"{metric:<25} {mean_z:<15.2f} {max_z:<15.2f}")
    
    def face_matching_analysis(self, user_id=None):
        """Analyze face matching performance."""
        df = self.df
        if user_id:
            df = df[df['user_id'] == user_id]
        
        print(f"\n{'='*60}")
        print(f"FACE MATCHING ANALYSIS")
        print(f"{'='*60}")
        
        # Distance distribution
        print(f"\n📏 Distance Statistics:")
        print(f"   Mean Min Distance: {df['min_distance'].mean():.4f}")
        print(f"   Std Min Distance: {df['min_distance'].std():.4f}")
        print(f"   Median Min Distance: {df['min_distance'].median():.4f}")
        
        # Distance ranges
        ranges = [
            (0.0, 0.4, "Excellent Match"),
            (0.4, 0.6, "Good Match"),
            (0.6, 0.8, "Weak Match"),
            (0.8, float('inf'), "No Match")
        ]
        
        print(f"\n📊 Distance Distribution:")
        for low, high, label in ranges:
            count = len(df[(df['min_distance'] >= low) & (df['min_distance'] < high)])
            pct = count / len(df) * 100
            print(f"   {label:20s}: {count:4d} ({pct:5.1f}%)")
        
        # Face score distribution
        print(f"\n🎯 Face Score Distribution:")
        print(f"   Mean: {df['face_score_raw'].mean():.4f}")
        print(f"   Std: {df['face_score_raw'].std():.4f}")
        print(f"   Median: {df['face_score_raw'].median():.4f}")
        
        # Success rate by distance threshold
        print(f"\n✓ Success Rate by Distance Threshold:")
        for threshold in [0.4, 0.45, 0.5, 0.55, 0.6]:
            matches = len(df[df['min_distance'] < threshold])
            rate = matches / len(df) * 100
            print(f"   < {threshold}: {matches}/{len(df)} ({rate:.1f}%)")
    
    def find_edge_cases(self, user_id=None, top_n=10):
        """Find interesting edge cases."""
        df = self.df
        if user_id:
            df = df[df['user_id'] == user_id]
        
        print(f"\n{'='*60}")
        print(f"EDGE CASES & ANOMALIES")
        print(f"{'='*60}")
        
        # False accepts (high score but rejected)
        false_accepts = df[(df['combined_score'] >= 0.5) & (df['is_match'] == False)]
        if len(false_accepts) > 0:
            print(f"\n⚠️ Potential False Rejects (high score but failed):")
            for idx, row in false_accepts.head(top_n).iterrows():
                print(f"   Attempt {row['attempt_id'][:20]}...")
                print(f"      Combined: {row['combined_score']:.3f}, Liveness: {row['liveness_confidence']:.3f}")
        
        # False rejects (low score but verified)
        false_rejects = df[(df['combined_score'] < 0.5) & (df['is_match'] == True)]
        if len(false_rejects) > 0:
            print(f"\n⚠️ Potential False Accepts (low score but passed):")
            for idx, row in false_rejects.head(top_n).iterrows():
                print(f"   Attempt {row['attempt_id'][:20]}...")
                print(f"      Combined: {row['combined_score']:.3f}, Distance: {row['min_distance']:.4f}")
        
        # Slowest attempts
        print(f"\n🐌 Slowest Attempts:")
        slowest = df.nlargest(top_n, 'processing_time_ms')
        for idx, row in slowest.iterrows():
            print(f"   {row['processing_time_ms']:.1f}ms - User {row['user_id']} at {row['timestamp']}")
        
        # Failed liveness with good metrics
        print(f"\n🤔 Failed Liveness with Good Individual Metrics:")
        failed_liveness = df[df['liveness_passed'] == False]
        if len(failed_liveness) > 0:
            for idx, row in failed_liveness.head(5).iterrows():
                print(f"   Attempt {row['attempt_id'][:20]}...")
                print(f"      Texture: {row['texture_variance']:.1f}, Gradient: {row['gradient_mean']:.1f}")
                print(f"      Edge: {row['edge_density']:.4f}, Saturation: {row['saturation_std']:.1f}")
    
    def trace_attempt(self, attempt_id):
        """Trace a specific verification attempt."""
        row = self.df[self.df['attempt_id'] == attempt_id]
        
        if len(row) == 0:
            print(f"❌ Attempt ID not found: {attempt_id}")
            return
        
        row = row.iloc[0]
        
        print(f"\n{'='*60}")
        print(f"VERIFICATION TRACE - {attempt_id}")
        print(f"{'='*60}")
        
        print(f"\n📋 Basic Info:")
        print(f"   User ID: {row['user_id']}")
        print(f"   Timestamp: {row['timestamp']}")
        print(f"   Processing Time: {row['processing_time_ms']:.1f}ms")
        print(f"   Method: {row['liveness_method']}")
        print(f"   Has Baseline: {row['has_baseline']}")
        
        print(f"\n🎭 Step 1: Raw Metrics")
        print(f"   Texture Variance: {row['texture_variance']:.2f}")
        print(f"   Gradient Mean: {row['gradient_mean']:.2f}")
        print(f"   Gradient Std: {row['gradient_std']:.2f}")
        print(f"   Edge Density: {row['edge_density']:.4f}")
        print(f"   Brightness: {row['brightness_mean']:.1f} ± {row['brightness_std']:.1f}")
        print(f"   Saturation: {row['saturation_mean']:.1f} ± {row['saturation_std']:.1f}")
        print(f"   Hue Std: {row['hue_std']:.1f}")
        print(f"   Local Variance: {row['local_variance_mean']:.2f}")
        print(f"   High Freq Ratio: {row['high_freq_ratio']:.4f}")
        
        if row['has_baseline'] == True:
            print(f"\n🔬 Step 2: Baseline Comparison")
            critical = ['texture_variance', 'gradient_mean', 'gradient_std', 
                       'saturation_std', 'high_freq_ratio', 'local_variance_mean']
            for metric in critical:
                expected = row[f'{metric}_expected']
                std = row[f'{metric}_std']
                zscore = row[f'{metric}_zscore']
                score = row[f'{metric}_score']
                status = "✅" if score >= 0.7 else "❌"
                print(f"   {status} {metric}:")
                print(f"      Current: {row[metric]:.2f}")
                print(f"      Expected: {expected:.2f} ± {std:.2f}")
                print(f"      Z-Score: {zscore:.2f} → Score: {score:.2f}")
        else:
            print(f"\n⚠️ Step 2: Fallback Mode")
            if 'notes' in row and pd.notna(row['notes']):
                print(f"   {row['notes']}")
        
        print(f"\n🎯 Step 3: Liveness Decision")
        print(f"   Confidence: {row['liveness_confidence']:.4f}")
        result = "✅ PASSED" if row['liveness_passed'] == True else "❌ FAILED"
        print(f"   Result: {result}")
        
        if row['liveness_passed'] == True:
            print(f"\n👤 Step 4: Face Matching")
            print(f"   Distance to Template 1: {row['distance_to_template_1']:.4f}")
            if pd.notna(row['distance_to_template_2']):
                print(f"   Distance to Template 2: {row['distance_to_template_2']:.4f}")
            if pd.notna(row['distance_to_template_3']):
                print(f"   Distance to Template 3: {row['distance_to_template_3']:.4f}")
            print(f"   Min Distance: {row['min_distance']:.4f}")
            print(f"   Formula: {row['face_score_formula']}")
            print(f"   Face Score: {row['face_score_raw']:.4f}")
            
            print(f"\n🔗 Step 5: Final Fusion")
            print(f"   Formula: {row['combined_formula']}")
            print(f"   Combined Score: {row['combined_score']:.4f}")
            print(f"   Threshold: {row['threshold_used']:.2f}")
            result = "✅ VERIFIED" if row['is_match'] == True else "❌ REJECTED"
            print(f"   Final Decision: {result}")
        
        if pd.notna(row['error_message']) and row['error_message'] != '':
            print(f"\n❌ Error:")
            print(f"   {row['error_message']}")
    
    def export_html_report(self, output_path='audit_report.html', user_id=None):
        """Export analysis as HTML report."""
        df = self.df
        if user_id:
            df = df[df['user_id'] == user_id]
            title = f"Face Verification Audit Report - User {user_id}"
        else:
            title = "Face Verification Audit Report - All Users"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{title}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; }}
                h1 {{ color: #333; border-bottom: 3px solid #667eea; padding-bottom: 10px; }}
                h2 {{ color: #667eea; margin-top: 30px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th {{ background: #667eea; color: white; padding: 12px; text-align: left; }}
                td {{ padding: 10px; border-bottom: 1px solid #ddd; }}
                tr:hover {{ background: #f9f9f9; }}
                .stat {{ display: inline-block; margin: 10px 20px; }}
                .stat-value {{ font-size: 24px; font-weight: bold; color: #667eea; }}
                .stat-label {{ font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>{title}</h1>
                <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                
                <h2>Summary Statistics</h2>
                <div class="stat">
                    <div class="stat-value">{len(df)}</div>
                    <div class="stat-label">Total Attempts</div>
                </div>
                <div class="stat">
                    <div class="stat-value">{len(df[df['is_match'] == True])}</div>
                    <div class="stat-label">Verified</div>
                </div>
                <div class="stat">
                    <div class="stat-value">{df['processing_time_ms'].mean():.1f}ms</div>
                    <div class="stat-label">Avg Time</div>
                </div>
                
                <h2>Recent Attempts</h2>
                {df.head(20).to_html(index=False, classes='table')}
            </div>
        </body>
        </html>
        """
        
        with open(output_path, 'w') as f:
            f.write(html)
        
        print(f"✓ Report exported to {output_path}")

def main():
    parser = argparse.ArgumentParser(description='Analyze face verification audit logs')
    parser.add_argument('--csv', default='data/face_verification_audit.csv', help='Path to audit CSV')
    parser.add_argument('--user-id', type=int, help='Filter by user ID')
    parser.add_argument('--trace', help='Trace specific attempt ID')
    parser.add_argument('--export-report', help='Export HTML report to file')
    parser.add_argument('--edge-cases', action='store_true', help='Show edge cases')
    
    args = parser.parse_args()
    
    analyzer = AuditAnalyzer(args.csv)
    
    if args.trace:
        analyzer.trace_attempt(args.trace)
    elif args.export_report:
        analyzer.export_html_report(args.export_report, args.user_id)
    else:
        analyzer.summary_stats(args.user_id)
        analyzer.liveness_analysis(args.user_id)
        analyzer.face_matching_analysis(args.user_id)
        if args.edge_cases:
            analyzer.find_edge_cases(args.user_id)

if __name__ == '__main__':
    main()