# Job Search API

A FastAPI-based service that automates job searching for data roles with specific criteria (visa sponsorship, remote work, EMEA/Africa support) and sends email notifications.

## Features

- **Automated Job Scraping**: Scrapes multiple job boards (LinkedIn, Indeed, We Work Remotely)
- **Smart Filtering**: Finds jobs matching your criteria (visa sponsorship, remote, EMEA/Africa/Nigeria support)
- **Email Notifications**: Sends beautifully formatted HTML emails with job listings via Gmail
- **Duplicate Prevention**: Avoids sending duplicate job notifications
- **RESTful API**: Full API for managing jobs and sending emails
- **PostgreSQL Database**: Reliable data storage
- **Render Deployment Ready**: Optimized for Render's free tier

## Architecture

- **API Server** (Render): Handles data storage and email sending
- **Local Scraper**: Runs on your PC, scrapes jobs, sends to API
- **Email Service**: Gmail SMTP for reliable personal email delivery

## Quick Start

### 1. Clone and Setup

```bash
git clone https://github.com/abrokinla/auto_job_search.git
cd auto_job_search
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Configuration

```bash
cp .env.example .env
```

Edit `.env` with your settings (you already have these configured!):

```env
DATABASE_URL=postgresql://username:password@hostname:5432/database_name
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-gmail-address@gmail.com
EMAIL_HOST_PASSWORD=your-gmail-app-password
DEFAULT_FROM_EMAIL=Auto Job Search <your-email@gmail.com>
```

### Gmail Setup

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
   - Use this app password (not your regular Gmail password)
   - Update `EMAIL_HOST_PASSWORD` in your `.env` file

### 3. Database Setup

Create a PostgreSQL database on Render or your preferred provider, then:

```bash
python init_db.py
```

### 4. Run Locally (Optional)

```bash
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` for API documentation.

### 5. Deploy to Render

1. Push code to GitHub
2. Connect Render to your GitHub repo
3. Set environment variables in Render dashboard
4. Deploy!

## Usage

### Running the Scraper

Run the scraper locally to search for jobs:

```bash
python scrape_jobs.py
```

This will:
- Scrape job boards for data roles
- Filter for your criteria
- Send matching jobs to your API
- Print results to console

### Scheduling

#### Linux/Mac (Cron)
```bash
# Edit crontab
crontab -e

# Add daily run at 9 AM
0 9 * * * cd /path/to/your/project && /path/to/venv/bin/python scrape_jobs.py
```

#### Windows (Task Scheduler)
1. Open Task Scheduler
2. Create new task
3. Set trigger: Daily at 9:00 AM
4. Set action: Start program → `python.exe`
5. Arguments: `scrape_jobs.py`
6. Start in: `C:\path\to\your\project`

#### Startup Script
Add to your startup applications or create a desktop shortcut.

### Sending Email Notifications

Use the API to send emails:

```bash
curl -X POST "https://your-app.onrender.com/api/v1/jobs/send-email" \
  -H "Content-Type: application/json" \
  -d '{"recipient_email": "your@email.com", "jobs_limit": 10}'
```

## API Endpoints

- `POST /api/v1/jobs` - Create single job
- `POST /api/v1/jobs/bulk` - Create multiple jobs
- `GET /api/v1/jobs` - Get jobs (with filtering)
- `POST /api/v1/jobs/send-email` - Send jobs via email
- `PUT /api/v1/jobs/{id}/status` - Update job status
- `DELETE /api/v1/jobs/{id}` - Delete job

## Job Criteria

Jobs are filtered for:
- ✅ **Visa Sponsorship**: Contains "visa", "H1B", "sponsorship"
- ✅ **Remote Work**: Contains "remote", "work from home"
- ✅ **Location Support**: EMEA, worldwide, Africa, Nigeria

## Email Template

Professional HTML emails with:
- Job title and company
- Location and tags
- Description excerpt
- Direct apply links
- Beautiful styling

## Development

### Project Structure

```
├── app/
│   ├── main.py          # FastAPI app
│   ├── database.py      # DB connection
│   ├── models/          # SQLAlchemy models
│   ├── routes/          # API endpoints
│   ├── schemas/         # Pydantic schemas
│   └── services/        # Business logic
├── scrape_jobs.py       # Local scraper
├── init_db.py          # DB setup
├── requirements.txt     # Dependencies
└── README.md           # This file
```

### Adding New Job Boards

1. Add scraper method in `JobScraper` class
2. Update `scrape_all_sources()` method
3. Test with real data

### Testing

```bash
# Run API tests
pytest

# Test scraper locally
python scrape_jobs.py
```

## Deployment Notes

### Render Free Tier
- 750 hours/month free
- Services sleep after 15 minutes inactivity
- PostgreSQL: 512MB free storage
- Cold starts: 10-30 seconds wake-up

### Environment Variables
Set these in Render dashboard (match your .env file):
- `DATABASE_URL`
- `EMAIL_HOST` - SMTP server (smtp.gmail.com)
- `EMAIL_PORT` - SMTP port (587)
- `EMAIL_USE_TLS` - Use TLS encryption (True)
- `EMAIL_HOST_USER` - Your Gmail address
- `EMAIL_HOST_PASSWORD` - Gmail app password
- `DEFAULT_FROM_EMAIL` - From email address

## Troubleshooting

### Scraper Issues
- Websites change their HTML structure frequently
- Use browser dev tools to inspect elements
- Consider using Selenium for JavaScript-heavy sites

### Email Issues
- Verify Gmail credentials (user and app password)
- Check spam/junk folder
- Ensure 2-factor authentication is enabled on Gmail account
- Test with a simple email first to verify SMTP connection

### Database Issues
- Ensure PostgreSQL connection string is correct
- Run `init_db.py` after database setup
- Check Render database logs

## Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## License

MIT License - feel free to use for personal projects.

## Support

For issues or questions, check the code comments or create an issue in the repository.
