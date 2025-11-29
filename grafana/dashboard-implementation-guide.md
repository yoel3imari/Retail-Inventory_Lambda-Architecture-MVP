# Retail Inventory Dashboard - Implementation Guide

## Overview

This guide provides step-by-step instructions for implementing the Retail Inventory Analytics Dashboard in Grafana using the provided specifications.

## Prerequisites

### System Requirements
- Grafana 8.0+ with ClickHouse datasource plugin
- ClickHouse database with retail schema
- Access to ClickHouse credentials
- Grafana provisioning enabled

### Required ClickHouse Tables
Ensure the following tables exist in your ClickHouse `retail` database:
- `retail_events_realtime`
- `daily_sales_summary` 
- `hourly_sales_summary`
- `product_performance_summary`
- `demand_predictions`
- `prediction_accuracy`
- `restock_recommendations`
- `sales_by_category`
- `store_performance_comparison`

## Implementation Steps

### Step 1: Configure ClickHouse Data Source

1. **Navigate to Grafana Data Sources**
   - Go to Configuration → Data Sources
   - Click "Add data source"

2. **Configure ClickHouse Connection**
   ```yaml
   Name: ClickHouse
   Type: ClickHouse
   URL: http://clickhouse:8123
   Access: Server (Default)
   Database: retail
   Username: default
   Password: password123
   ```

3. **Test Connection**
   - Click "Save & Test"
   - Verify "Data source is working" message

### Step 2: Create Dashboard from JSON

#### Option A: Import via Grafana UI
1. **Navigate to Dashboards**
   - Go to + → Import
   - Copy JSON from `dashboard-json-specification.md`
   - Paste into "Import via panel json" text area
   - Click "Load"
   - Set dashboard name and folder
   - Click "Import"

#### Option B: Provision via Configuration Files
1. **Create Dashboard JSON File**
   ```bash
   # Create directory for dashboard files
   mkdir -p grafana/provisioning/dashboards/retail
   
   # Convert specification to actual JSON file
   # Copy the JSON from dashboard-json-specification.md to:
   # grafana/provisioning/dashboards/retail/retail-inventory-dashboard.json
   ```

2. **Update Dashboards Provisioning Configuration**
   Edit `grafana/provisioning/dashboards/dashboards.yml`:
   ```yaml
   apiVersion: 1
   
   providers:
     - name: 'default'
       orgId: 1
       folder: 'Retail'
       type: file
       disableDeletion: false
       updateIntervalSeconds: 10
       allowUiUpdates: true
       options:
         path: /etc/grafana/provisioning/dashboards/retail
   ```

### Step 3: Configure Template Variables

The dashboard includes 4 template variables that should work automatically:

1. **Time Range Selector** - Custom time ranges
2. **Product Filter** - Dynamic product list from ClickHouse
3. **Category Filter** - Dynamic category list from ClickHouse  
4. **Store Filter** - Dynamic store list from ClickHouse

### Step 4: Set Up Alerting (Optional)

#### Alert 1: High Return Rate
```yaml
# In Grafana Alert Rules
- name: High Return Rate Alert
  conditions:
    - query: 
        refId: A
        rawSql: >
          SELECT 
            (SUM(if(transaction_type = 'RETURN', quantity, 0)) / 
             NULLIF(SUM(if(transaction_type = 'SALE', quantity, 0)), 0)) * 100 as return_rate
          FROM retail_events_unified 
          WHERE event_time >= now() - INTERVAL 1 HOUR
      reducer: avg()
      evaluator:
        params: [5]
        type: gt
      operator: and
```

#### Alert 2: Low Inventory Alert
```yaml
- name: Low Inventory Alert
  conditions:
    - query:
        refId: A
        rawSql: >
          SELECT COUNT(*) as high_demand_count
          FROM restock_recommendations 
          WHERE recommendation = 'HIGH_DEMAND'
            AND forecast_date = today()
      reducer: avg()
      evaluator:
        params: [0]
        type: gt
      operator: and
```

### Step 5: Configure Refresh Intervals

Set appropriate refresh intervals based on data freshness requirements:

- **Real-time Panels**: 30 seconds
- **Aggregated Data**: 5 minutes  
- **Historical Trends**: 15 minutes
- **ML Predictions**: 1 hour

### Step 6: User Access Configuration

#### Create User Groups
1. **Business Analysts Group**
   - Read-only access to dashboard
   - Can export reports
   - Cannot modify queries

2. **Operations Managers Group**  
   - Can create alerts
   - Can modify time ranges
   - Read-only for sensitive data

#### Set Permissions
```bash
# Example using Grafana API
curl -X POST \
  http://grafana:3000/api/teams \
  -H 'Authorization: Bearer <api-key>' \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "retail-business-analysts",
    "email": "analysts@company.com"
  }'
```

## Dashboard Customization

### Color Scheme Modifications

To change the color scheme, modify the `fieldConfig.defaults.color` section in each panel:

```json
"fieldConfig": {
  "defaults": {
    "color": {
      "mode": "palette-classic",
      "fixedColor": "green"
    }
  }
}
```

### Adding New Panels

1. **Identify Data Source**
   - Check available ClickHouse tables
   - Write appropriate SQL query

2. **Create Panel Configuration**
   ```json
   {
     "id": 13,
     "title": "New Panel Title",
     "type": "stat",
     "targets": [
       {
         "rawSql": "SELECT COUNT(*) as count FROM table",
         "format": "table"
       }
     ],
     "gridPos": {"h": 8, "w": 6, "x": 0, "y": 40}
   }
   ```

3. **Update Grid Position**
   - Use 24-column grid system
   - Calculate positions to avoid overlaps

### Performance Optimization

#### Query Optimization Tips
1. **Use Materialized Views**
   ```sql
   -- Prefer materialized views over raw tables
   SELECT * FROM daily_sales_summary -- Fast
   SELECT * FROM retail_events_realtime -- Slow
   ```

2. **Add Time Filters**
   ```sql
   -- Good: Time-bound query
   SELECT * FROM table WHERE time >= now() - INTERVAL 24 HOUR
   
   -- Bad: Unbounded query  
   SELECT * FROM table
   ```

3. **Use Aggregated Data**
   ```sql
   -- Good: Use pre-aggregated data
   SELECT SUM(revenue) FROM daily_sales_summary
   
   -- Bad: Aggregate on the fly
   SELECT SUM(quantity * price) FROM raw_events
   ```

#### Caching Configuration
```yaml
# In grafana.ini
[dashboards]
min_refresh_interval = 30s

[dataproxy]
logging = true
timeout = 30
keep_alive_seconds = 30
```

## Troubleshooting

### Common Issues

#### Issue 1: Data Source Connection Failed
**Symptoms**: "Data source is not working" error
**Solutions**:
- Verify ClickHouse is running: `docker ps | grep clickhouse`
- Check credentials in datasource configuration
- Test connection manually: `curl http://clickhouse:8123`

#### Issue 2: Template Variables Not Loading
**Symptoms**: Dropdowns show "No options"
**Solutions**:
- Verify SQL queries in template variables
- Check database permissions
- Test queries directly in ClickHouse

#### Issue 3: Slow Dashboard Loading
**Symptoms**: Long load times, timeouts
**Solutions**:
- Optimize SQL queries with time filters
- Use materialized views
- Increase query timeout in datasource settings

#### Issue 4: Missing Data in Panels
**Symptoms**: Panels show "No data"
**Solutions**:
- Check time range settings
- Verify table names and column names
- Test queries in ClickHouse directly

### Debugging Steps

1. **Test Individual Queries**
   ```bash
   docker exec clickhouse clickhouse-client \
     --user=default --password=password123 \
     --query="SELECT COUNT(*) FROM retail.daily_sales_summary"
   ```

2. **Check Grafana Logs**
   ```bash
   docker logs grafana
   ```

3. **Verify Data Freshness**
   ```sql
   SELECT max(event_time) as latest_data 
   FROM retail_events_realtime
   ```

## Maintenance

### Regular Tasks

1. **Monitor Dashboard Performance**
   - Check load times weekly
   - Review query performance monthly
   - Update materialized views as needed

2. **Data Quality Checks**
   - Verify data completeness daily
   - Monitor for data gaps
   - Check forecast accuracy weekly

3. **User Feedback Collection**
   - Gather feedback from business users
   - Identify new requirements
   - Plan dashboard enhancements

### Backup Strategy

1. **Dashboard Configuration Backup**
   ```bash
   # Export dashboard JSON
   curl -s "http://grafana:3000/api/dashboards/uid/retail-inventory-dashboard" \
     -H "Authorization: Bearer $API_KEY" > dashboard-backup.json
   ```

2. **Provisioning Files Backup**
   ```bash
   # Backup provisioning configuration
   tar -czf grafana-provisioning-backup.tar.gz grafana/provisioning/
   ```

## Next Steps

After successful implementation:

1. **User Training**
   - Schedule training sessions for business users
   - Create user documentation
   - Set up support channels

2. **Monitoring Setup**
   - Configure Grafana alerts
   - Set up performance monitoring
   - Create usage analytics

3. **Enhancement Planning**
   - Gather user feedback
   - Identify new data sources
   - Plan additional visualizations

This implementation guide provides a comprehensive roadmap for deploying and maintaining the Retail Inventory Analytics Dashboard in your Grafana environment.