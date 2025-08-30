# app/core/ml_features.py
"""
Machine Learning features for domain reseller application.
Implements predictive models for domain valuation, market trends, and investment recommendations.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import pickle
import json
import re
from collections import defaultdict
import statistics

try:
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.linear_model import LinearRegression, Ridge
    from sklearn.preprocessing import StandardScaler, LabelEncoder
    from sklearn.model_selection import train_test_split, cross_val_score
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    from sklearn.cluster import KMeans
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

class ModelType(Enum):
    """Types of ML models."""
    DOMAIN_VALUATION = "domain_valuation"
    MARKET_TREND = "market_trend"
    INVESTMENT_RECOMMENDATION = "investment_recommendation"
    RISK_PREDICTION = "risk_prediction"
    PRICE_PREDICTION = "price_prediction"

class PredictionConfidence(Enum):
    """Prediction confidence levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

@dataclass
class MLPrediction:
    """Machine learning prediction result."""
    model_type: ModelType
    prediction: float
    confidence: PredictionConfidence
    confidence_score: float
    features_used: List[str]
    model_version: str
    prediction_date: datetime
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'model_type': self.model_type.value,
            'prediction': self.prediction,
            'confidence': self.confidence.value,
            'confidence_score': self.confidence_score,
            'features_used': self.features_used,
            'model_version': self.model_version,
            'prediction_date': self.prediction_date.isoformat(),
            'metadata': self.metadata or {}
        }

@dataclass
class ModelMetrics:
    """Model performance metrics."""
    model_type: ModelType
    mae: float  # Mean Absolute Error
    mse: float  # Mean Squared Error
    rmse: float  # Root Mean Squared Error
    r2: float   # R-squared
    cv_score: float  # Cross-validation score
    training_samples: int
    feature_importance: Dict[str, float]
    last_trained: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'model_type': self.model_type.value,
            'mae': self.mae,
            'mse': self.mse,
            'rmse': self.rmse,
            'r2': self.r2,
            'cv_score': self.cv_score,
            'training_samples': self.training_samples,
            'feature_importance': self.feature_importance,
            'last_trained': self.last_trained.isoformat()
        }

class FeatureExtractor:
    """Extract features from domain data for ML models."""
    
    def __init__(self):
        self.logger = logging.getLogger('ml.feature_extractor')
        
    def extract_domain_features(self, domain_data: Dict[str, Any]) -> Dict[str, float]:
        """Extract features from domain data."""
        features = {}
        
        # Domain name features
        domain = domain_data.get('domain', '')
        features.update(self._extract_domain_name_features(domain))
        
        # SEO features
        features['domain_rating'] = float(domain_data.get('dr', 0))
        features['domain_authority'] = float(domain_data.get('da', 0))
        features['referring_domains'] = float(domain_data.get('ref_domains', 0))
        features['spam_score'] = float(domain_data.get('spam_pct', 0))
        
        # Business features
        features.update(self._extract_business_features(domain_data))
        
        # Market features
        features.update(self._extract_market_features(domain_data))
        
        # Historical features
        features.update(self._extract_historical_features(domain_data))
        
        return features
    
    def _extract_domain_name_features(self, domain: str) -> Dict[str, float]:
        """Extract features from domain name."""
        features = {}
        
        if not domain:
            return {f'domain_{key}': 0.0 for key in [
                'length', 'word_count', 'has_numbers', 'has_hyphens',
                'tld_com', 'tld_net', 'tld_org', 'brandability_score'
            ]}
        
        domain_parts = domain.split('.')
        domain_name = domain_parts[0] if domain_parts else ''
        tld = domain_parts[-1] if len(domain_parts) > 1 else ''
        
        # Basic features
        features['domain_length'] = float(len(domain_name))
        features['domain_word_count'] = float(len(re.findall(r'[a-zA-Z]+', domain_name)))
        features['domain_has_numbers'] = float(bool(re.search(r'\d', domain_name)))
        features['domain_has_hyphens'] = float(bool('-' in domain_name))
        
        # TLD features
        features['domain_tld_com'] = float(tld.lower() == 'com')
        features['domain_tld_net'] = float(tld.lower() == 'net')
        features['domain_tld_org'] = float(tld.lower() == 'org')
        
        # Brandability score (simple heuristic)
        features['domain_brandability_score'] = self._calculate_brandability_score(domain_name)
        
        return features
    
    def _calculate_brandability_score(self, domain_name: str) -> float:
        """Calculate brandability score for domain name."""
        if not domain_name:
            return 0.0
        
        score = 0.5  # Base score
        
        # Length factor (6-12 characters is optimal)
        length = len(domain_name)
        if 6 <= length <= 12:
            score += 0.2
        elif length < 6 or length > 15:
            score -= 0.2
        
        # Pronounceability (vowel ratio)
        vowels = len(re.findall(r'[aeiou]', domain_name.lower()))
        vowel_ratio = vowels / length if length > 0 else 0
        if 0.2 <= vowel_ratio <= 0.5:
            score += 0.1
        
        # No numbers or hyphens
        if not re.search(r'[\d\-]', domain_name):
            score += 0.1
        
        # Dictionary words
        common_words = ['app', 'web', 'tech', 'pro', 'max', 'net', 'hub', 'lab']
        if any(word in domain_name.lower() for word in common_words):
            score += 0.1
        
        return max(0.0, min(1.0, score))
    
    def _extract_business_features(self, domain_data: Dict[str, Any]) -> Dict[str, float]:
        """Extract business-related features."""
        features = {}
        
        # Business model encoding
        business_model = domain_data.get('business_model', 'unknown')
        features['biz_model_affiliate'] = float(business_model == 'affiliate')
        features['biz_model_leadgen'] = float(business_model == 'leadgen')
        features['biz_model_saas'] = float(business_model == 'saas')
        features['biz_model_ads'] = float(business_model == 'ads')
        
        # Niche encoding (top niches)
        niche = domain_data.get('niche', 'unknown').lower()
        top_niches = ['business', 'technology', 'health', 'finance', 'education']
        for niche_name in top_niches:
            features[f'niche_{niche_name}'] = float(niche_name in niche)
        
        # Revenue features
        features['monthly_revenue'] = float(domain_data.get('monthly_revenue', 0))
        features['has_revenue'] = float(domain_data.get('monthly_revenue', 0) > 0)
        
        return features
    
    def _extract_market_features(self, domain_data: Dict[str, Any]) -> Dict[str, float]:
        """Extract market-related features."""
        features = {}
        
        # Market timing features
        current_date = datetime.utcnow()
        features['market_month'] = float(current_date.month)
        features['market_quarter'] = float((current_date.month - 1) // 3 + 1)
        features['market_is_q4'] = float(current_date.month >= 10)
        
        # Competition level (simplified)
        niche = domain_data.get('niche', 'unknown').lower()
        high_competition_niches = ['finance', 'insurance', 'legal', 'medical']
        features['market_high_competition'] = float(any(comp in niche for comp in high_competition_niches))
        
        return features
    
    def _extract_historical_features(self, domain_data: Dict[str, Any]) -> Dict[str, float]:
        """Extract historical performance features."""
        features = {}
        
        # Age features
        purchase_date = domain_data.get('purchase_date')
        if purchase_date:
            try:
                purchase_dt = datetime.fromisoformat(purchase_date.replace('Z', '+00:00'))
                age_days = (datetime.utcnow() - purchase_dt).days
                features['domain_age_days'] = float(age_days)
                features['domain_age_months'] = float(age_days / 30.44)
            except:
                features['domain_age_days'] = 0.0
                features['domain_age_months'] = 0.0
        else:
            features['domain_age_days'] = 0.0
            features['domain_age_months'] = 0.0
        
        # Performance features
        features['historical_roi'] = float(domain_data.get('roi_percentage', 0))
        features['has_positive_roi'] = float(domain_data.get('roi_percentage', 0) > 0)
        
        return features

class DomainValuationModel:
    """ML model for domain valuation prediction."""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
        self.model_version = "1.0"
        self.last_trained = None
        self.metrics = None
        self.logger = logging.getLogger('ml.valuation_model')
        
    def train(self, training_data: List[Dict[str, Any]]) -> ModelMetrics:
        """Train the valuation model."""
        if not SKLEARN_AVAILABLE:
            raise ImportError("scikit-learn is required for ML features")
        
        self.logger.info(f"Training valuation model with {len(training_data)} samples")
        
        # Extract features and targets
        feature_extractor = FeatureExtractor()
        X_data = []
        y_data = []
        
        for domain_data in training_data:
            features = feature_extractor.extract_domain_features(domain_data)
            target = domain_data.get('sale_price') or domain_data.get('current_value') or domain_data.get('purchase_price', 0)
            
            if target > 0:  # Only include domains with valid prices
                X_data.append(features)
                y_data.append(target)
        
        if len(X_data) < 10:
            raise ValueError("Insufficient training data (minimum 10 samples required)")
        
        # Convert to DataFrame for easier handling
        df = pd.DataFrame(X_data)
        self.feature_names = list(df.columns)
        
        # Handle missing values
        df = df.fillna(0)
        
        # Prepare data
        X = df.values
        y = np.array(y_data)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
        
        # Train ensemble model
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=6,
            random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X_scaled, y, cv=5, scoring='r2')
        cv_score = cv_scores.mean()
        
        # Feature importance
        feature_importance = dict(zip(self.feature_names, self.model.feature_importances_))
        
        # Create metrics
        self.metrics = ModelMetrics(
            model_type=ModelType.DOMAIN_VALUATION,
            mae=mae,
            mse=mse,
            rmse=rmse,
            r2=r2,
            cv_score=cv_score,
            training_samples=len(X_data),
            feature_importance=feature_importance,
            last_trained=datetime.utcnow()
        )
        
        self.last_trained = datetime.utcnow()
        
        self.logger.info(f"Model trained successfully. R² score: {r2:.3f}, MAE: ${mae:.2f}")
        
        return self.metrics
    
    def predict(self, domain_data: Dict[str, Any]) -> MLPrediction:
        """Predict domain valuation."""
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Extract features
        feature_extractor = FeatureExtractor()
        features = feature_extractor.extract_domain_features(domain_data)
        
        # Convert to DataFrame and align with training features
        df = pd.DataFrame([features])
        
        # Ensure all training features are present
        for feature_name in self.feature_names:
            if feature_name not in df.columns:
                df[feature_name] = 0.0
        
        # Select and order features to match training
        df = df[self.feature_names].fillna(0)
        
        # Scale features
        X_scaled = self.scaler.transform(df.values)
        
        # Make prediction
        prediction = self.model.predict(X_scaled)[0]
        
        # Calculate confidence based on feature similarity to training data
        confidence_score = self._calculate_prediction_confidence(features)
        confidence = self._get_confidence_level(confidence_score)
        
        return MLPrediction(
            model_type=ModelType.DOMAIN_VALUATION,
            prediction=max(0, prediction),  # Ensure non-negative
            confidence=confidence,
            confidence_score=confidence_score,
            features_used=self.feature_names,
            model_version=self.model_version,
            prediction_date=datetime.utcnow(),
            metadata={
                'domain': domain_data.get('domain', ''),
                'model_r2': self.metrics.r2 if self.metrics else None
            }
        )
    
    def _calculate_prediction_confidence(self, features: Dict[str, float]) -> float:
        """Calculate prediction confidence based on feature quality."""
        confidence = 0.5  # Base confidence
        
        # SEO metrics confidence
        dr = features.get('domain_rating', 0)
        da = features.get('domain_authority', 0)
        
        if dr > 0 and da > 0:
            confidence += 0.2
        
        # Domain quality confidence
        brandability = features.get('domain_brandability_score', 0)
        if brandability > 0.6:
            confidence += 0.1
        
        # Business model confidence
        has_business_model = any(features.get(f'biz_model_{model}', 0) > 0 
                               for model in ['affiliate', 'leadgen', 'saas', 'ads'])
        if has_business_model:
            confidence += 0.1
        
        # Revenue confidence
        if features.get('has_revenue', 0) > 0:
            confidence += 0.1
        
        return max(0.0, min(1.0, confidence))
    
    def _get_confidence_level(self, confidence_score: float) -> PredictionConfidence:
        """Convert confidence score to confidence level."""
        if confidence_score >= 0.8:
            return PredictionConfidence.VERY_HIGH
        elif confidence_score >= 0.6:
            return PredictionConfidence.HIGH
        elif confidence_score >= 0.4:
            return PredictionConfidence.MEDIUM
        else:
            return PredictionConfidence.LOW
    
    def save_model(self, filepath: str):
        """Save trained model to file."""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'model_version': self.model_version,
            'last_trained': self.last_trained,
            'metrics': self.metrics
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        self.logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load trained model from file."""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.model_version = model_data['model_version']
        self.last_trained = model_data['last_trained']
        self.metrics = model_data['metrics']
        
        self.logger.info(f"Model loaded from {filepath}")

class MLManager:
    """Manager for all ML models and predictions."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.models: Dict[ModelType, Any] = {}
        self.logger = logging.getLogger('ml.manager')
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize ML models."""
        if SKLEARN_AVAILABLE:
            self.models[ModelType.DOMAIN_VALUATION] = DomainValuationModel()
            self.logger.info("ML models initialized successfully")
        else:
            self.logger.warning("scikit-learn not available. ML features disabled.")
    
    def train_valuation_model(self, training_data: List[Dict[str, Any]]) -> Optional[ModelMetrics]:
        """Train domain valuation model."""
        if ModelType.DOMAIN_VALUATION not in self.models:
            return None
        
        try:
            model = self.models[ModelType.DOMAIN_VALUATION]
            metrics = model.train(training_data)
            
            self.logger.info(f"Valuation model trained with R² score: {metrics.r2:.3f}")
            return metrics
            
        except Exception as e:
            self.logger.error(f"Failed to train valuation model: {e}")
            return None
    
    def predict_domain_value(self, domain_data: Dict[str, Any]) -> Optional[MLPrediction]:
        """Predict domain value using ML model."""
        if ModelType.DOMAIN_VALUATION not in self.models:
            return None
        
        try:
            model = self.models[ModelType.DOMAIN_VALUATION]
            prediction = model.predict(domain_data)
            
            self.logger.debug(f"Domain value prediction: ${prediction.prediction:.2f} "
                            f"(confidence: {prediction.confidence.value})")
            return prediction
            
        except Exception as e:
            self.logger.error(f"Failed to predict domain value: {e}")
            return None
    
    def get_model_metrics(self, model_type: ModelType) -> Optional[ModelMetrics]:
        """Get metrics for a specific model."""
        if model_type not in self.models:
            return None
        
        model = self.models[model_type]
        return getattr(model, 'metrics', None)
    
    def is_ml_available(self) -> bool:
        """Check if ML features are available."""
        return SKLEARN_AVAILABLE and len(self.models) > 0

# Global ML manager instance
ml_manager = MLManager()
