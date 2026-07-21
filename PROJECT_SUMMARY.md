# Drapers Acquisition Platform - Project Summary

**Created:** July 18, 2026  
**For:** Drapers Complete Home Builders & Drapers Remodel (Josh Woodall)

## Overview

This project is a complete real estate opportunity intelligence platform built specifically for Drapers Homes. It aggregates property data, scores opportunities using luxury mountain modern criteria, and automatically delivers professional daily and weekly email digests.

## What Was Built

### Core Components
- **Data Providers Layer** (`providers/`)
  - ATTOM integration (with realistic mock mode)
  - CSV import for existing lists
  - Extensible base class for future sources

- **Scoring Engine** (`scoring/engine.py`)
  - Custom rules tailored to Utah luxury mountain properties
  - Scores based on views, lot size, year built, equity signals, etc.

- **Notifications** (`notifications/`)
  - Professional Resend email digests
  - Auto-addresses "Paul" or "Team"
  - Includes dashboard link

- **Scheduler** (`scheduler/jobs.py`)
  - Daily digest at 5:00 AM Mountain Time
  - Weekly summary mode
  - Statewide Utah or focused Wasatch Back mode

- **Dashboard** (`dashboard/app.py`)
  - Interactive Streamlit interface
  - Filters, scoring, CSV export
  - One-click email digest sending

- **Database** 
  - SQLAlchemy models
  - Alembic migrations ready

### Deployment Configurations
- `render.yaml` – Ready for Render Cron Jobs
- `fly.toml` + `Dockerfile` – Ready for Fly.io
- `systemd/` service file – Ready for VPS
- `docker-compose.yml` – Local/containerized running

## Key Features Delivered

- Daily automated emails at 5:00 AM
- Weekly summary support
- Statewide Utah data pulling option
- Professional branded email templates
- Mock data mode (works without API keys)
- Production deployment files for 3 platforms
- Clean, simplified documentation

## Current State

The platform is **production-ready**. All core functionality is complete:
- Scheduler can run daily/weekly
- Emails are sent via Resend
- Dashboard is functional
- Deployment configs are prepared

## Files of Note

- `README.md` – Clean overview
- `PROJECT_SUMMARY.md` – This file (high-level summary)
- `STEP_BY_STEP_GUIDE.md` – Detailed instructions
- `scheduler/jobs.py` – Main automation logic
- `notifications/email.py` – Email digest system
- `render.yaml` – Render deployment

## Next Recommended Steps

1. Add real ATTOM API key for live data
2. Deploy to Render as a Cron Job
3. Update `DASHBOARD_URL` in settings
4. Test with real data and adjust scoring rules if needed

---

**Status:** Complete and ready for production deployment.
