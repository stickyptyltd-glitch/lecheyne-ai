# app/ui/visualization.py
"""
Enhanced data visualization components for domain reseller application.
Creates interactive charts, graphs, and dashboard components.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from enum import Enum
import statistics
from flask import render_template_string

class ChartType(Enum):
    """Chart type options."""
    LINE = "line"
    BAR = "bar"
    PIE = "pie"
    DOUGHNUT = "doughnut"
    AREA = "area"
    SCATTER = "scatter"
    RADAR = "radar"

class ColorScheme(Enum):
    """Color scheme options."""
    BLUE = "blue"
    GREEN = "green"
    RED = "red"
    PURPLE = "purple"
    ORANGE = "orange"
    MIXED = "mixed"

@dataclass
class ChartData:
    """Chart data structure."""
    labels: List[str]
    datasets: List[Dict[str, Any]]
    title: str
    subtitle: Optional[str] = None

class PortfolioVisualization:
    """Portfolio performance visualization components."""
    
    def __init__(self):
        self.logger = logging.getLogger('ui.visualization')
    
    def create_portfolio_overview_chart(self, portfolio_data: List[Dict[str, Any]]) -> str:
        """Create portfolio overview chart."""
        # Calculate portfolio metrics
        total_domains = len(portfolio_data)
        total_investment = sum(d.get('purchase_price', 0) for d in portfolio_data)
        total_revenue = sum(d.get('revenue_generated', 0) for d in portfolio_data)
        active_domains = len([d for d in portfolio_data if d.get('status') == 'active'])
        sold_domains = len([d for d in portfolio_data if d.get('status') == 'sold'])
        
        chart_data = {
            'labels': ['Total Investment', 'Total Revenue', 'Current Value'],
            'datasets': [{
                'label': 'Portfolio Overview',
                'data': [total_investment, total_revenue, total_investment + (total_revenue - total_investment)],
                'backgroundColor': ['#ff6384', '#36a2eb', '#4bc0c0'],
                'borderColor': ['#ff6384', '#36a2eb', '#4bc0c0'],
                'borderWidth': 2
            }]
        }
        
        return self._render_chart('portfolio-overview', ChartType.BAR, chart_data, 
                                'Portfolio Overview', f'{total_domains} domains total')
    
    def create_roi_trend_chart(self, portfolio_data: List[Dict[str, Any]]) -> str:
        """Create ROI trend chart over time."""
        # Group domains by month
        monthly_data = {}
        
        for domain in portfolio_data:
            purchase_date = domain.get('purchase_date')
            if purchase_date:
                try:
                    date = datetime.fromisoformat(purchase_date.replace('Z', '+00:00'))
                    month_key = date.strftime('%Y-%m')
                    
                    if month_key not in monthly_data:
                        monthly_data[month_key] = {'investment': 0, 'revenue': 0, 'count': 0}
                    
                    monthly_data[month_key]['investment'] += domain.get('purchase_price', 0)
                    monthly_data[month_key]['revenue'] += domain.get('revenue_generated', 0)
                    monthly_data[month_key]['count'] += 1
                except:
                    continue
        
        # Sort by date and calculate cumulative ROI
        sorted_months = sorted(monthly_data.keys())
        labels = []
        roi_data = []
        cumulative_investment = 0
        cumulative_revenue = 0
        
        for month in sorted_months:
            cumulative_investment += monthly_data[month]['investment']
            cumulative_revenue += monthly_data[month]['revenue']
            
            roi = ((cumulative_revenue - cumulative_investment) / cumulative_investment * 100) if cumulative_investment > 0 else 0
            
            labels.append(month)
            roi_data.append(round(roi, 2))
        
        chart_data = {
            'labels': labels,
            'datasets': [{
                'label': 'Cumulative ROI %',
                'data': roi_data,
                'borderColor': '#4bc0c0',
                'backgroundColor': 'rgba(75, 192, 192, 0.1)',
                'fill': True,
                'tension': 0.4
            }]
        }
        
        return self._render_chart('roi-trend', ChartType.LINE, chart_data, 
                                'ROI Trend Over Time', 'Cumulative return on investment')
    
    def create_niche_distribution_chart(self, portfolio_data: List[Dict[str, Any]]) -> str:
        """Create niche distribution pie chart."""
        niche_counts = {}
        niche_values = {}
        
        for domain in portfolio_data:
            niche = domain.get('niche', 'Unknown')
            value = domain.get('purchase_price', 0)
            
            niche_counts[niche] = niche_counts.get(niche, 0) + 1
            niche_values[niche] = niche_values.get(niche, 0) + value
        
        labels = list(niche_counts.keys())
        counts = list(niche_counts.values())
        values = list(niche_values.values())
        
        chart_data = {
            'labels': labels,
            'datasets': [{
                'label': 'Domains by Niche',
                'data': counts,
                'backgroundColor': [
                    '#ff6384', '#36a2eb', '#4bc0c0', '#ff9f40', '#9966ff',
                    '#ffcd56', '#ff6384', '#c9cbcf', '#4bc0c0', '#ff9f40'
                ][:len(labels)]
            }]
        }
        
        return self._render_chart('niche-distribution', ChartType.PIE, chart_data,
                                'Portfolio Distribution by Niche', f'{len(labels)} different niches')
    
    def create_performance_radar_chart(self, domain_metrics: Dict[str, Any]) -> str:
        """Create performance radar chart for a domain."""
        metrics = [
            ('Domain Rating', domain_metrics.get('dr', 0) / 100),
            ('Domain Authority', domain_metrics.get('da', 0) / 100),
            ('Brandability', domain_metrics.get('brandability_score', 0)),
            ('Market Potential', domain_metrics.get('market_score', 0.5)),
            ('SEO Value', domain_metrics.get('seo_score', 0.5)),
            ('Investment Grade', domain_metrics.get('investment_grade', 0.5))
        ]
        
        labels = [metric[0] for metric in metrics]
        data = [metric[1] for metric in metrics]
        
        chart_data = {
            'labels': labels,
            'datasets': [{
                'label': 'Domain Performance',
                'data': data,
                'borderColor': '#36a2eb',
                'backgroundColor': 'rgba(54, 162, 235, 0.2)',
                'pointBackgroundColor': '#36a2eb',
                'pointBorderColor': '#fff',
                'pointHoverBackgroundColor': '#fff',
                'pointHoverBorderColor': '#36a2eb'
            }]
        }
        
        return self._render_chart('performance-radar', ChartType.RADAR, chart_data,
                                'Domain Performance Analysis', 'Multi-factor performance assessment')
    
    def create_risk_assessment_chart(self, portfolio_data: List[Dict[str, Any]]) -> str:
        """Create risk assessment distribution chart."""
        risk_levels = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0}
        
        for domain in portfolio_data:
            risk_level = domain.get('risk_level', 'MEDIUM').upper()
            if risk_level in risk_levels:
                risk_levels[risk_level] += 1
        
        chart_data = {
            'labels': list(risk_levels.keys()),
            'datasets': [{
                'label': 'Risk Distribution',
                'data': list(risk_levels.values()),
                'backgroundColor': ['#4bc0c0', '#ffcd56', '#ff9f40', '#ff6384'],
                'borderColor': ['#4bc0c0', '#ffcd56', '#ff9f40', '#ff6384'],
                'borderWidth': 2
            }]
        }
        
        return self._render_chart('risk-assessment', ChartType.DOUGHNUT, chart_data,
                                'Portfolio Risk Assessment', 'Risk level distribution')
    
    def create_monthly_revenue_chart(self, portfolio_data: List[Dict[str, Any]]) -> str:
        """Create monthly revenue chart."""
        monthly_revenue = {}
        
        for domain in portfolio_data:
            if domain.get('status') == 'sold' and domain.get('sale_date'):
                try:
                    sale_date = datetime.fromisoformat(domain['sale_date'].replace('Z', '+00:00'))
                    month_key = sale_date.strftime('%Y-%m')
                    
                    revenue = domain.get('revenue_generated', 0)
                    monthly_revenue[month_key] = monthly_revenue.get(month_key, 0) + revenue
                except:
                    continue
        
        # Fill in missing months with 0
        if monthly_revenue:
            start_date = datetime.strptime(min(monthly_revenue.keys()), '%Y-%m')
            end_date = datetime.strptime(max(monthly_revenue.keys()), '%Y-%m')
            
            current_date = start_date
            while current_date <= end_date:
                month_key = current_date.strftime('%Y-%m')
                if month_key not in monthly_revenue:
                    monthly_revenue[month_key] = 0
                current_date = current_date.replace(day=1) + timedelta(days=32)
                current_date = current_date.replace(day=1)
        
        sorted_months = sorted(monthly_revenue.keys())
        labels = sorted_months
        data = [monthly_revenue[month] for month in sorted_months]
        
        chart_data = {
            'labels': labels,
            'datasets': [{
                'label': 'Monthly Revenue',
                'data': data,
                'backgroundColor': 'rgba(75, 192, 192, 0.6)',
                'borderColor': '#4bc0c0',
                'borderWidth': 2
            }]
        }
        
        return self._render_chart('monthly-revenue', ChartType.BAR, chart_data,
                                'Monthly Revenue', 'Revenue generated from domain sales')
    
    def _render_chart(self, chart_id: str, chart_type: ChartType, data: Dict[str, Any],
                     title: str, subtitle: str = None) -> str:
        """Render chart with Chart.js."""
        template = """
        <div class="chart-container">
            <div class="chart-header">
                <h3 class="chart-title">{{ title }}</h3>
                {% if subtitle %}
                <p class="chart-subtitle">{{ subtitle }}</p>
                {% endif %}
            </div>
            <div class="chart-wrapper">
                <canvas id="{{ chart_id }}" width="400" height="200"></canvas>
            </div>
        </div>
        
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <script>
        (function() {
            const ctx = document.getElementById('{{ chart_id }}').getContext('2d');
            
            const config = {
                type: '{{ chart_type.value }}',
                data: {{ data | tojson }},
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                padding: 20,
                                usePointStyle: true
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: '#fff',
                            bodyColor: '#fff',
                            borderColor: '#ddd',
                            borderWidth: 1,
                            cornerRadius: 8,
                            displayColors: true
                        }
                    },
                    {% if chart_type.value == 'line' or chart_type.value == 'area' %}
                    scales: {
                        x: {
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            }
                        }
                    },
                    {% elif chart_type.value == 'bar' %}
                    scales: {
                        x: {
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            }
                        }
                    },
                    {% elif chart_type.value == 'radar' %}
                    scales: {
                        r: {
                            beginAtZero: true,
                            max: 1,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            },
                            pointLabels: {
                                font: {
                                    size: 12
                                }
                            }
                        }
                    },
                    {% endif %}
                    animation: {
                        duration: 1000,
                        easing: 'easeInOutQuart'
                    }
                }
            };
            
            new Chart(ctx, config);
        })();
        </script>
        
        <style>
        .chart-container {
            background: white;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .chart-header {
            margin-bottom: 20px;
            text-align: center;
        }
        
        .chart-title {
            font-size: 18px;
            font-weight: 600;
            color: #1a1a1a;
            margin: 0 0 8px 0;
        }
        
        .chart-subtitle {
            font-size: 14px;
            color: #666;
            margin: 0;
        }
        
        .chart-wrapper {
            position: relative;
            height: 300px;
            width: 100%;
        }
        
        @media (max-width: 768px) {
            .chart-container {
                padding: 16px;
                border-radius: 8px;
            }
            
            .chart-title {
                font-size: 16px;
            }
            
            .chart-subtitle {
                font-size: 12px;
            }
            
            .chart-wrapper {
                height: 250px;
            }
        }
        </style>
        """
        
        return render_template_string(template,
                                    chart_id=chart_id,
                                    chart_type=chart_type,
                                    data=data,
                                    title=title,
                                    subtitle=subtitle)

class DashboardBuilder:
    """Dashboard component builder."""
    
    def __init__(self):
        self.portfolio_viz = PortfolioVisualization()
        self.logger = logging.getLogger('ui.dashboard')
    
    def create_executive_dashboard(self, portfolio_data: List[Dict[str, Any]],
                                 analytics_data: Dict[str, Any]) -> str:
        """Create executive dashboard with key metrics."""
        # Calculate key metrics
        total_domains = len(portfolio_data)
        total_investment = sum(d.get('purchase_price', 0) for d in portfolio_data)
        total_revenue = sum(d.get('revenue_generated', 0) for d in portfolio_data)
        roi_percentage = ((total_revenue - total_investment) / total_investment * 100) if total_investment > 0 else 0
        
        active_domains = len([d for d in portfolio_data if d.get('status') == 'active'])
        sold_domains = len([d for d in portfolio_data if d.get('status') == 'sold'])
        
        # Create charts
        overview_chart = self.portfolio_viz.create_portfolio_overview_chart(portfolio_data)
        roi_trend_chart = self.portfolio_viz.create_roi_trend_chart(portfolio_data)
        niche_chart = self.portfolio_viz.create_niche_distribution_chart(portfolio_data)
        risk_chart = self.portfolio_viz.create_risk_assessment_chart(portfolio_data)
        
        template = """
        <div class="executive-dashboard">
            <div class="dashboard-header">
                <h1>Executive Dashboard</h1>
                <p class="dashboard-subtitle">Portfolio performance overview</p>
            </div>
            
            <div class="metrics-grid">
                <div class="metric-card">
                    <div class="metric-value">${{ "{:,.2f}".format(total_investment) }}</div>
                    <div class="metric-label">Total Investment</div>
                </div>
                
                <div class="metric-card">
                    <div class="metric-value">${{ "{:,.2f}".format(total_revenue) }}</div>
                    <div class="metric-label">Total Revenue</div>
                </div>
                
                <div class="metric-card">
                    <div class="metric-value {{ 'positive' if roi_percentage > 0 else 'negative' }}">
                        {{ "{:+.1f}".format(roi_percentage) }}%
                    </div>
                    <div class="metric-label">ROI</div>
                </div>
                
                <div class="metric-card">
                    <div class="metric-value">{{ total_domains }}</div>
                    <div class="metric-label">Total Domains</div>
                    <div class="metric-detail">{{ active_domains }} active, {{ sold_domains }} sold</div>
                </div>
            </div>
            
            <div class="charts-grid">
                <div class="chart-section">
                    {{ overview_chart | safe }}
                </div>
                
                <div class="chart-section">
                    {{ roi_trend_chart | safe }}
                </div>
                
                <div class="chart-section">
                    {{ niche_chart | safe }}
                </div>
                
                <div class="chart-section">
                    {{ risk_chart | safe }}
                </div>
            </div>
        </div>
        
        <style>
        .executive-dashboard {
            padding: 20px;
            background: #f8f9fa;
            min-height: 100vh;
        }
        
        .dashboard-header {
            text-align: center;
            margin-bottom: 30px;
        }
        
        .dashboard-header h1 {
            font-size: 32px;
            font-weight: 700;
            color: #1a1a1a;
            margin: 0 0 8px 0;
        }
        
        .dashboard-subtitle {
            font-size: 16px;
            color: #666;
            margin: 0;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .metric-card {
            background: white;
            padding: 24px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
            text-align: center;
        }
        
        .metric-value {
            font-size: 28px;
            font-weight: 700;
            color: #1a1a1a;
            margin-bottom: 8px;
        }
        
        .metric-value.positive {
            color: #28a745;
        }
        
        .metric-value.negative {
            color: #dc3545;
        }
        
        .metric-label {
            font-size: 14px;
            font-weight: 500;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .metric-detail {
            font-size: 12px;
            color: #999;
            margin-top: 4px;
        }
        
        .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 20px;
        }
        
        .chart-section {
            min-height: 400px;
        }
        
        @media (max-width: 768px) {
            .executive-dashboard {
                padding: 16px;
            }
            
            .dashboard-header h1 {
                font-size: 24px;
            }
            
            .metrics-grid {
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 16px;
            }
            
            .metric-card {
                padding: 20px;
            }
            
            .metric-value {
                font-size: 24px;
            }
            
            .charts-grid {
                grid-template-columns: 1fr;
                gap: 16px;
            }
        }
        </style>
        """
        
        return render_template_string(template,
                                    total_investment=total_investment,
                                    total_revenue=total_revenue,
                                    roi_percentage=roi_percentage,
                                    total_domains=total_domains,
                                    active_domains=active_domains,
                                    sold_domains=sold_domains,
                                    overview_chart=overview_chart,
                                    roi_trend_chart=roi_trend_chart,
                                    niche_chart=niche_chart,
                                    risk_chart=risk_chart)

# Global visualization instances
portfolio_visualization = PortfolioVisualization()
dashboard_builder = DashboardBuilder()
