"""
Face Score Audit Logger - Comprehensive tracking of face verification calculations.
Logs every step from liveness metrics to final score computation.
"""

import csv
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

class FaceAuditLogger:
    def __init__(self, log_dir: Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.csv_path = self.log_dir / "face_verification_audit.csv"
        self._initialize_csv()
        
    def _initialize_csv(self):
        """Initialize CSV file with headers if it doesn't exist."""
        if not self.csv_path.exists():
            headers = [
                # Session Info
                'timestamp',
                'user_id',
                'attempt_id',
                
                # Raw Metrics
                'texture_variance',
                'gradient_mean',
                'gradient_std',
                'edge_density',
                'brightness_mean',
                'brightness_std',
                'saturation_mean',
                'saturation_std',
                'hue_std',
                'local_variance_mean',
                'high_freq_ratio',
                
                # Baseline Comparison (for each critical metric)
                'texture_variance_expected',
                'texture_variance_std',
                'texture_variance_zscore',
                'texture_variance_score',
                
                'gradient_mean_expected',
                'gradient_mean_std',
                'gradient_mean_zscore',
                'gradient_mean_score',
                
                'gradient_std_expected',
                'gradient_std_std',
                'gradient_std_zscore',
                'gradient_std_score',
                
                'saturation_std_expected',
                'saturation_std_std',
                'saturation_std_zscore',
                'saturation_std_score',
                
                'high_freq_ratio_expected',
                'high_freq_ratio_std',
                'high_freq_ratio_zscore',
                'high_freq_ratio_score',
                
                'local_variance_mean_expected',
                'local_variance_mean_std',
                'local_variance_mean_zscore',
                'local_variance_mean_score',
                
                # Liveness Summary
                'liveness_confidence',
                'liveness_passed',
                'liveness_method',  # 'baseline' or 'fallback'
                
                # Face Matching
                'distance_to_template_1',
                'distance_to_template_2',
                'distance_to_template_3',
                'min_distance',
                'face_score_raw',
                'face_score_formula',
                
                # Final Fusion
                'combined_score',
                'combined_formula',
                'is_match',
                'threshold_used',
                
                # Metadata
                'processing_time_ms',
                'has_baseline',
                'num_enrolled_templates',
                'error_message',
                'notes'
            ]
            
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
    
    def log_verification_attempt(self, 
                                  user_id: int,
                                  metrics: Dict[str, float],
                                  baseline: Optional[Dict],
                                  liveness_result: Dict,
                                  face_matching_result: Dict,
                                  final_result: Dict,
                                  processing_time: float,
                                  error: Optional[str] = None):
        """
        Log a complete verification attempt with all intermediate calculations.
        
        Args:
            user_id: User ID
            metrics: Current frame metrics
            baseline: Baseline metrics (None if using fallback)
            liveness_result: Liveness check results with scores
            face_matching_result: Face matching results with distances
            final_result: Final combined score and decision
            processing_time: Total processing time in seconds
            error: Error message if verification failed
        """
        import numpy as np
        
        # Helper to convert numpy types to Python native types
        def to_native(val):
            if isinstance(val, (np.bool_, bool)):
                return bool(val)
            elif isinstance(val, (np.integer, np.int64, np.int32)):
                return int(val)
            elif isinstance(val, (np.floating, np.float64, np.float32)):
                return float(val)
            elif val is None:
                return ''
            return val
        
        attempt_id = f"{user_id}_{int(time.time()*1000)}"
        timestamp = datetime.now().isoformat()
        
        row = {
            'timestamp': timestamp,
            'user_id': int(user_id),
            'attempt_id': attempt_id,
            'processing_time_ms': round(processing_time * 1000, 2),
            'error_message': error or '',
        }
        
        # Raw metrics
        for key in ['texture_variance', 'gradient_mean', 'gradient_std', 
                    'edge_density', 'brightness_mean', 'brightness_std',
                    'saturation_mean', 'saturation_std', 'hue_std',
                    'local_variance_mean', 'high_freq_ratio']:
            row[key] = round(metrics.get(key, 0), 4)
        
        # Baseline comparison for critical metrics
        critical_metrics = [
            'texture_variance', 'gradient_mean', 'gradient_std',
            'saturation_std', 'high_freq_ratio', 'local_variance_mean'
        ]
        
        if baseline:
            row['has_baseline'] = True
            row['liveness_method'] = 'baseline'
            
            for metric in critical_metrics:
                if metric in baseline and metric in metrics:
                    expected = baseline[metric]['mean']
                    std = baseline[metric]['std']
                    current = metrics[metric]
                    
                    # Calculate z-score
                    if std > 0:
                        zscore = abs(current - expected) / std
                    else:
                        zscore = 0
                    
                    # Calculate score (same logic as in ImprovedFaceRecognition)
                    expected_min = baseline[metric]['min']
                    expected_max = baseline[metric]['max']
                    range_margin = (expected_max - expected_min) * 0.5
                    is_in_range = (expected_min - range_margin) <= current <= (expected_max + range_margin)
                    
                    if zscore < 1.5 and is_in_range:
                        metric_score = 1.0
                    elif zscore < 3.0 and is_in_range:
                        metric_score = 0.7
                    else:
                        metric_score = 0.0
                    
                    row[f'{metric}_expected'] = round(expected, 4)
                    row[f'{metric}_std'] = round(std, 4)
                    row[f'{metric}_zscore'] = round(zscore, 4)
                    row[f'{metric}_score'] = round(metric_score, 4)
        else:
            row['has_baseline'] = False
            row['liveness_method'] = 'fallback'
            
            # For fallback, log the threshold checks
            row['notes'] = self._format_fallback_checks(metrics)
        
        # Liveness summary
        row['liveness_confidence'] = round(liveness_result.get('confidence', 0), 4)
        row['liveness_passed'] = liveness_result.get('passed', False)
        
        # Face matching
        distances = face_matching_result.get('distances', [])
        for i, dist in enumerate(distances[:3], 1):
            row[f'distance_to_template_{i}'] = round(dist, 4)
        
        min_dist = face_matching_result.get('min_distance', 0)
        row['min_distance'] = round(min_dist, 4)
        row['num_enrolled_templates'] = face_matching_result.get('num_templates', 0)
        
        # Face score calculation with formula
        face_score, formula = self._calculate_face_score_with_formula(min_dist)
        row['face_score_raw'] = round(face_score, 4)
        row['face_score_formula'] = formula
        
        # Final fusion
        row['combined_score'] = round(final_result.get('combined_score', 0), 4)
        row['combined_formula'] = final_result.get('formula', '')
        row['is_match'] = final_result.get('is_match', False)
        row['threshold_used'] = round(final_result.get('threshold', 0.5), 4)
        
        # Write to CSV
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=row.keys())
            writer.writerow(row)
        
        return attempt_id
    
    def _calculate_face_score_with_formula(self, min_distance: float) -> tuple:
        """
        Calculate face score and return the formula used.
        Returns (score, formula_string)
        """
        if min_distance <= 0.4:
            score = 1.0 - (min_distance * 0.5)
            formula = f"1.0 - ({min_distance:.4f} * 0.5) = {score:.4f}"
        elif min_distance <= 0.6:
            score = 0.8 - ((min_distance - 0.4) * 2.0)
            formula = f"0.8 - (({min_distance:.4f} - 0.4) * 2.0) = {score:.4f}"
        else:
            score = max(0.0, 0.4 - ((min_distance - 0.6) * 1.5))
            formula = f"max(0.0, 0.4 - (({min_distance:.4f} - 0.6) * 1.5)) = {score:.4f}"
        
        return score, formula
    
    def _format_fallback_checks(self, metrics: Dict) -> str:
        """Format fallback liveness checks as a string."""
        checks = []
        
        if metrics.get('texture_variance', 0) > 35:  # Updated threshold
            checks.append(f"texture_ok({metrics['texture_variance']:.1f}>35)")
        else:
            checks.append(f"texture_fail({metrics['texture_variance']:.1f}<=35)")
        
        if metrics.get('gradient_mean', 0) > 7:  # Updated threshold
            checks.append(f"gradient_ok({metrics['gradient_mean']:.1f}>7)")
        else:
            checks.append(f"gradient_fail({metrics['gradient_mean']:.1f}<=7)")
        
        edge_d = metrics.get('edge_density', 0)
        if 0.01 <= edge_d <= 0.35:  # Updated range
            checks.append(f"edge_ok({edge_d:.4f})")
        else:
            checks.append(f"edge_fail({edge_d:.4f})")
        
        if metrics.get('saturation_std', 0) > 5:  # Updated threshold
            checks.append(f"color_ok({metrics['saturation_std']:.1f}>5)")
        else:
            checks.append(f"color_fail({metrics['saturation_std']:.1f}<=5)")
        
        if metrics.get('local_variance_mean', 0) > 20:  # Updated threshold
            checks.append(f"local_ok({metrics['local_variance_mean']:.1f}>20)")
        else:
            checks.append(f"local_fail({metrics['local_variance_mean']:.1f}<=20)")
        
        return "; ".join(checks)
    
    def get_user_attempts(self, user_id: int, limit: int = 100) -> List[Dict]:
        """Retrieve all verification attempts for a user."""
        attempts = []
        
        if not self.csv_path.exists():
            return attempts
        
        with open(self.csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['user_id']) == user_id:
                    attempts.append(row)
                    if len(attempts) >= limit:
                        break
        
        return attempts[-limit:]
    
    def export_user_report(self, user_id: int, output_path: Optional[Path] = None):
        """Export a detailed report for a specific user."""
        if output_path is None:
            output_path = self.log_dir / f"user_{user_id}_report.csv"
        
        attempts = self.get_user_attempts(user_id, limit=1000)
        
        if not attempts:
            print(f"No attempts found for user {user_id}")
            return
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            if attempts:
                writer = csv.DictWriter(f, fieldnames=attempts[0].keys())
                writer.writeheader()
                writer.writerows(attempts)
        
        print(f"Exported {len(attempts)} attempts to {output_path}")