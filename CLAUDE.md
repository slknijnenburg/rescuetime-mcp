# RescueTime MCP Server

## Overview
A FastMCP server that exposes RescueTime productivity data to Claude Desktop via the Model Context Protocol.

## Architecture

```
rescuetime-mcp/
├── src/rescuetime_mcp/
│   ├── server.py      # FastMCP server with 5 tools
│   ├── client.py      # Async RescueTime API client
│   └── models.py      # Pydantic models for API responses
├── .env               # Secrets (gitignored)
├── .env.example       # Template showing required variables
└── pyproject.toml     # Dependencies managed by uv
```

## Key Components

### server.py - MCP Tools
- `get_today_summary()` - Daily productivity metrics
- `get_productivity_trend(days=7)` - Weekly/monthly productivity trends
- `get_range_summary(start_date, end_date)` - Exact totals for a date range
- `get_activity_data(date_str, limit)` - Top apps/websites by time
- `get_category_breakdown(date_str)` - Time by category
- `get_hourly_productivity(date_str)` - Hourly productivity breakdown

### client.py - API Client
- Base URL: `https://www.rescuetime.com/anapi`
- API key passed as query parameter
- Methods: `get_daily_summary()`, `get_analytic_data()`, `get_productivity_summary()`, `get_hourly_data()`

### models.py - Data Models
- `DailySummary` - 36 fields from daily API
- `AnalyticDataRow` - Activity/category rows with productivity scores
- `ProductivitySummary` - Time by productivity level over a date range
- `HourlyData` - Hour-level productivity data

## Getting accurate multi-day totals

Use `get_range_summary()` for any period longer than a day. It hits the analytic
data API with `restrict_kind=productivity`, which aggregates raw seconds
server-side.

Do not reconstruct a period by summing `get_activity_data()` rows across days:
those durations are rounded to whole minutes and sub-minute activities collapse
to `0m`, which costs roughly an hour of productive time per week.

Two other traps:
- `get_category_breakdown()`'s productivity field is unreliable — it labels
  everything Neutral. Don't classify from it.
- RescueTime's weekly email covers **Sunday-Saturday**. For a Monday-Sunday week
  the figures differ, so pass explicit dates rather than comparing to the email.

## Secrets Management
- All secrets in `.env` file (gitignored)
- Required variable: `RESCUETIME_API_KEY`
- Get your key from: https://www.rescuetime.com/anapi/manage

## Running
```bash
# Run server
uv run rescuetime-mcp
```

## Dependencies
- `fastmcp>=4.2,<5` - MCP framework
  Stay on 4.x or later, and don't add the `fastmcp-tasks` extra.
  FastMCP 2.14–3.x always starts a Docket background-task worker on an in-memory fakeredis queue, which polls every 10 ms and costs about 2.5% CPU per idle server process.
- `httpx` - Async HTTP client
- `pydantic>=2.0` - Data validation
- `python-dotenv` - Environment variable loading
