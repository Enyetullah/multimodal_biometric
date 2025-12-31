"""
Adaptive Anti-Spoofing Face Recognition with Comprehensive Audit Logging.
Tracks every calculation step from liveness to final score.

FACE SCORING FORMULA DOCUMENTATION:
=====================================

1. FACE MATCHING SCORE (based on distance between encodings):
   - Distance ≤ 0.4:  Score = 1.0 - (distance × 0.5)
     Example: distance=0.2 → score = 1.0 - (0.2 × 0.5) = 0.90
   
   - Distance 0.4-0.6: Score = 0.8 - ((distance - 0.4) × 2.0)
     Example: distance=0.5 → score = 0.8 - ((0.5 - 0.4) × 2.0) = 0.60
   
   - Distance > 0.6:   Score = max(0.0, 0.4 - ((distance - 0.6) × 1.5))
     Example: distance=0.7 → score = max(0.0, 0.4 - ((0.7 - 0.6) × 1.5)) = 0.25

2. LIVENESS CONFIDENCE (adaptive baseline comparison):
   For each critical metric:
   - Z-score < 2.5 and within range → 1.0 (excellent match)
   - Z-score < 4.0 and within range → 0.7 (acceptable match)
   - Otherwise → 0.0 (poor match)
   
   Overall confidence = average of all metric scores
   Pass threshold: ≥ 0.55 (lowered for better usability)

3. COMBINED VERIFICATION SCORE:
   Score = (Face Score × 0.7) + (Liveness Confidence × 0.3)
   
   Example: face_score=0.85, liveness=0.70
   → Combined = (0.85 × 0.7) + (0.70 × 0.3) = 0.595 + 0.210 = 0.805

4. VERIFICATION DECISION:
   PASS if: (min_distance < 0.55) AND (combined_score ≥ threshold)
   Default threshold = 0.7 (configurable)

All formulas are logged to audit CSV for research transparency.
"""

import cv2
import numpy as np
import face_recognition
from pathlib import Path
import pickle
import time

class ImprovedFaceRecognition:
    def __init__(self, model_dir, audit_logger=None):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        self.audit_logger = audit_logger
        print("🔒 Adaptive anti-spoofing enabled with audit logging")
        
    def _decode_data_url_png(self, data_url):
        """Decode base64 PNG data URL to OpenCV image."""
        import base64
        prefix = "base64,"
        i = data_url.find(prefix)
        if i == -1:
            return None
        b = base64.b64decode(data_url[i+len(prefix):])
        arr = np.frombuffer(b, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return img
    
    def _extract_quality_metrics(self, rgb_image, face_location):
        """Extract comprehensive quality metrics for learning."""
        top, right, bottom, left = face_location
        face_region = rgb_image[top:bottom, left:right]
        gray = cv2.cvtColor(face_region, cv2.COLOR_RGB2GRAY)
        
        metrics = {}
        
        # 1. Laplacian variance (texture)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        metrics['texture_variance'] = float(laplacian.var())
        
        # 2. Gradient statistics
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        metrics['gradient_mean'] = float(np.mean(gradient_magnitude))
        metrics['gradient_std'] = float(np.std(gradient_magnitude))
        
        # 3. Edge density
        edges = cv2.Canny(gray, 50, 150)
        metrics['edge_density'] = float(np.sum(edges > 0) / edges.size)
        
        # 4. Brightness statistics
        metrics['brightness_mean'] = float(np.mean(gray))
        metrics['brightness_std'] = float(np.std(gray))
        
        # 5. Color statistics
        hsv = cv2.cvtColor(face_region, cv2.COLOR_RGB2HSV)
        metrics['saturation_mean'] = float(np.mean(hsv[:,:,1]))
        metrics['saturation_std'] = float(np.std(hsv[:,:,1]))
        metrics['hue_std'] = float(np.std(hsv[:,:,0]))
        
        # 6. Local texture variance
        kernel_size = 5
        mean_kernel = np.ones((kernel_size, kernel_size)) / (kernel_size**2)
        local_mean = cv2.filter2D(gray.astype(float), -1, mean_kernel)
        local_sq_mean = cv2.filter2D((gray.astype(float))**2, -1, mean_kernel)
        local_var = local_sq_mean - local_mean**2
        metrics['local_variance_mean'] = float(np.mean(local_var))
        
        # 7. Frequency analysis
        try:
            f_transform = np.fft.fft2(gray)
            f_shift = np.fft.fftshift(f_transform)
            magnitude = np.abs(f_shift)
            
            rows, cols = gray.shape
            crow, ccol = rows // 2, cols // 2
            r = int(min(rows, cols) * 0.3)
            
            y, x = np.ogrid[:rows, :cols]
            mask = (x - ccol)**2 + (y - crow)**2 > r**2
            
            high_freq = np.sum(magnitude * mask)
            total = np.sum(magnitude)
            metrics['high_freq_ratio'] = float(high_freq / (total + 1e-10))
        except:
            metrics['high_freq_ratio'] = 0.0
        
        return metrics
    
    def _load_baseline_metrics(self, user_id):
        """Load learned baseline metrics from enrollment."""
        baseline_file = self.model_dir / f"user_{user_id}_baseline.pkl"
        
        if not baseline_file.exists():
            return None
        
        try:
            with open(baseline_file, 'rb') as f:
                return pickle.load(f)
        except:
            return None
    
    def _save_baseline_metrics(self, user_id, metrics_list):
        """Save baseline metrics learned during enrollment."""
        baseline_file = self.model_dir / f"user_{user_id}_baseline.pkl"
        
        baseline = {}
        
        for key in metrics_list[0].keys():
            values = [m[key] for m in metrics_list]
            baseline[key] = {
                'mean': float(np.mean(values)),
                'std': float(np.std(values)),
                'min': float(np.min(values)),
                'max': float(np.max(values))
            }
        
        with open(baseline_file, 'wb') as f:
            pickle.dump(baseline, f)
        
        return baseline
    
    def _check_against_baseline(self, metrics, baseline):
        """
        Compare current metrics against learned baseline.
        Returns (is_live, confidence, details, metric_scores)
        """
        if baseline is None:
            return self._fallback_liveness_check(metrics)
        
        print("\n" + "🔍"*30)
        print("ADAPTIVE LIVENESS CHECK")
        print("🔍"*30)
        
        scores = []
        metric_scores = {}
        details = []
        
        critical_metrics = [
            'texture_variance',
            'gradient_mean',
            'gradient_std',
            'saturation_std',
            'high_freq_ratio',
            'local_variance_mean'
        ]
        
        for metric_name in critical_metrics:
            if metric_name not in baseline or metric_name not in metrics:
                continue
            
            current_value = metrics[metric_name]
            expected_mean = baseline[metric_name]['mean']
            expected_std = baseline[metric_name]['std']
            expected_min = baseline[metric_name]['min']
            expected_max = baseline[metric_name]['max']
            
            # Calculate z-score
            if expected_std > 0:
                z_score = abs(current_value - expected_mean) / expected_std
            else:
                z_score = 0
            
            # Check if within reasonable range (increased margin for more tolerance)
            range_margin = (expected_max - expected_min) * 1.0  # Doubled from 0.5
            is_in_range = (expected_min - range_margin) <= current_value <= (expected_max + range_margin)
            
            # Score: closer to baseline = higher score (relaxed thresholds)
            if z_score < 2.5 and is_in_range:  # Was 1.5
                metric_score = 1.0
                status = "✅"
            elif z_score < 4.0 and is_in_range:  # Was 3.0
                metric_score = 0.7
                status = "⚠️"
            else:
                metric_score = 0.0
                status = "❌"
            
            scores.append(metric_score)
            metric_scores[metric_name] = {
                'current': current_value,
                'expected': expected_mean,
                'std': expected_std,
                'zscore': z_score,
                'score': metric_score
            }
            
            print(f"\n{status} {metric_name}:")
            print(f"   Current: {current_value:.2f}")
            print(f"   Expected: {expected_mean:.2f} ± {expected_std:.2f}")
            print(f"   Range: [{expected_min:.2f}, {expected_max:.2f}]")
            print(f"   Z-score: {z_score:.2f}")
            print(f"   Score: {metric_score:.2f}")
            
            details.append({
                'metric': metric_name,
                'current': current_value,
                'expected': expected_mean,
                'z_score': z_score,
                'score': metric_score
            })
        
        if scores:
            confidence = np.mean(scores)
        else:
            confidence = 0.0
        
        print(f"\n{'='*60}")
        print(f"OVERALL CONFIDENCE: {confidence:.3f}")
        print(f"{'='*60}")
        
        is_live = confidence >= 0.55  # Lowered from 0.70 for more tolerance
        
        if is_live:
            print(f"✅ LIVENESS CONFIRMED (confidence: {confidence:.1%})\n")
            message = f"Liveness verified (confidence: {confidence:.1%})"
        else:
            print(f"❌ SPOOFING SUSPECTED (confidence: {confidence:.1%})\n")
            message = f"Possible spoofing (confidence too low: {confidence:.1%})"
        
        return is_live, confidence, message, metric_scores
    
    def _fallback_liveness_check(self, metrics):
        """Fallback check when no baseline exists."""
        print("\n⚠️ No baseline - using fallback detection")
        
        checks_passed = 0
        total_checks = 5
        metric_scores = {}
        
        # 1. Minimum texture (lowered threshold for more tolerance)
        if metrics.get('texture_variance', 0) > 35:  # Was 50
            checks_passed += 1
            metric_scores['texture_variance'] = {'score': 1.0, 'passed': True}
            print(f"✅ Texture: {metrics['texture_variance']:.1f} > 35")
        else:
            metric_scores['texture_variance'] = {'score': 0.0, 'passed': False}
            print(f"❌ Texture: {metrics['texture_variance']:.1f} <= 35")
        
        # 2. Gradient presence (lowered threshold)
        if metrics.get('gradient_mean', 0) > 7:  # Was 10
            checks_passed += 1
            metric_scores['gradient_mean'] = {'score': 1.0, 'passed': True}
            print(f"✅ Gradient: {metrics['gradient_mean']:.1f} > 7")
        else:
            metric_scores['gradient_mean'] = {'score': 0.0, 'passed': False}
            print(f"❌ Gradient: {metrics['gradient_mean']:.1f} <= 7")
        
        # 3. Edge density (widened acceptable range)
        edge_d = metrics.get('edge_density', 0)
        if 0.01 <= edge_d <= 0.35:  # Was 0.02-0.30
            checks_passed += 1
            metric_scores['edge_density'] = {'score': 1.0, 'passed': True}
            print(f"✅ Edge density: {edge_d:.4f}")
        else:
            metric_scores['edge_density'] = {'score': 0.0, 'passed': False}
            print(f"❌ Edge density: {edge_d:.4f}")
        
        # 4. Color variation (lowered threshold)
        if metrics.get('saturation_std', 0) > 5:  # Was 8
            checks_passed += 1
            metric_scores['saturation_std'] = {'score': 1.0, 'passed': True}
            print(f"✅ Color variation: {metrics['saturation_std']:.1f} > 5")
        else:
            metric_scores['saturation_std'] = {'score': 0.0, 'passed': False}
            print(f"❌ Color variation: {metrics['saturation_std']:.1f} <= 5")
        
        # 5. Local texture (lowered threshold)
        if metrics.get('local_variance_mean', 0) > 20:  # Was 30
            checks_passed += 1
            metric_scores['local_variance_mean'] = {'score': 1.0, 'passed': True}
            print(f"✅ Local texture: {metrics['local_variance_mean']:.1f} > 20")
        else:
            metric_scores['local_variance_mean'] = {'score': 0.0, 'passed': False}
            print(f"❌ Local texture: {metrics['local_variance_mean']:.1f} <= 20")
        
        confidence = checks_passed / total_checks
        is_live = checks_passed >= 3
        
        print(f"\nFallback result: {checks_passed}/{total_checks} checks passed")
        print(f"Confidence: {confidence:.1%}")
        
        if is_live:
            message = f"Accepted (fallback: {checks_passed}/{total_checks})"
        else:
            message = f"Rejected (fallback: {checks_passed}/{total_checks})"
        
        return is_live, confidence, message, metric_scores
    
    def extract_face_encoding(self, image_data_url, fast_mode=True, check_liveness=True):
        """Extract face encoding with adaptive liveness check."""
        bgr_image = self._decode_data_url_png(image_data_url)
        if bgr_image is None:
            return None, "Invalid image format", {}
        
        if fast_mode:
            height, width = bgr_image.shape[:2]
            if width > 640:
                scale = 640 / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                bgr_image = cv2.resize(bgr_image, (new_width, new_height))
        
        rgb_image = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(
            rgb_image, 
            model="hog", 
            number_of_times_to_upsample=0
        )
        
        if len(face_locations) == 0:
            return None, "No face detected", {}
        
        if len(face_locations) > 1:
            return None, "Multiple faces detected", {}
        
        face_location = face_locations[0]
        
        top, right, bottom, left = face_location
        face_width = right - left
        face_height = bottom - top
        
        if face_width < 80 or face_height < 80:
            return None, "Face too small", {}
        
        metrics = self._extract_quality_metrics(rgb_image, face_location)
        
        face_encodings = face_recognition.face_encodings(
            rgb_image, 
            [face_location], 
            num_jitters=1 if not fast_mode else 0,
            model="small"
        )
        
        if len(face_encodings) == 0:
            return None, "Could not generate encoding", {}
        
        encoding = face_encodings[0]
        
        quality_info = {
            "face_location": face_location,
            "metrics": metrics,
            "encoding": encoding
        }
        
        return encoding, None, quality_info
    
    def enroll_user(self, user_id, image_data_url):
        """Enroll user and learn their webcam characteristics."""
        print(f"\n{'#'*60}")
        print(f"ENROLLMENT - User {user_id}")
        print(f"{'#'*60}")
        
        encoding, error, quality_info = self.extract_face_encoding(
            image_data_url, 
            fast_mode=False,
            check_liveness=False
        )
        
        if error:
            return False, error
        
        metrics = quality_info.get('metrics', {})
        
        user_file = self.model_dir / f"user_{user_id}_face_encodings.pkl"
        
        if user_file.exists():
            with open(user_file, 'rb') as f:
                data = pickle.load(f)
                encodings = data.get('encodings', [])
                metrics_list = data.get('metrics', [])
        else:
            encodings = []
            metrics_list = []
        
        encodings.append(encoding)
        metrics_list.append(metrics)
        
        if len(encodings) > 10:
            encodings = encodings[-10:]
            metrics_list = metrics_list[-10:]
        
        with open(user_file, 'wb') as f:
            pickle.dump({
                'encodings': encodings,
                'metrics': metrics_list,
                'user_id': user_id
            }, f)
        
        if len(metrics_list) >= 3:
            baseline = self._save_baseline_metrics(user_id, metrics_list)
            print(f"\n✅ Baseline updated with {len(metrics_list)} samples")
            
            print(f"\nLearned characteristics:")
            for key in ['texture_variance', 'gradient_mean', 'saturation_std']:
                if key in baseline:
                    print(f"  {key}: {baseline[key]['mean']:.2f} ± {baseline[key]['std']:.2f}")
        
        print(f"\n✅ Enrolled: {len(encodings)} samples total\n")
        
        return True, f"Face enrolled ({len(encodings)} samples)"
    
    def verify_user(self, user_id, image_data_url, threshold=0.45, return_details=False):
        """
        Verify user against learned baseline with comprehensive audit logging.
        """
        start_time = time.perf_counter()
        
        print(f"\n{'#'*60}")
        print(f"VERIFICATION - User {user_id}")
        print(f"{'#'*60}")
        
        # Extract face encoding and metrics
        encoding, error, quality_info = self.extract_face_encoding(
            image_data_url, 
            fast_mode=True,
            check_liveness=False
        )
        
        if error:
            if self.audit_logger:
                processing_time = time.perf_counter() - start_time
                self.audit_logger.log_verification_attempt(
                    user_id=user_id,
                    metrics={},
                    baseline=None,
                    liveness_result={'confidence': 0, 'passed': False},
                    face_matching_result={'distances': [], 'min_distance': 0, 'num_templates': 0},
                    final_result={'combined_score': 0, 'is_match': False, 'threshold': threshold, 'formula': ''},
                    processing_time=processing_time,
                    error=error
                )
            return (0.0, False, error, {}) if return_details else (0.0, False, error)
        
        current_metrics = quality_info.get('metrics', {})
        baseline = self._load_baseline_metrics(user_id)
        
        # Liveness check
        is_live, liveness_confidence, liveness_msg, metric_scores = self._check_against_baseline(
            current_metrics, baseline
        )
        
        liveness_result = {
            'confidence': liveness_confidence,
            'passed': is_live,
            'message': liveness_msg,
            'metric_scores': metric_scores
        }
        
        if not is_live:
            msg = f"Liveness check failed: {liveness_msg}"
            if self.audit_logger:
                processing_time = time.perf_counter() - start_time
                self.audit_logger.log_verification_attempt(
                    user_id=user_id,
                    metrics=current_metrics,
                    baseline=baseline,
                    liveness_result=liveness_result,
                    face_matching_result={'distances': [], 'min_distance': 0, 'num_templates': 0},
                    final_result={'combined_score': 0, 'is_match': False, 'threshold': threshold, 'formula': 'Liveness failed'},
                    processing_time=processing_time,
                    error=msg
                )
            return (0.0, False, msg, {
                "current_metrics": current_metrics,
                "baseline": baseline,
                "liveness_result": liveness_result,
                "note": "failed_liveness"
            }) if return_details else (0.0, False, msg)
        
        # Load enrolled encodings
        user_file = self.model_dir / f"user_{user_id}_face_encodings.pkl"
        if not user_file.exists():
            msg = "Not enrolled"
            if self.audit_logger:
                processing_time = time.perf_counter() - start_time
                self.audit_logger.log_verification_attempt(
                    user_id=user_id,
                    metrics=current_metrics,
                    baseline=baseline,
                    liveness_result=liveness_result,
                    face_matching_result={'distances': [], 'min_distance': 0, 'num_templates': 0},
                    final_result={'combined_score': 0, 'is_match': False, 'threshold': threshold, 'formula': ''},
                    processing_time=processing_time,
                    error=msg
                )
            return (0.0, False, msg, {}) if return_details else (0.0, False, msg)
        
        with open(user_file, 'rb') as f:
            data = pickle.load(f)
            enrolled_encodings = data.get('encodings', [])
        
        if not enrolled_encodings:
            msg = "No enrollment data"
            if self.audit_logger:
                processing_time = time.perf_counter() - start_time
                self.audit_logger.log_verification_attempt(
                    user_id=user_id,
                    metrics=current_metrics,
                    baseline=baseline,
                    liveness_result=liveness_result,
                    face_matching_result={'distances': [], 'min_distance': 0, 'num_templates': 0},
                    final_result={'combined_score': 0, 'is_match': False, 'threshold': threshold, 'formula': ''},
                    processing_time=processing_time,
                    error=msg
                )
            return (0.0, False, msg, {}) if return_details else (0.0, False, msg)
        
        # Face matching - compare current encoding with enrolled templates
        recent = enrolled_encodings[-3:]  # Use 3 most recent templates for stability
        distances = [float(np.linalg.norm(encoding - e)) for e in recent]
        min_distance = float(np.min(distances))
        
        # ============================================================================
        # FACE SCORE CALCULATION - PIECEWISE LINEAR FUNCTION
        # ============================================================================
        # This scoring function maps facial encoding distance to a 0-1 similarity score.
        # Lower distance = more similar = higher score
        # 
        # Three-tier scoring based on empirical distance thresholds:
        #
        # TIER 1: Excellent match (distance ≤ 0.4)
        #   Formula: score = 1.0 - (distance × 0.5)
        #   Rationale: At distance=0.0 (identical), score=1.0; at distance=0.4, score=0.8
        #   Slope: -0.5 (gentle penalty for small deviations)
        #
        # TIER 2: Good match (0.4 < distance ≤ 0.6)
        #   Formula: score = 0.8 - ((distance - 0.4) × 2.0)
        #   Rationale: Starts at 0.8 when distance=0.4; reaches 0.4 at distance=0.6
        #   Slope: -2.0 (steeper penalty in this range)
        #
        # TIER 3: Marginal/Poor match (distance > 0.6)
        #   Formula: score = max(0.0, 0.4 - ((distance - 0.6) × 1.5))
        #   Rationale: Starts at 0.4 when distance=0.6; reaches 0.0 at distance≈0.87
        #   Slope: -1.5 (moderate penalty until score bottoms out)
        # ============================================================================
        
        if min_distance <= 0.4:
            # Excellent match range
            face_score = 1.0 - (min_distance * 0.5)
            formula = f"1.0 - ({min_distance:.4f} * 0.5)"
        elif min_distance <= 0.6:
            # Good match range
            face_score = 0.8 - ((min_distance - 0.4) * 2.0)
            formula = f"0.8 - (({min_distance:.4f} - 0.4) * 2.0)"
        else:
            # Marginal/poor match range
            face_score = max(0.0, 0.4 - ((min_distance - 0.6) * 1.5))
            formula = f"max(0.0, 0.4 - (({min_distance:.4f} - 0.6) * 1.5))"
        
        face_matching_result = {
            'distances': distances,
            'min_distance': min_distance,
            'face_score': face_score,
            'num_templates': len(enrolled_encodings),
            'formula': formula
        }
        
        # ============================================================================
        # COMBINED VERIFICATION SCORE - WEIGHTED FUSION
        # ============================================================================
        # Combines face matching (70% weight) with liveness detection (30% weight)
        # Formula: Combined = (Face Score × 0.7) + (Liveness Confidence × 0.3)
        # 
        # Rationale for weights:
        #   - Face matching (0.7): Primary biometric factor for identity verification
        #   - Liveness (0.3): Secondary factor to prevent presentation attacks
        # 
        # Example: If face_score=0.85 and liveness=0.70:
        #   Combined = (0.85 × 0.7) + (0.70 × 0.3) = 0.595 + 0.210 = 0.805
        # ============================================================================
        
        combined_score = float(np.clip((face_score * 0.7) + (liveness_confidence * 0.3), 0, 1))
        combined_formula = f"({face_score:.4f} * 0.7) + ({liveness_confidence:.4f} * 0.3)"
        
        # Final verification decision requires BOTH conditions:
        # 1. Face distance must be reasonably close (< 0.55)
        # 2. Combined weighted score must exceed threshold (default 0.7)
        is_match = (min_distance < 0.55) and (combined_score >= threshold)
        
        final_result = {
            'combined_score': combined_score,
            'is_match': is_match,
            'threshold': threshold,
            'formula': combined_formula
        }
        
        message = f"{'✅ Verified' if is_match else '❌ Failed'} (face: {face_score:.2f}, liveness: {liveness_confidence:.2f})"
        
        # Log to audit system
        processing_time = time.perf_counter() - start_time
        if self.audit_logger:
            self.audit_logger.log_verification_attempt(
                user_id=user_id,
                metrics=current_metrics,
                baseline=baseline,
                liveness_result=liveness_result,
                face_matching_result=face_matching_result,
                final_result=final_result,
                processing_time=processing_time
            )
        
        # Convert all numpy types to Python native types for JSON serialization
        def convert_to_native(obj):
            """Recursively convert numpy types to Python native types."""
            if isinstance(obj, np.bool_):
                return bool(obj)
            elif isinstance(obj, (np.integer, np.int64, np.int32)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float64, np.float32)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_to_native(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_to_native(item) for item in obj]
            return obj
        
        details = {
            "baseline": convert_to_native(baseline),
            "current_metrics": convert_to_native(current_metrics),
            "liveness_confidence": float(liveness_confidence),
            "liveness_result": convert_to_native(liveness_result),
            "distances_recent": [float(d) for d in distances],
            "min_distance": float(min_distance),
            "face_score": float(face_score),
            "face_score_formula": str(formula),
            "combined_score": float(combined_score),
            "combined_formula": str(combined_formula),
            "current_encoding": encoding.tolist(),
            "enrolled_encodings_recent": [e.tolist() for e in recent],
        }
        
        print(f"\nFACE MATCHING:")
        print(f"  Distances (recent): {[f'{d:.4f}' for d in distances]}")
        print(f"  Min distance: {min_distance:.4f}")
        print(f"  Face score formula: {formula} = {face_score:.4f}")
        print(f"  Combined formula: {combined_formula} = {combined_score:.4f}")
        print(f"  Result: {message}\n")
        
        return (combined_score, is_match, message, details) if return_details else (combined_score, is_match, message)
    
    def verify_user_with_motion(self, user_id, image_data_urls, threshold=0.45):
        """Motion-based verification - most secure."""
        print(f"\n{'#'*60}")
        print(f"MOTION VERIFICATION - User {user_id}")
        print(f"{'#'*60}")
        
        if len(image_data_urls) < 3:
            return 0.0, False, "Need at least 3 frames"
        
        baseline = self._load_baseline_metrics(user_id)
        
        valid_encodings = []
        frame_locations = []
        liveness_scores = []
        
        for i, img_url in enumerate(image_data_urls[-5:]):
            print(f"\n--- Frame {i+1} ---")
            
            encoding, error, quality_info = self.extract_face_encoding(
                img_url, 
                fast_mode=True,
                check_liveness=False
            )
            
            if error:
                print(f"Frame {i+1} failed: {error}")
                continue
            
            metrics = quality_info.get('metrics', {})
            is_live, confidence, msg, _ = self._check_against_baseline(metrics, baseline)
            
            if is_live:
                valid_encodings.append(encoding)
                frame_locations.append(quality_info['face_location'])
                liveness_scores.append(confidence)
            else:
                print(f"Frame {i+1} failed liveness: {msg}")
        
        if len(valid_encodings) < 2:
            return 0.0, False, "Not enough valid frames"
        
        # Check motion
        movements = []
        for i in range(1, len(frame_locations)):
            prev = frame_locations[i-1]
            curr = frame_locations[i]
            
            prev_cx = (prev[1] + prev[3]) / 2
            prev_cy = (prev[0] + prev[2]) / 2
            curr_cx = (curr[1] + curr[3]) / 2
            curr_cy = (curr[0] + curr[2]) / 2
            
            movement = np.sqrt((curr_cx - prev_cx)**2 + (curr_cy - prev_cy)**2)
            movements.append(movement)
        
        avg_movement = np.mean(movements) if movements else 0
        
        print(f"\nMOTION: {avg_movement:.2f}px avg")
        
        if avg_movement < 1.5:
            return 0.0, False, "Static image - no natural movement"
        elif avg_movement > 120:
            return 0.0, False, "Too much movement"
        
        # Face matching
        user_file = self.model_dir / f"user_{user_id}_face_encodings.pkl"
        
        if not user_file.exists():
            return 0.0, False, "Not enrolled"
        
        with open(user_file, 'rb') as f:
            data = pickle.load(f)
            enrolled = data.get('encodings', [])
        
        best_score = 0.0
        for enc in valid_encodings:
            recent = enrolled[-3:]
            distances = [np.linalg.norm(enc - e) for e in recent]
            min_dist = min(distances)
            
            if min_dist <= 0.4:
                score = 1.0 - (min_dist * 0.5)
            elif min_dist <= 0.6:
                score = 0.8 - ((min_dist - 0.4) * 2.0)
            else:
                score = max(0, 0.4 - ((min_dist - 0.6) * 1.5))
            
            best_score = max(best_score, score)
        
        avg_liveness = np.mean(liveness_scores)
        combined = (best_score * 0.6) + (avg_liveness * 0.4)
        is_match = combined >= threshold
        
        message = f"{'✅' if is_match else '❌'} Motion verified ({len(valid_encodings)} frames, {avg_movement:.1f}px)"
        
        return combined, is_match, message
    
    def get_enrollment_status(self, user_id):
        """Check enrollment status."""
        user_file = self.model_dir / f"user_{user_id}_face_encodings.pkl"
        
        if not user_file.exists():
            return 0, "Not enrolled"
        
        try:
            with open(user_file, 'rb') as f:
                data = pickle.load(f)
                num_samples = len(data.get('encodings', []))
            
            baseline = self._load_baseline_metrics(user_id)
            
            if num_samples < 3:
                return num_samples, f"{num_samples} samples (need 3+ for baseline)"
            elif baseline:
                return num_samples, f"✅ {num_samples} samples with learned baseline"
            else:
                return num_samples, f"{num_samples} samples"
        except:
            return 0, "Enrollment corrupted"