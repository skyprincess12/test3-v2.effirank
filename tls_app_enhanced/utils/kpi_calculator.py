# utils/kpi_calculator.py
"""
KPI Calculator Utilities
Enhanced with adjustable weight sliders for LKGTC and Cost scoring
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple

class KPICalculator:
    """Calculate KPIs and rankings with adjustable weights"""
    
    @staticmethod
    def safe_divide(numerator, denominator, default=0):
        """Safe division with error handling"""
        try:
            if denominator == 0:
                return default
            return numerator / denominator
        except (TypeError, ValueError, ZeroDivisionError):
            return default
    
    @staticmethod
    def calculate_metrics(location_data: Dict) -> Dict:
        """Calculate all metrics for a location"""
        try:
            fuel_cost = KPICalculator.safe_divide(
                location_data['fuel_cons'] * location_data['diesel_price'], 32
            )
            
            total_cost = (
                location_data['tls_opn'] +
                location_data['drivers_hauler'] +
                fuel_cost +
                location_data['ta_inc']
            )
            
            cost_per_lkg = KPICalculator.safe_divide(total_cost, location_data['lkgtc'])
            lkg_per_php = KPICalculator.safe_divide(location_data['lkgtc'], cost_per_lkg) if cost_per_lkg > 0 else 0
            
            return {
                'fuel_cost': fuel_cost,
                'total_cost': total_cost,
                'cost_per_lkg': cost_per_lkg,
                'lkg_per_php': lkg_per_php
            }
        except Exception:
            return {'fuel_cost': 0, 'total_cost': 0, 'cost_per_lkg': 0, 'lkg_per_php': 0}
    
    @staticmethod
    def normalize_cost_scores(costs: List[float]) -> List[float]:
        """Normalize cost scores (lower is better)"""
        if not costs:
            return []
        mx, mn = max(costs), min(costs)
        if mx == mn:
            return [0.5] * len(costs)
        return [(mx - c) / (mx - mn) for c in costs]
    
    @staticmethod
    def normalize_lkg_scores(lkgs: List[float]) -> List[float]:
        """Normalize LKG scores (higher is better)"""
        if not costs:
            return []
        mx, mn = max(lkgs), min(lkgs)
        if mx == mn:
            return [0.5] * len(lkgs)
        return [(l - mn) / (mx - mn) for l in lkgs]
    
    @staticmethod
    def calculate_kpi_scores(rankings_df: pd.DataFrame, cost_weight: int = 50, lkg_weight: int = 50) -> pd.DataFrame:
        """Calculate KPI scores with adjustable weights"""
        try:
            cost_w = cost_weight / 100.0
            lkg_w = lkg_weight / 100.0
            total_weight = cost_w + lkg_w
            if total_weight > 0:
                cost_w = cost_w / total_weight
                lkg_w = lkg_w / total_weight
            else:
                cost_w = lkg_w = 0.5
            
            costs = rankings_df['Cost per LKG'].tolist()
            lkgs = rankings_df['LKG per PHP'].tolist()
            cost_scores = KPICalculator.normalize_cost_scores(costs)
            lkg_scores = KPICalculator.normalize_lkg_scores(lkgs)
            kpi_scores = [(cost_w * cs + lkg_w * ls) * 100 for cs, ls in zip(cost_scores, lkg_scores)]
            
            rankings_df['Cost Score'] = [cs * 100 for cs in cost_scores]
            rankings_df['LKG Score'] = [ls * 100 for ls in lkg_scores]
            rankings_df['KPI Score'] = kpi_scores
            rankings_df = rankings_df.sort_values('KPI Score', ascending=False).reset_index(drop=True)
            rankings_df['Rank'] = range(1, len(rankings_df) + 1)
            return rankings_df
        except Exception as e:
            return rankings_df
    
    @staticmethod
    def calculate_rankings(locations_data: Dict, selected_date: str = None, cost_weight: int = 50, lkg_weight: int = 50) -> pd.DataFrame:
        """Calculate complete rankings for all locations with adjustable weights"""
        try:
            data = []
            for location, loc_data in locations_data.items():
                metrics = KPICalculator.calculate_metrics(loc_data)
                if metrics['total_cost'] == 0 and metrics['lkg_per_php'] == 0:
                    continue
                data.append({
                    'Location': location,
                    'Region': loc_data.get('region', 'N/A'),
                    'Total Cost': metrics['total_cost'],
                    'LKGTC': loc_data['lkgtc'],
                    'Cost per LKG': metrics['cost_per_lkg'],
                    'LKG per PHP': metrics['lkg_per_php'],
                    'Fuel Cost': metrics['fuel_cost'],
                })
            if not data:
                return pd.DataFrame()
            df = pd.DataFrame(data)
            df = KPICalculator.calculate_kpi_scores(df, cost_weight, lkg_weight)
            return df
        except Exception as e:
            return pd.DataFrame()
    
    @staticmethod
    def get_efficiency_class(kpi_score: float) -> Tuple[str, str]:
        """Get efficiency classification based on KPI score"""
        if kpi_score >= 75:
            return "Excellent", "efficiency-excellent"
        elif kpi_score >= 60:
            return "Good", "efficiency-good"
        elif kpi_score >= 40:
            return "Average", "efficiency-average"
        else:
            return "Needs Improvement", "efficiency-poor"
    
    @staticmethod
    def validate_location_data(data: Dict) -> List[str]:
        """Validate location data inputs"""
        errors = []
        if data.get('lkgtc', 0) < 0:
            errors.append("LKGTC cannot be negative")
        if data.get('diesel_price', 0) < 0:
            errors.append("Diesel price cannot be negative")
        if data.get('fuel_cons', 0) < 0:
            errors.append("Fuel consumption cannot be negative")
        if data.get('diesel_price', 0) > 200:
            errors.append("Diesel price seems unusually high")
        if data.get('lkgtc', 0) > 1000:
            errors.append("LKGTC seems unusually high")
        return errors
