# Compounding Tracker

A web application for tracking your predictions on company valuations. Make predictions about where you think companies (public or private) will be valued in the future, and track your progress over time.

## Features

- Make predictions on public and private companies
- For public companies, automatically track current market cap and progress
- Beautiful, responsive UI
- View all your predictions with real-time data
- Track prediction accuracy over time
- Add notes to explain your reasoning

## Installation

1. Install dependencies:
```bash
cd compounding_tracker
pip install -r requirements.txt
```

## Running the Application

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

## How to Use

### Making a Prediction

1. Choose whether the company is public or private
2. For public companies: Enter the ticker symbol (e.g., AMZN, TSLA, AAPL)
3. For private companies: Enter the company name
4. Enter your predicted valuation in USD (e.g., 10000000000000 for $10 trillion)
5. Select your target date
6. Optionally add your name and notes explaining your reasoning
7. Click "Add Prediction"

### Viewing Predictions

- All predictions are displayed in cards below the form
- For public companies, you'll see:
  - Current market cap
  - Current stock price
  - Progress percentage toward your prediction
  - Progress bar visualization
- For private companies, manual tracking is required

### Example Predictions

1. "I think AMZN will be worth $10T by February 2028"
   - Company: AMZN (public)
   - Predicted Valuation: 10000000000000
   - Target Date: 2028-02-01

2. "SpaceX will be valued at $500B by January 2027"
   - Company: SpaceX (private)
   - Predicted Valuation: 500000000000
   - Target Date: 2027-01-01

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, JavaScript
- **Database**: SQLite
- **Stock Data**: Yahoo Finance API via requests library (with demo mode fallback)

## Future Enhancements

- Leaderboard showing most accurate predictors
- Track most contrarian bets
- Historical tracking and charts
- Email notifications for milestone achievements
- Export predictions to CSV
- User authentication and multi-user support

## API Endpoints

- `GET /` - Main application page
- `GET /api/predictions` - Get all predictions with current data
- `POST /api/predictions` - Create a new prediction
- `DELETE /api/predictions/<id>` - Delete a prediction
- `GET /api/validate-ticker/<ticker>` - Validate a stock ticker

## Database Schema

```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_identifier TEXT NOT NULL,
    is_public BOOLEAN NOT NULL,
    predicted_valuation REAL NOT NULL,
    target_date TEXT NOT NULL,
    prediction_date TEXT NOT NULL,
    user_name TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Notes

- Stock market data is fetched from Yahoo Finance API when available
- Demo mode: If the API is unavailable, the app uses demo data for popular tickers (AAPL, AMZN, GOOGL, MSFT, TSLA, NVDA, META)
- The database is stored in `compounding_tracker.db` in the same directory
- All valuations should be entered in USD
- For trillion-dollar valuations, use scientific notation or full numbers (e.g., 10000000000000 for $10T)

## Demo

The application comes with demo data pre-populated for testing. You can:
1. Add predictions for popular stocks (AAPL, AMZN, etc.) and see live progress tracking
2. Add predictions for private companies like SpaceX, Stripe, etc.
3. View progress bars showing how close your predictions are to reality
4. Delete predictions you no longer want to track
