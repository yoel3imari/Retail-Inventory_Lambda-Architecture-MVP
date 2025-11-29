# Grafana Dashboard JSON Specification

This document contains the JSON specification for the Retail Inventory Analytics Dashboard that can be used for Grafana provisioning.

## Dashboard JSON Structure

```json
{
  "dashboard": {
    "id": null,
    "uid": "retail-inventory-dashboard",
    "title": "Retail Inventory Analytics Dashboard",
    "tags": ["retail", "inventory", "sales", "forecasting"],
    "timezone": "browser",
    "panels": [
      {
        "id": 1,
        "title": "Total Revenue (Today)",
        "type": "stat",
        "targets": [
          {
            "rawSql": "SELECT SUM(total_revenue) as revenue_today FROM daily_sales_summary WHERE date = today()",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {
              "mode": "thresholds"
            },
            "thresholds": {
              "steps": [
                {"color": "red", "value": null},
                {"color": "yellow", "value": 1000},
                {"color": "green", "value": 5000}
              ]
            },
            "unit": "currencyUSD"
          }
        },
        "gridPos": {"h": 8, "w": 6, "x": 0, "y": 0}
      },
      {
        "id": 2,
        "title": "Transaction Volume (Today)",
        "type": "stat",
        "targets": [
          {
            "rawSql": "SELECT SUM(transaction_count) as transactions_today FROM daily_sales_summary WHERE date = today()",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"},
            "unit": "short"
          }
        },
        "gridPos": {"h": 8, "w": 6, "x": 6, "y": 0}
      },
      {
        "id": 3,
        "title": "Active Products",
        "type": "stat",
        "targets": [
          {
            "rawSql": "SELECT COUNT(DISTINCT product_id) as active_products FROM retail_events_realtime WHERE event_time >= now() - INTERVAL 24 HOUR",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"},
            "unit": "short"
          }
        },
        "gridPos": {"h": 8, "w": 4, "x": 12, "y": 0}
      },
      {
        "id": 4,
        "title": "Return Rate (%)",
        "type": "stat",
        "targets": [
          {
            "rawSql": "SELECT (SUM(if(transaction_type = 'RETURN', quantity, 0)) / NULLIF(SUM(if(transaction_type = 'SALE', quantity, 0)), 0)) * 100 as return_rate FROM retail_events_unified WHERE event_time >= today()",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {
              "mode": "thresholds"
            },
            "thresholds": {
              "steps": [
                {"color": "green", "value": null},
                {"color": "yellow", "value": 2},
                {"color": "red", "value": 5}
              ]
            },
            "unit": "percent"
          }
        },
        "gridPos": {"h": 8, "w": 4, "x": 16, "y": 0}
      },
      {
        "id": 5,
        "title": "Forecast Accuracy",
        "type": "stat",
        "targets": [
          {
            "rawSql": "SELECT AVG(percentage_error) as avg_forecast_error FROM prediction_accuracy WHERE forecast_date >= today() - INTERVAL 7 DAY",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {
              "mode": "thresholds"
            },
            "thresholds": {
              "steps": [
                {"color": "green", "value": null},
                {"color": "yellow", "value": 10},
                {"color": "red", "value": 20}
              ]
            },
            "unit": "percent"
          }
        },
        "gridPos": {"h": 8, "w": 4, "x": 20, "y": 0}
      },
      {
        "id": 6,
        "title": "Revenue Trend (Last 24 Hours)",
        "type": "timeseries",
        "targets": [
          {
            "rawSql": "SELECT hour as time, SUM(total_revenue) as revenue FROM hourly_sales_summary WHERE hour >= now() - INTERVAL 24 HOUR GROUP BY hour ORDER BY hour",
            "format": "time_series"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"},
            "unit": "currencyUSD"
          }
        },
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 8}
      },
      {
        "id": 7,
        "title": "Transaction Volume by Hour",
        "type": "barchart",
        "targets": [
          {
            "rawSql": "SELECT toHour(hour) as hour_of_day, SUM(transaction_count) as transactions FROM hourly_sales_summary WHERE hour >= today() GROUP BY hour_of_day ORDER BY hour_of_day",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"}
          }
        },
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 8}
      },
      {
        "id": 8,
        "title": "Restock Recommendations",
        "type": "table",
        "targets": [
          {
            "rawSql": "SELECT product_id, store_id, forecast_date, predicted_demand_7d, historical_avg_7d, demand_ratio, recommendation FROM restock_recommendations WHERE forecast_date BETWEEN today() AND today() + INTERVAL 3 DAY ORDER BY demand_ratio DESC LIMIT 10",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "thresholds"}
          }
        },
        "gridPos": {"h": 8, "w": 8, "x": 16, "y": 16}
      },
      {
        "id": 9,
        "title": "Store Performance Comparison",
        "type": "barchart",
        "targets": [
          {
            "rawSql": "SELECT store_id, SUM(daily_revenue) as total_revenue, AVG(avg_transaction_value) as avg_transaction FROM store_performance_comparison WHERE date >= today() - INTERVAL 7 DAY GROUP BY store_id ORDER BY total_revenue DESC",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"}
          }
        },
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 16}
      },
      {
        "id": 10,
        "title": "Category Revenue Distribution",
        "type": "piechart",
        "targets": [
          {
            "rawSql": "SELECT category, SUM(total_revenue) as revenue FROM sales_by_category GROUP BY category ORDER BY revenue DESC",
            "format": "table"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"}
          }
        },
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 16}
      },
      {
        "id": 11,
        "title": "Demand Forecast vs Actual",
        "type": "timeseries",
        "targets": [
          {
            "rawSql": "SELECT forecast_date as time, predicted_demand, actual_demand FROM prediction_accuracy WHERE forecast_date >= today() - INTERVAL 7 DAY AND product_id = '$product' ORDER BY time",
            "format": "time_series"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"}
          }
        },
        "gridPos": {"h": 8, "w": 8, "x": 16, "y": 24}
      },
      {
        "id": 12,
        "title": "Weekly Sales Pattern",
        "type": "timeseries",
        "targets": [
          {
            "rawSql": "SELECT date as time, SUM(total_revenue) as daily_revenue FROM daily_sales_summary WHERE date >= today() - INTERVAL 30 DAY GROUP BY date ORDER BY time",
            "format": "time_series"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {"mode": "palette-classic"},
            "unit": "currencyUSD"
          }
        },
        "gridPos": {"h": 8, "w": 24, "x": 0, "y": 32}
      }
    ],
    "time": {
      "from": "now-24h",
      "to": "now"
    },
    "timepicker": {
      "refresh_intervals": ["30s", "1m", "5m", "15m", "30m", "1h", "2h", "1d"],
      "time_options": ["5m", "15m", "1h", "6h", "12h", "24h", "2d", "7d", "30d"]
    },
    "templating": {
      "list": [
        {
          "name": "time_range",
          "type": "custom",
          "query": "24h",
          "options": [
            {"value": "1h", "text": "Last 1 hour"},
            {"value": "6h", "text": "Last 6 hours"},
            {"value": "24h", "text": "Last 24 hours"},
            {"value": "7d", "text": "Last 7 days"},
            {"value": "30d", "text": "Last 30 days"}
          ],
          "current": {"value": "24h", "text": "Last 24 hours"}
        },
        {
          "name": "product",
          "type": "query",
          "datasource": "ClickHouse",
          "query": "SELECT DISTINCT product_id FROM product_performance_summary ORDER BY product_id",
          "multi": true,
          "includeAll": true,
          "current": {"value": ["$__all"], "text": "All"}
        },
        {
          "name": "categories",
          "type": "query",
          "datasource": "ClickHouse",
          "query": "SELECT DISTINCT category FROM sales_by_category ORDER BY category",
          "multi": true,
          "includeAll": true,
          "current": {"value": ["$__all"], "text": "All"}
        },
        {
          "name": "store",
          "type": "query",
          "datasource": "ClickHouse",
          "query": "SELECT DISTINCT store_id FROM sales_by_store ORDER BY store_id",
          "multi": true,
          "includeAll": true,
          "current": {"value": ["$__all"], "text": "All"}
        }
      ]
    },
    "refresh": "30s",
    "schemaVersion": 37,
    "version": 1,
    "links": [],
    "gnetId": null
  },
  "folderId": 0,
  "message": "Retail Inventory Dashboard created",
  "overwrite": false
}
```

## Implementation Notes

### Panel Grid Positions
The dashboard uses a 24-column grid system:
- **Row 1 (0-8)**: Executive KPIs (5 panels)
- **Row 2 (8-16)**: Sales Performance (2 panels)
- **Row 3 (16-24)**: Store & Inventory (3 panels)
- **Row 4 (24-32)**: Forecasting & ML (1 panel)
- **Row 5 (32-40)**: Trends (1 panel)

### Data Source Configuration
Ensure the ClickHouse data source is configured with:
- **Name**: ClickHouse
- **Type**: vertamedia-clickhouse-datasource
- **URL**: http://clickhouse:8123
- **Database**: retail
- **Username**: default
- **Password**: password123

### Template Variables
The dashboard includes 4 template variables for dynamic filtering:
1. `time_range` - Custom time range selector
2. `product` - Multi-select product filter
3. `categories` - Multi-select category filter
4. `store` - Multi-select store filter

### Alert Configuration
To enable alerts, configure alert rules in Grafana with conditions based on:
- High return rates (>5%)
- Low inventory levels (HIGH_DEMAND recommendations)
- Sales anomalies (2σ deviations from moving average)
- Forecast inaccuracies (>20% error)

This JSON specification provides a complete foundation for implementing the Retail Inventory Analytics Dashboard in Grafana.