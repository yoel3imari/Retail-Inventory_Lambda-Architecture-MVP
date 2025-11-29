# Retail Inventory Lambda Architecture - Grafana Dashboard Specification

## Dashboard Overview

**Title**: Retail Inventory Analytics Dashboard  
**Description**: Comprehensive monitoring and analytics dashboard for retail inventory management, sales performance, and demand forecasting  
**Target Audience**: Business Analysts & Operations Managers  
**Refresh Interval**: 30 seconds (real-time panels), 5 minutes (aggregated panels)  
**Default Time Range**: Last 24 hours (with quick ranges: 1h, 6h, 24h, 7d, 30d)

## Dashboard Layout Structure

### Row 1: Executive KPIs (Top Row)
- **Position**: Top of dashboard, full width
- **Purpose**: High-level business metrics at a glance
- **Refresh**: 30 seconds

### Row 2: Sales Performance & Revenue
- **Position**: Left side, 2/3 width
- **Purpose**: Detailed sales analysis and trends
- **Refresh**: 1 minute

### Row 3: Inventory & Operations
- **Position**: Right side, 1/3 width
- **Purpose**: Inventory levels and operational efficiency
- **Refresh**: 1 minute

### Row 4: Store & Category Analysis
- **Position**: Left side, 2/3 width
- **Purpose**: Comparative performance analysis
- **Refresh**: 5 minutes

### Row 5: Demand Forecasting & ML Insights
- **Position**: Right side, 1/3 width
- **Purpose**: Predictive analytics and model performance
- **Refresh**: 5 minutes

### Row 6: Time-based Trends & Patterns
- **Position**: Full width, bottom
- **Purpose**: Historical trends and pattern analysis
- **Refresh**: 5 minutes

## Panel Specifications

### Row 1: Executive KPIs

#### Panel 1.1: Total Revenue (Today)
- **Type**: Stat Panel
- **Query**: 
```sql
SELECT 
    SUM(total_revenue) as revenue_today
FROM daily_sales_summary 
WHERE date = today()
```
- **Color**: Green (#2ecc71)
- **Thresholds**: 
  - 0-1000: Red
  - 1000-5000: Yellow  
  - 5000+: Green

#### Panel 1.2: Transaction Volume (Today)
- **Type**: Stat Panel
- **Query**:
```sql
SELECT 
    SUM(transaction_count) as transactions_today
FROM daily_sales_summary 
WHERE date = today()
```
- **Color**: Blue (#3498db)

#### Panel 1.3: Active Products
- **Type**: Stat Panel
- **Query**:
```sql
SELECT 
    COUNT(DISTINCT product_id) as active_products
FROM retail_events_realtime 
WHERE event_time >= now() - INTERVAL 24 HOUR
```
- **Color**: Purple (#9b59b6)

#### Panel 1.4: Return Rate (%)
- **Type**: Stat Panel
- **Query**:
```sql
SELECT 
    (SUM(if(transaction_type = 'RETURN', quantity, 0)) / 
     NULLIF(SUM(if(transaction_type = 'SALE', quantity, 0)), 0)) * 100 as return_rate
FROM retail_events_unified 
WHERE event_time >= today()
```
- **Color**: Orange (#e67e22)
- **Thresholds**:
  - 0-2%: Green
  - 2-5%: Yellow
  - 5%+: Red

#### Panel 1.5: Forecast Accuracy
- **Type**: Stat Panel
- **Query**:
```sql
SELECT 
    AVG(percentage_error) as avg_forecast_error
FROM prediction_accuracy 
WHERE forecast_date >= today() - INTERVAL 7 DAY
```
- **Color**: Teal (#1abc9c)
- **Thresholds**:
  - 0-10%: Green
  - 10-20%: Yellow
  - 20%+: Red

### Row 2: Sales Performance & Revenue

#### Panel 2.1: Revenue Trend (Last 24 Hours)
- **Type**: Time Series Chart
- **Query**:
```sql
SELECT 
    hour as time,
    SUM(total_revenue) as revenue
FROM hourly_sales_summary 
WHERE hour >= now() - INTERVAL 24 HOUR
GROUP BY hour
ORDER BY hour
```
- **Color**: Gradient blue
- **Y-axis**: Revenue ($)
- **Fill**: 0.2

#### Panel 2.2: Transaction Volume by Hour
- **Type**: Bar Chart
- **Query**:
```sql
SELECT 
    toHour(hour) as hour_of_day,
    SUM(transaction_count) as transactions
FROM hourly_sales_summary 
WHERE hour >= today()
GROUP BY hour_of_day
ORDER BY hour_of_day
```
- **Color**: Orange gradient
- **X-axis**: Hour of Day (0-23)

#### Panel 2.3: Average Transaction Value
- **Type**: Time Series Chart
- **Query**:
```sql
SELECT 
    hour as time,
    SUM(total_revenue) / SUM(transaction_count) as avg_transaction_value
FROM hourly_sales_summary 
WHERE hour >= now() - INTERVAL 24 HOUR
GROUP BY hour
ORDER BY hour
```
- **Color**: Purple
- **Y-axis**: Average Value ($)

### Row 3: Inventory & Operations

#### Panel 3.1: Restock Recommendations
- **Type**: Table
- **Query**:
```sql
SELECT 
    product_id,
    store_id,
    forecast_date,
    predicted_demand_7d,
    historical_avg_7d,
    demand_ratio,
    recommendation
FROM restock_recommendations 
WHERE forecast_date BETWEEN today() AND today() + INTERVAL 3 DAY
ORDER BY demand_ratio DESC
LIMIT 10
```
- **Columns**: Product, Store, Date, Predicted, Historical, Ratio, Recommendation
- **Color Coding**: 
  - HIGH_DEMAND: Red
  - MODERATE_INCREASE: Orange
  - LOW_DEMAND: Yellow
  - NORMAL: Green

#### Panel 3.2: Peak Hours Analysis
- **Type**: Heatmap
- **Query**:
```sql
SELECT 
    day_of_week,
    hour,
    revenue
FROM peak_hours_by_day 
ORDER BY day_of_week, hour
```
- **X-axis**: Day of Week (1-7)
- **Y-axis**: Hour (0-23)
- **Color Scale**: Blue (low) to Red (high)

#### Panel 3.3: Return Analysis by Category
- **Type**: Pie Chart
- **Query**:
```sql
SELECT 
    category,
    return_rate_pct
FROM return_rate_analysis 
WHERE sales_count > 10
ORDER BY return_rate_pct DESC
LIMIT 8
```
- **Colors**: Category-based palette
- **Show Values**: Percentage

### Row 4: Store & Category Analysis

#### Panel 4.1: Store Performance Comparison
- **Type**: Bar Chart
- **Query**:
```sql
SELECT 
    store_id,
    SUM(daily_revenue) as total_revenue,
    AVG(avg_transaction_value) as avg_transaction
FROM store_performance_comparison 
WHERE date >= today() - INTERVAL 7 DAY
GROUP BY store_id
ORDER BY total_revenue DESC
```
- **X-axis**: Store ID
- **Series**: Revenue (bars), Avg Transaction (line)

#### Panel 4.2: Category Revenue Distribution
- **Type**: Pie Chart
- **Query**:
```sql
SELECT 
    category,
    SUM(total_revenue) as revenue
FROM sales_by_category 
GROUP BY category
ORDER BY revenue DESC
```
- **Colors**: Distinct per category
- **Limit**: Top 8 categories

#### Panel 4.3: Product Performance Leaderboard
- **Type**: Table
- **Query**:
```sql
SELECT 
    product_id,
    category,
    total_revenue,
    total_quantity,
    avg_unit_price
FROM product_performance 
WHERE transaction_count > 5
ORDER BY total_revenue DESC
LIMIT 15
```
- **Columns**: Product, Category, Revenue, Quantity, Avg Price
- **Sort**: Revenue descending

### Row 5: Demand Forecasting & ML Insights

#### Panel 5.1: Demand Forecast vs Actual
- **Type**: Time Series Chart
- **Query**:
```sql
SELECT 
    forecast_date as time,
    predicted_demand,
    actual_demand
FROM prediction_accuracy 
WHERE forecast_date >= today() - INTERVAL 7 DAY
  AND product_id = '$product'  -- Template variable
ORDER BY time
```
- **Series**: Predicted (dashed), Actual (solid)
- **Colors**: Blue (predicted), Green (actual)

#### Panel 5.2: Model Performance Metrics
- **Type**: Gauge Panel
- **Query**:
```sql
SELECT 
    model_version,
    avg_absolute_error,
    avg_percentage_error
FROM model_performance_summary 
ORDER BY model_version DESC
LIMIT 1
```
- **Gauge Ranges**: 
  - 0-10%: Green
  - 10-20%: Yellow
  - 20%+: Red

#### Panel 5.3: Forecast Confidence Intervals
- **Type**: Time Series Chart
- **Query**:
```sql
SELECT 
    forecast_date as time,
    predicted_demand,
    confidence_lower,
    confidence_upper
FROM demand_predictions 
WHERE forecast_date BETWEEN today() AND today() + INTERVAL 3 DAY
  AND product_id = '$product'  -- Template variable
ORDER BY time
```
- **Display**: Line with confidence band
- **Colors**: Main line with transparent fill

### Row 6: Time-based Trends & Patterns

#### Panel 6.1: Weekly Sales Pattern
- **Type**: Time Series Chart
- **Query**:
```sql
SELECT 
    date as time,
    SUM(total_revenue) as daily_revenue
FROM daily_sales_summary 
WHERE date >= today() - INTERVAL 30 DAY
GROUP BY date
ORDER BY time
```
- **Period**: 30 days
- **Show**: Trend line

#### Panel 6.2: Seasonal Category Trends
- **Type**: Time Series Chart
- **Query**:
```sql
SELECT 
    date as time,
    category,
    SUM(total_revenue) as revenue
FROM daily_sales_summary 
WHERE date >= today() - INTERVAL 90 DAY
  AND category IN ($categories)  -- Template variable
GROUP BY date, category
ORDER BY time
```
- **Multiple Series**: One per selected category
- **Colors**: Distinct per category

#### Panel 6.3: Anomaly Detection
- **Type**: Time Series Chart
- **Query**:
```sql
SELECT 
    hour as time,
    category,
    hourly_revenue,
    moving_avg_24h,
    std_dev_24h,
    hourly_revenue > (moving_avg_24h + 2 * std_dev_24h) as is_anomaly
FROM sales_anomaly_detection 
WHERE hour >= now() - INTERVAL 24 HOUR
ORDER BY time
```
- **Highlight**: Anomalies in red
- **Show**: Moving average line

## Template Variables

### Variable 1: Time Range
- **Name**: `time_range`
- **Type**: Custom
- **Default**: `24h`
- **Options**: `1h`, `6h`, `24h`, `7d`, `30d`

### Variable 2: Product Selection
- **Name**: `product`
- **Type**: Query
- **Query**: 
```sql
SELECT DISTINCT product_id FROM product_performance_summary ORDER BY product_id
```
- **Multi-value**: Yes
- **Include All**: Yes

### Variable 3: Category Selection
- **Name**: `categories`
- **Type**: Query
- **Query**:
```sql
SELECT DISTINCT category FROM sales_by_category ORDER BY category
```
- **Multi-value**: Yes
- **Include All**: Yes

### Variable 4: Store Selection
- **Name**: `store`
- **Type**: Query
- **Query**:
```sql
SELECT DISTINCT store_id FROM sales_by_store ORDER BY store_id
```
- **Multi-value**: Yes
- **Include All**: Yes

## Color Scheme

### Primary Colors
- **Revenue/Positive**: Green (#2ecc71)
- **Transactions**: Blue (#3498db)
- **Alerts/Warnings**: Orange (#e67e22)
- **Errors/Negative**: Red (#e74c3c)
- **Neutral**: Gray (#95a5a6)

### Category Colors
- **Electronics**: Purple (#9b59b6)
- **Clothing**: Pink (#e91e63)
- **Home Goods**: Brown (#795548)
- **Sports**: Green (#4caf50)
- **Books**: Blue (#2196f3)

## Alerting Rules

### Alert 1: Low Inventory
- **Condition**: Restock recommendation = "HIGH_DEMAND"
- **Severity**: Critical
- **Notification**: Email + Slack

### Alert 2: Sales Anomaly
- **Condition**: Revenue > (24h moving avg + 2σ)
- **Severity**: Warning
- **Notification**: Email

### Alert 3: High Return Rate
- **Condition**: Return rate > 5%
- **Severity**: Warning
- **Notification**: Email

### Alert 4: Forecast Inaccuracy
- **Condition**: Forecast error > 20%
- **Severity**: Info
- **Notification**: Dashboard only

## Implementation Notes

1. **Data Source**: ClickHouse (configured in datasources/clickhouse.yml)
2. **Refresh Intervals**: 
   - Real-time panels: 30s
   - Aggregated panels: 5m
   - Historical panels: 15m
3. **Time Zones**: UTC (configure time zone in Grafana settings)
4. **Permissions**: Read-only access for business users
5. **Export**: Enable PDF export for reporting

This specification provides a comprehensive foundation for implementing the Grafana dashboard that meets the needs of business analysts and operations managers in the retail inventory management system.